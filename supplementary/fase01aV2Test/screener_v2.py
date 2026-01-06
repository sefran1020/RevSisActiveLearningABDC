#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Screening Script for Systematic Reviews (v2.0)
Configurable via JSON files for generalization to any review.

Phase 1: Rule-based terminological screening
Phase 2: LLM-assisted semantic screening (supports multiple providers)

NEW in v2.0:
- Support for OpenRouter (default) and DeepSeek
- Configurable LLM provider and model
- Optional reasoning models for manual review cases
- Better error handling and logging

Configuration files:
- config_team.json: Team information
- config_search_query.json: Search query configuration (NOT USED - see config_screening_criteria.json)
- config_screening_criteria.json: Inclusion/exclusion criteria for both phases
"""

import os
import json
import re
import argparse
import warnings
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

warnings.filterwarnings("ignore")

# ==========================
# CONFIGURATION LOADING
# ==========================

def load_config(config_file: str) -> Dict:
    """Load configuration from JSON file."""
    if not os.path.exists(config_file):
        raise FileNotFoundError(f"Configuration file not found: {config_file}")

    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_all_configs(config_path: str = "configuracion") -> Dict:
    """Load all configuration files."""
    configs = {}

    # Load screening criteria (contains both phase 1 and phase 2 configs)
    configs['screening'] = load_config(os.path.join(config_path, 'config_screening_criteria.json'))

    # Load team info (optional, for documentation purposes)
    try:
        configs['team'] = load_config(os.path.join(config_path, 'config_team.json'))
    except FileNotFoundError:
        configs['team'] = None

    return configs


def get_llm_provider_config(provider: Optional[str] = None) -> Dict:
    """
    Determine which LLM provider to use based on environment variables and user preference.

    Priority:
    1. User-specified provider (--provider argument)
    2. OPENROUTER_API_KEY (default if present)
    3. DEEPSEEK_API_KEY (fallback)

    Returns dict with provider info: {
        'name': 'openrouter' or 'deepseek',
        'api_key': str,
        'api_url': str,
        'default_model': str
    }
    """
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    deepseek_key = os.getenv("DEEPSEEK_API_KEY")

    # Provider configurations
    providers = {
        'openrouter': {
            'name': 'openrouter',
            'api_key': openrouter_key,
            'api_url': 'https://openrouter.ai/api/v1/chat/completions',
            'default_model': 'qwen/qwen-2.5-72b-instruct',  # Fast and cost-effective
            'reasoning_model': 'deepseek/deepseek-r1',  # For complex cases
        },
        'deepseek': {
            'name': 'deepseek',
            'api_key': deepseek_key,
            'api_url': 'https://api.deepseek.com/v1/chat/completions',
            'default_model': 'deepseek-chat',
            'reasoning_model': 'deepseek-reasoner',  # For complex cases
        }
    }

    # Determine which provider to use
    if provider:
        # User explicitly specified provider
        if provider.lower() not in providers:
            raise ValueError(f"Invalid provider: {provider}. Choose 'openrouter' or 'deepseek'")

        selected = providers[provider.lower()]
        if not selected['api_key']:
            raise ValueError(f"{provider.upper()}_API_KEY not found in environment variables")

        return selected

    # Auto-detect: OpenRouter first (as per .env comment), then DeepSeek
    if openrouter_key:
        print("[INFO] Using OpenRouter (default provider)")
        return providers['openrouter']
    elif deepseek_key:
        print("[INFO] Using DeepSeek (fallback provider)")
        return providers['deepseek']
    else:
        raise ValueError("No API key found. Set OPENROUTER_API_KEY or DEEPSEEK_API_KEY in .env file")


# ==========================
# PHASE 1: RULE-BASED TERMINOLOGICAL SCREENING
# ==========================

def clean_text(text: str) -> str:
    """Clean and normalize text for processing."""
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def check_concept_presence(text: str, keywords: List[str]) -> Tuple[bool, List[str]]:
    """
    Check if at least one keyword from a concept is present in text.
    Returns (is_present, found_keywords)
    """
    found = []
    text_lower = text.lower()

    for keyword in keywords:
        keyword_lower = keyword.lower()
        # Use word boundaries for more accurate matching
        pattern = r'\b' + re.escape(keyword_lower) + r'\b'
        if re.search(pattern, text_lower):
            found.append(keyword)

    return len(found) > 0, found


def check_exclusion_criteria(text: str, exclusion_keywords: List[str]) -> Tuple[bool, List[str]]:
    """
    Check if any exclusion keyword is present in text.
    Returns (should_exclude, found_exclusions)
    """
    found = []
    text_lower = text.lower()

    for keyword in exclusion_keywords:
        keyword_lower = keyword.lower()
        pattern = r'\b' + re.escape(keyword_lower) + r'\b'
        if re.search(pattern, text_lower):
            found.append(keyword)

    return len(found) > 0, found


def phase1_screening(
    input_csv: str,
    output_csv: str,
    config: Dict,
    delimiter: str = ";"
) -> pd.DataFrame:
    """
    Phase 1: Rule-based terminological screening.

    Reads input CSV and filters based on keyword rules defined in configuration.
    Adds 'estado' (1=included, 0=excluded) and 'justificacion' columns.
    """
    print("="*70)
    print("PHASE 1: RULE-BASED TERMINOLOGICAL SCREENING")
    print("="*70)

    # Load input data
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    df = pd.read_csv(input_csv, sep=delimiter, encoding="utf-8-sig")
    print(f"[OK] Loaded {len(df)} articles from {input_csv}")

    # Verify required columns
    required_cols = {"Author", "Year", "Title", "Abstract"}
    if not required_cols.issubset(df.columns):
        missing = required_cols - set(df.columns)
        raise ValueError(f"Missing required columns: {missing}")

    # Get phase 1 configuration
    phase1_config = config['screeningPhases']['phase_1_terminological']
    inclusion_criteria = phase1_config['inclusion_criteria']['must_contain_one_of_each_concept']
    exclusion_keywords = phase1_config['exclusion_criteria']['must_not_contain']

    # Process each article
    results = []

    for idx, row in df.iterrows():
        # Combine title and abstract
        text = clean_text(f"{row['Title']} {row['Abstract']}")

        # Check inclusion criteria (must have at least one keyword from each concept)
        concepts_met = {}
        all_found_keywords = []

        for concept_dict in inclusion_criteria:
            for concept_name, keywords in concept_dict.items():
                is_present, found = check_concept_presence(text, keywords)
                concepts_met[concept_name] = is_present
                all_found_keywords.extend(found)

        # Check if all concepts are present
        all_concepts_present = all(concepts_met.values())

        # Check exclusion criteria
        should_exclude, exclusions_found = check_exclusion_criteria(text, exclusion_keywords)

        # Make decision
        if should_exclude:
            estado = 0
            justificacion = f"EXCLUDED: Contains exclusion keywords: {', '.join(exclusions_found[:3])}"
        elif all_concepts_present:
            estado = 1
            concepts_status = ", ".join([f"{k}=YES" for k in concepts_met.keys()])
            justificacion = f"INCLUDED: All concepts present ({concepts_status}). Keywords found: {', '.join(all_found_keywords[:5])}"
        else:
            estado = 0
            missing_concepts = [k for k, v in concepts_met.items() if not v]
            justificacion = f"EXCLUDED: Missing required concepts: {', '.join(missing_concepts)}"

        results.append({
            'estado': estado,
            'justificacion': justificacion
        })

    # Add results to dataframe
    df['estado'] = [r['estado'] for r in results]
    df['justificacion'] = [r['justificacion'] for r in results]

    # Save output
    df.to_csv(output_csv, sep=delimiter, index=False, encoding="utf-8-sig")
    print(f"[OK] Results saved to {output_csv}")

    # Print summary
    included = df[df['estado'] == 1].shape[0]
    excluded = df[df['estado'] == 0].shape[0]
    print(f"\n[SUMMARY] Phase 1 Results:")
    print(f"   [+] Included: {included} ({included/len(df)*100:.1f}%)")
    print(f"   [-] Excluded: {excluded} ({excluded/len(df)*100:.1f}%)")
    print("="*70 + "\n")

    return df


# ==========================
# PHASE 2: LLM-ASSISTED SEMANTIC SCREENING
# ==========================

def call_llm_api(
    title: str,
    abstract: str,
    config: Dict,
    provider_config: Dict,
    use_reasoning: bool = False
) -> Dict:
    """
    Call LLM API to evaluate article based on semantic criteria.

    Args:
        title: Article title
        abstract: Article abstract
        config: Screening configuration
        provider_config: Provider configuration (from get_llm_provider_config)
        use_reasoning: If True, use reasoning model for complex cases

    Returns dict with 'decision', 'score', 'justification'.
    """
    import requests

    # Get LLM prompt configuration
    llm_config = config['screeningPhases']['phase_2_semantic']['llm_prompt']

    # Prepare the prompt
    system_prompt = llm_config['system_role']
    task_instruction = llm_config['task_instruction']
    output_format = llm_config['output_format_instruction']

    # Format the input
    user_message = f"""{task_instruction}

Title: {title}

Abstract: {abstract}

{output_format}"""

    # Select model
    model = provider_config['reasoning_model'] if use_reasoning else provider_config['default_model']

    # Prepare headers
    headers = {
        "Authorization": f"Bearer {provider_config['api_key']}",
        "Content-Type": "application/json"
    }

    # Add HTTP-Referer for OpenRouter (optional but recommended)
    if provider_config['name'] == 'openrouter':
        headers["HTTP-Referer"] = "https://github.com/your-repo"  # Update with your repo
        headers["X-Title"] = "Systematic Review Screener"

    # Get temperature from config or use default
    temperature = config['screeningPhases']['phase_2_semantic'].get('llmSettings', {}).get('temperature', 0.3)

    # Prepare payload
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "temperature": temperature,
    }

    # Add response format for non-reasoning models
    # Reasoning models (o1, R1) don't support response_format parameter
    if not use_reasoning:
        payload["response_format"] = {"type": "json_object"}

    try:
        response = requests.post(
            provider_config['api_url'],
            headers=headers,
            json=payload,
            timeout=60  # Longer timeout for reasoning models
        )
        response.raise_for_status()

        result = response.json()
        content = result['choices'][0]['message']['content']

        # Parse JSON response
        # For reasoning models, the response might include reasoning traces
        # We need to extract just the JSON conclusion
        if use_reasoning:
            # Try to find JSON object in the response
            json_match = re.search(r'\{[^{}]*"decision"[^{}]*\}', content, re.DOTALL)
            if json_match:
                content = json_match.group(0)

        llm_response = json.loads(content)

        # Extract decision and justification
        decision = llm_response.get('decision', 'EXCLUDE').upper()
        justification = llm_response.get('justification', 'No justification provided')
        score = llm_response.get('score', None)

        if score is None:
            # Fallback: estimate based on decision
            if decision == 'INCLUDE':
                score = 0.85  # Default high score for inclusion
            else:
                score = 0.30  # Default low score for exclusion

        return {
            'decision': decision,
            'score': float(score),
            'justification': justification,
            'model_used': model
        }

    except Exception as e:
        print(f"   [WARN] API error: {str(e)}")
        return {
            'decision': 'ERROR',
            'score': 0.0,
            'justification': f"API call failed: {str(e)}",
            'model_used': model
        }


def classify_by_score(score: float) -> str:
    """
    Classify article based on score thresholds:
    - >0.85: incluido
    - 0.65-0.84: observación
    - 0.45-0.64: revisión manual
    - <0.44: excluido
    """
    if score > 0.85:
        return "incluido"
    elif score >= 0.65:
        return "observación"
    elif score >= 0.45:
        return "revisión manual"
    else:
        return "excluido"


def phase2_screening(
    input_csv: str,
    output_csv: str,
    config: Dict,
    provider_config: Dict,
    delimiter: str = ";",
    reasoning_mode: str = "none"
) -> pd.DataFrame:
    """
    Phase 2: LLM-assisted semantic screening.

    Reads output from Phase 1 and re-evaluates articles with estado=1
    using LLM-based semantic analysis.

    Args:
        reasoning_mode: How to use reasoning models:
            - "none": Never use reasoning models (default, fast model only)
            - "uncertain": Use reasoning for uncertain cases (score 0.45-0.64)
            - "always": Always use reasoning models for all articles
    """
    print("="*70)
    print("PHASE 2: LLM-ASSISTED SEMANTIC SCREENING")
    print("="*70)
    print(f"[INFO] Using provider: {provider_config['name'].upper()}")
    print(f"[INFO] Default model: {provider_config['default_model']}")
    print(f"[INFO] Reasoning mode: {reasoning_mode}")
    if reasoning_mode != "none":
        print(f"[INFO] Reasoning model: {provider_config['reasoning_model']}")

    # Load input data (output from Phase 1)
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input file not found: {input_csv}")

    df = pd.read_csv(input_csv, sep=delimiter, encoding="utf-8-sig")
    print(f"[OK] Loaded {len(df)} articles from {input_csv}")

    # Filter articles with estado=1 (included in Phase 1)
    articles_to_review = df[df['estado'] == 1].copy()
    print(f"[OK] Found {len(articles_to_review)} articles to review (estado=1)\n")

    if len(articles_to_review) == 0:
        print("[WARN] No articles to review. Saving original dataframe.")
        df.to_csv(output_csv, sep=delimiter, index=False, encoding="utf-8-sig")
        return df

    # Add new columns for Phase 2 results
    df['fase2_score'] = None
    df['fase2_clasificacion'] = None
    df['fase2_justificacion'] = None
    df['fase2_model_used'] = None

    # Process each article
    print("[INFO] Processing articles with LLM...")
    processed = 0

    for idx in articles_to_review.index:
        title = df.loc[idx, 'Title']
        abstract = df.loc[idx, 'Abstract']

        processed += 1
        print(f"   [{processed}/{len(articles_to_review)}] Processing: {title[:60]}...")

        # Determine if we should use reasoning model
        use_reasoning_for_this = (reasoning_mode == "always")

        # Call LLM API (first pass)
        result = call_llm_api(title, abstract, config, provider_config, use_reasoning=use_reasoning_for_this)

        # Store initial results
        score = result['score']
        classification = classify_by_score(score)

        # If reasoning_mode is "uncertain" and score is in manual review range, re-evaluate
        if reasoning_mode == "uncertain" and not use_reasoning_for_this and 0.45 <= score <= 0.64:
            print(f"      → Uncertain case (score={score:.2f}), re-evaluating with reasoning model...")
            result_reasoning = call_llm_api(title, abstract, config, provider_config, use_reasoning=True)
            # Use reasoning model result
            result = result_reasoning
            score = result['score']
            classification = classify_by_score(score)

        df.loc[idx, 'fase2_score'] = score
        df.loc[idx, 'fase2_clasificacion'] = classification
        df.loc[idx, 'fase2_justificacion'] = result['justification']
        df.loc[idx, 'fase2_model_used'] = result['model_used']

    # Save output
    df.to_csv(output_csv, sep=delimiter, index=False, encoding="utf-8-sig")
    print(f"\n[OK] Results saved to {output_csv}")

    # Print summary
    print(f"\n[SUMMARY] Phase 2 Results:")

    reviewed = df[df['fase2_score'].notna()]
    if len(reviewed) > 0:
        classifications = reviewed['fase2_clasificacion'].value_counts()
        for classification, count in classifications.items():
            print(f"   • {classification}: {count} ({count/len(reviewed)*100:.1f}%)")

        avg_score = reviewed['fase2_score'].mean()
        print(f"   • Average score: {avg_score:.3f}")

        # Model usage stats
        if 'fase2_model_used' in df.columns:
            models_used = reviewed['fase2_model_used'].value_counts()
            print(f"\n[INFO] Models used:")
            for model, count in models_used.items():
                print(f"   • {model}: {count} articles")

    print("="*70 + "\n")

    return df


# ==========================
# MAIN PIPELINE
# ==========================

def run_complete_screening(
    input_csv: str = "inFase1.csv",
    output_fase1: str = "outFase1.csv",
    output_fase2: str = "outFase2.csv",
    delimiter: str = ";",
    run_phase1: bool = True,
    run_phase2: bool = True,
    provider: Optional[str] = None,
    reasoning_mode: str = "none",
    config_path: str = "configuracion"
):
    """
    Run complete screening pipeline with both phases.
    """
    print("\n" + "="*70)
    print("SYSTEMATIC REVIEW SCREENING AUTOMATION v2.0")
    print("="*70)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

    # Load configurations
    print("[INFO] Loading configurations...")
    configs = load_all_configs(config_path)
    print("[OK] Configurations loaded successfully\n")

    # Get LLM provider configuration
    provider_config = None
    if run_phase2:
        provider_config = get_llm_provider_config(provider)

    # Run Phase 1
    if run_phase1:
        df_fase1 = phase1_screening(
            input_csv=input_csv,
            output_csv=output_fase1,
            config=configs['screening'],
            delimiter=delimiter
        )
    else:
        print("[INFO] Skipping Phase 1\n")
        if not os.path.exists(output_fase1):
            raise FileNotFoundError(f"Phase 1 output not found: {output_fase1}. Cannot skip Phase 1.")

    # Run Phase 2
    if run_phase2:
        df_fase2 = phase2_screening(
            input_csv=output_fase1,
            output_csv=output_fase2,
            config=configs['screening'],
            provider_config=provider_config,
            delimiter=delimiter,
            reasoning_mode=reasoning_mode
        )
    else:
        print("[INFO] Skipping Phase 2\n")

    print("="*70)
    print("[SUCCESS] SCREENING PROCESS COMPLETED")
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")


# ==========================
# CLI
# ==========================

def parse_args():
    parser = argparse.ArgumentParser(
        description="Automated screening for systematic reviews (v2.0 with multi-provider support)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run both phases with default provider (OpenRouter) and fast model
  python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --output-fase2 outFase2.csv

  # Use DeepSeek instead of OpenRouter
  python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --provider deepseek

  # Use reasoning model ONLY for uncertain cases (score 0.45-0.64)
  python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --reasoning-mode uncertain

  # Use reasoning model for ALL articles in Phase 2
  python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --reasoning-mode always

  # Run only Phase 1
  python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --skip-phase2

  # Run only Phase 2 (requires Phase 1 output)
  python screener_v2.py --skip-phase1 --output-fase1 outFase1.csv --output-fase2 outFase2.csv
        """
    )

    parser.add_argument("--input", default="inFase1.csv",
                       help="Input CSV file (default: inFase1.csv)")
    parser.add_argument("--output-fase1", default="outFase1.csv",
                       help="Output CSV file for Phase 1 (default: outFase1.csv)")
    parser.add_argument("--output-fase2", default="outFase2.csv",
                       help="Output CSV file for Phase 2 (default: outFase2.csv)")
    parser.add_argument("--delimiter", default=";",
                       help="CSV delimiter (default: ;)")
    parser.add_argument("--skip-phase1", action="store_true",
                       help="Skip Phase 1 (use existing Phase 1 output)")
    parser.add_argument("--skip-phase2", action="store_true",
                       help="Skip Phase 2 (only run Phase 1)")
    parser.add_argument("--provider", choices=['openrouter', 'deepseek'], default=None,
                       help="LLM provider (default: auto-detect, prefer OpenRouter)")
    parser.add_argument("--reasoning-mode", choices=['none', 'uncertain', 'always'], default='none',
                       help="Reasoning model usage: 'none' (never), 'uncertain' (only for score 0.45-0.64), 'always' (all articles)")
    parser.add_argument("--config-path", default="configuracion",
                       help="Path to configuration directory (default: configuracion)")

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    run_complete_screening(
        input_csv=args.input,
        output_fase1=args.output_fase1,
        output_fase2=args.output_fase2,
        delimiter=args.delimiter,
        run_phase1=not args.skip_phase1,
        run_phase2=not args.skip_phase2,
        provider=args.provider,
        reasoning_mode=args.reasoning_mode,
        config_path=args.config_path
    )
