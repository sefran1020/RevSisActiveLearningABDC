#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Criterios de Inclusión/Exclusión para Revisiones Sistemáticas (v2.0)
MEJORADO: Adaptativo a cualquier cadena de búsqueda, con soporte para few-shot examples

Cambios vs v1.0:
- Lee estructura de config_search_query.json (generado por search_query_parser.py)
- Integra automáticamente few-shot examples si existen
- Valida restricciones temporales y tipos de documento
- Genera criterios adaptados a la estructura real de la búsqueda
"""

import os
import json
import argparse
import re
from typing import Dict, List, Optional
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def load_team_info(team_file: str) -> Dict:
    """Cargar información del equipo desde JSON."""
    with open(team_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_search_query_config(search_file: str) -> Dict:
    """
    Cargar configuración de búsqueda estructurada.

    Esperamos formato generado por search_query_parser.py:
    {
      "queryName": "...",
      "concept_groups": [
        {"concept": "...", "keywords": [...], "description": "..."}
      ],
      "temporal_constraints": {"min_year": X, "max_year": Y},
      "document_types": [...]
    }
    """
    with open(search_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_few_shot_examples(examples_file: str) -> Optional[List[Dict]]:
    """
    Cargar ejemplos few-shot desde archivo de texto.

    Formato esperado:
    EXAMPLE: 1
    TITLE: ...
    ABSTRACT: ...
    DECISION: INCLUDE | EXCLUDE
    SCORE: 0.0-1.0
    JUSTIFICATION: ...
    ---
    """
    if not os.path.exists(examples_file):
        return None

    examples = []

    with open(examples_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Dividir por EXAMPLE: seguido de número (más robusto)
    # Primero, encontrar todos los bloques que empiezan con EXAMPLE:
    example_pattern = r'EXAMPLE:\s*(\d+)'
    example_positions = [(m.start(), m.group(1)) for m in re.finditer(example_pattern, content, re.IGNORECASE)]

    for i, (start_pos, example_id) in enumerate(example_positions):
        # Determinar dónde termina este ejemplo (inicio del siguiente o fin del archivo)
        end_pos = example_positions[i + 1][0] if i + 1 < len(example_positions) else len(content)
        block = content[start_pos:end_pos].strip()

        # Saltar bloques que son solo comentarios
        if not block or all(line.strip().startswith('#') or not line.strip() for line in block.split('\n')[1:6]):
            continue

        # Extraer campos usando regex más robusto
        title_match = re.search(r'TITLE:\s*(.+?)(?=\n\s*ABSTRACT:)', block, re.IGNORECASE | re.DOTALL)
        abstract_match = re.search(r'ABSTRACT:\s*(.+?)(?=\n\s*DECISION:)', block, re.IGNORECASE | re.DOTALL)
        decision_match = re.search(r'DECISION:\s*(INCLUDE|EXCLUDE)', block, re.IGNORECASE)
        score_match = re.search(r'SCORE:\s*([\d.]+)', block, re.IGNORECASE)
        justification_match = re.search(r'JUSTIFICATION:\s*(.+?)(?=\n\s*---|$)', block, re.IGNORECASE | re.DOTALL)

        if all([title_match, abstract_match, decision_match, justification_match]):
            examples.append({
                'example_id': example_id,
                'title': title_match.group(1).strip(),
                'abstract': abstract_match.group(1).strip(),
                'decision': decision_match.group(1).upper(),
                'score': float(score_match.group(1)) if score_match else (0.9 if decision_match.group(1).upper() == 'INCLUDE' else 0.1),
                'justification': justification_match.group(1).strip()
            })
        else:
            # Debug: mostrar qué campo falta
            missing_fields = []
            if not title_match: missing_fields.append("TITLE")
            if not abstract_match: missing_fields.append("ABSTRACT")
            if not decision_match: missing_fields.append("DECISION")
            if not justification_match: missing_fields.append("JUSTIFICATION")

            print(f"  [WARN] Example {example_id} is missing required fields: {', '.join(missing_fields)}")

    return examples if examples else None


def format_few_shot_examples(examples: List[Dict], max_examples: Optional[int] = None, truncate: bool = False) -> str:
    """
    Formatear ejemplos few-shot para incluir en el prompt del LLM.

    Args:
        examples: Lista de ejemplos
        max_examples: Número máximo de ejemplos a incluir (None = todos)
        truncate: Si True, trunca abstract a 300 chars
    """
    if not examples:
        return ""

    # Limitar número de ejemplos si se especifica
    examples_to_use = examples[:max_examples] if max_examples else examples

    formatted = "\n# FEW-SHOT EXAMPLES\n\n"
    formatted += "The user has provided the following examples of correctly classified abstracts. Use these as references for your classification style and reasoning:\n\n"

    for ex in examples_to_use:
        formatted += f"## Example {ex['example_id']}\n\n"
        formatted += f"**Title**: {ex['title']}\n\n"

        # Truncar abstract solo si se solicita
        if truncate and len(ex['abstract']) > 300:
            formatted += f"**Abstract**: {ex['abstract'][:300]}...\n\n"
        else:
            formatted += f"**Abstract**: {ex['abstract']}\n\n"

        formatted += f"**Decision**: {ex['decision']}\n"
        formatted += f"**Score**: {ex['score']}\n"
        formatted += f"**Justification**: {ex['justification']}\n\n"
        formatted += "---\n\n"

    return formatted


def generate_criteria_prompt(
    team_info: Dict,
    search_config: Dict,
    few_shot_examples: Optional[List[Dict]] = None,
    max_examples: Optional[int] = None,
    use_all_examples: bool = False
) -> str:
    """
    Generar prompt para el LLM que creará los criterios.

    MEJORADO: Usa estructura parseada de la búsqueda y ejemplos few-shot.
    """
    project_name = team_info.get('projectName', search_config.get('queryName', 'Systematic Review'))
    review_period = team_info.get('reviewPeriod', 'Not specified')

    # Formatear conceptos desde config_search_query.json
    concepts_text = ""
    concept_names = []

    for cg in search_config.get('concept_groups', []):
        concept_name = cg['concept']
        concept_names.append(concept_name)
        keywords = cg['keywords']

        concepts_text += f"- **{concept_name}**: {', '.join(keywords[:8])}"
        if len(keywords) > 8:
            concepts_text += f" (+ {len(keywords)-8} more)"
        concepts_text += f"\n  ℹ️ {cg.get('description', '')}\n"

    # Información sobre restricciones temporales
    temporal_info = ""
    temporal_constraints = search_config.get('temporal_constraints')
    if temporal_constraints:
        if 'min_year' in temporal_constraints and 'max_year' in temporal_constraints:
            temporal_info = f"\n**Temporal Scope**: Studies published between {temporal_constraints['min_year']} and {temporal_constraints['max_year']}"
        elif 'min_year' in temporal_constraints:
            temporal_info = f"\n**Temporal Scope**: Studies published from {temporal_constraints['min_year']} onwards"
        elif 'max_year' in temporal_constraints:
            temporal_info = f"\n**Temporal Scope**: Studies published up to {temporal_constraints['max_year']}"

    # Información sobre tipos de documento
    doctype_info = ""
    doctypes = search_config.get('document_types', [])
    if doctypes:
        doctype_info = f"\n**Document Types**: {', '.join(doctypes)}"

    # Formatear ejemplos few-shot si existen
    few_shot_section = ""
    if few_shot_examples:
        # Usar max_examples si está especificado, sino usar todos
        examples_limit = max_examples if not use_all_examples else None
        few_shot_section = format_few_shot_examples(few_shot_examples, max_examples=examples_limit, truncate=False)

    # Construir prompt
    prompt = f"""You are an expert in systematic review methodology. You need to help design precise inclusion and exclusion criteria for a systematic review project.

# PROJECT INFORMATION

**Project Name**: {project_name}
**Review Period**: {review_period}{temporal_info}{doctype_info}

# SEARCH STRATEGY

The research team has defined the following conceptual framework based on their search query structure:

{concepts_text}

**Original Query**:
```
{search_config.get('originalQuery', 'Not provided')[:400]}...
```

{few_shot_section}

# YOUR TASK

Based on the above information, generate detailed inclusion and exclusion criteria for both phases of screening:

## Phase 1: Terminological Screening (Keyword-Based)

1. **Inclusion Criteria**:
   - Describe what must be present in title/abstract for an article to be included
   - **CRITICAL**: ALL concepts defined above must be represented (one keyword from each concept group)
   - Be specific about which concept combinations are required
   - If the search query includes discipline filters (e.g., engineering, computer science), these MUST be validated

2. **Exclusion Keywords**:
   - You MUST include these standard exclusions for systematic reviews:
     * "systematic review", "literature review", "meta-analysis"
     * "meta-survey", "metasurvey", "scoping review"
     * "narrative review", "integrative review", "critical review"
     * "review article", "survey article"
     * "bibliometric", "bibliometric analysis", "scientometric"
     * "mapping study", "editorial", "book review"
     * "state of the art", "state-of-the-art"
   - Add additional domain-specific exclusion keywords based on the search concepts
   - Include topics explicitly out of scope for this review

3. **Temporal Validation** (if applicable):
   - If temporal constraints are defined (min_year/max_year), include validation in Phase 1

4. **Document Type Validation** (if applicable):
   - If document types are specified, validate in Phase 1

## Phase 2: Semantic Screening (LLM-Based)

1. **Inclusion Criteria**:
   - Describe the PRIMARY FOCUS that a study must have
   - Be specific about what the study must analyze, evaluate, or implement
   - If discipline constraints exist (e.g., engineering/CS), emphasize these CRITICALLY
   - Studies from other disciplines should be EXCLUDED even if they mention relevant keywords

2. **Exclusion Criteria**:
   - Describe scenarios where a study mentions relevant topics but focuses on something else
   - Specify what makes an abstract too ambiguous
   - If few-shot examples show common rejection patterns, incorporate those

3. **LLM System Prompt**:
   - Draft a clear system role for the LLM
   - If few-shot examples are provided, the system should reference them as the classification standard
   - Example: "You are an expert researcher in [domain] specializing in systematic review screening..."

4. **LLM Task Instruction**:
   - Draft clear instructions for what the LLM should evaluate
   - Be specific about what "primary focus" means in this context
   - Instruct the LLM to cite specific phrases from the abstract in its justification

5. **LLM Settings**:
   - Recommend temperature (0.0 for deterministic decisions)
   - Recommend output format with confidence field

# OUTPUT FORMAT

Provide your response as a JSON object that can be directly used in the config_screening_criteria.json file.

**IMPORTANT**: You MUST use the EXACT concept names from the search strategy above. The concept names are:
{', '.join([f'"{name}"' for name in concept_names])}

Use this structure (include ALL {len(concept_names)} concepts):

```json
{{
  "searchString": {{
    "description": "Base search string for database queries.",
    "query": "{search_config.get('originalQuery', 'TO BE FILLED')[:200]}..."
  }},
  "screeningPhases": {{
    "phase_1_terminological": {{
      "description": "Rule-based screening based on keywords in title and abstract.",
      "inclusion_criteria": {{
        "must_contain_one_of_each_concept": [
{','.join([f'''
          {{
            "{name}": ["keyword1", "keyword2", ...]
          }}''' for name in concept_names])[1:]}
        ]
      }},
      "temporal_validation": {json.dumps(temporal_constraints) if temporal_constraints else 'null'},
      "document_types": {json.dumps(doctypes) if doctypes else '["article", "conference paper"]'},
      "exclusion_criteria": {{
        "must_not_contain": [
          "systematic review",
          "literature review",
          "meta-analysis",
          "meta-survey",
          "metasurvey",
          "scoping review",
          "narrative review",
          "integrative review",
          "critical review",
          "review article",
          "survey article",
          "bibliometric",
          "bibliometric analysis",
          "scientometric",
          "mapping study",
          "editorial",
          "book review",
          "state of the art",
          "state-of-the-art"
        ]
      }}
    }},
    "phase_2_semantic": {{
      "description": "Semantic screening of title and abstract using an LLM.",
      "llmSettings": {{
        "temperature": 0.0,
        "max_tokens": 500
      }},
      "llm_prompt": {{
        "system_role": "You are an expert researcher in [domain]...",
        "few_shot_examples": {json.dumps([{'title': ex['title'], 'abstract': ex['abstract'][:200] + '...' if len(ex['abstract']) > 200 else ex['abstract'], 'decision': ex['decision'], 'score': ex['score'], 'justification': ex['justification']} for ex in (few_shot_examples if use_all_examples else (few_shot_examples[:max_examples] if max_examples else few_shot_examples))], indent=2) if few_shot_examples else '[]'},
        "task_instruction": "Analyze the following title and abstract...",
        "output_format_instruction": "You must respond ONLY with a JSON object with four keys: 'decision' ('INCLUDE' or 'EXCLUDE'), 'score' (a float between 0.0 and 1.0 indicating the relevance/confidence of your decision, where 1.0 means highly relevant and should be included, and 0.0 means not relevant and should be excluded), 'justification' (a brief explanation for your choice based on the criteria, citing specific phrases from the abstract), and 'confidence' ('high', 'medium', or 'low')."
      }}
    }}
  }}
}}
```

# IMPORTANT GUIDELINES

1. Make criteria SPECIFIC to this project's domain and concepts
2. Ensure Phase 1 uses ALL concept groups from the search strategy
3. Ensure Phase 1 exclusion keywords prevent common false positives
4. If temporal or document type filters exist, include validation logic
5. Make Phase 2 prompts clear about what "primary focus" means
6. Include examples of edge cases in exclusion criteria
7. Use language that will be clear to an LLM evaluating abstracts
8. If few-shot examples are provided, ensure the Phase 2 prompt references them
9. Instruct the LLM to cite specific phrases from abstracts (anti-hallucination)
10. Include confidence field in output for uncertainty detection

Please generate the criteria now."""

    return prompt


def call_llm_for_criteria(prompt: str, provider: str = 'openrouter') -> str:
    """Llamar al LLM para generar los criterios."""
    import requests

    if provider == 'openrouter':
        api_key = os.getenv('OPENROUTER_API_KEY')
        api_url = 'https://openrouter.ai/api/v1/chat/completions'
        model = 'qwen/qwen-2.5-72b-instruct'
    else:  # deepseek
        api_key = os.getenv('DEEPSEEK_API_KEY')
        api_url = 'https://api.deepseek.com/v1/chat/completions'
        model = 'deepseek-chat'

    if not api_key:
        raise ValueError(f"{provider.upper()}_API_KEY not found in .env file")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    if provider == 'openrouter':
        headers["HTTP-Referer"] = "https://github.com/screening-tool"
        headers["X-Title"] = "Criteria Generator"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are an expert in systematic review methodology, specializing in designing clear and precise inclusion/exclusion criteria."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 10000,  # Increased to allow full response with few-shot examples
    }

    print("\n[INFO] Calling LLM to generate criteria...")
    print(f"[INFO] Provider: {provider}, Model: {model}")

    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=120)
        response.raise_for_status()

        result = response.json()
        content = result['choices'][0]['message']['content']

        return content

    except Exception as e:
        print(f"\n[ERROR] API call failed: {str(e)}")
        raise


def extract_json_from_response(response: str) -> Dict:
    """Extraer JSON del response del LLM (puede venir con markdown)."""

    # Intentar encontrar bloque JSON en markdown
    json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
    else:
        # Intentar encontrar JSON sin markdown
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
        else:
            raise ValueError("No JSON found in LLM response")

    # Limpiar caracteres de control inválidos (saltos de línea, tabs, etc.) dentro de strings JSON
    # Esto es necesario porque algunos LLMs generan JSON con saltos de línea literales
    try:
        # Primer intento: parsear directamente
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"  [WARN] Initial JSON parse failed: {e}")
        print(f"  [INFO] Attempting to fix control characters...")

        # Estrategia de limpieza: escapar caracteres de control dentro de valores de strings
        # Esto es un enfoque heurístico que funciona para la mayoría de casos comunes

        # Reemplazar saltos de línea, tabs y otros caracteres de control dentro de strings
        # Usamos un enfoque simple: reemplazar directamente los caracteres problemáticos
        cleaned_json = json_str.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')

        # Intentar parsear el JSON limpio
        try:
            return json.loads(cleaned_json)
        except json.JSONDecodeError as e2:
            print(f"  [ERROR] Cleanup strategy failed: {e2}")
            print(f"  [INFO] Saving problematic JSON to 'problematic_json.txt' for manual inspection")

            with open('problematic_json.txt', 'w', encoding='utf-8') as f:
                f.write(json_str)

            raise ValueError(f"Could not parse JSON even after cleanup. Original error: {e}. Cleanup error: {e2}")


def save_criteria(criteria: Dict, output_file: str):
    """Guardar criterios generados en archivo JSON."""

    # Asegurar estructura completa
    if 'searchString' not in criteria and 'screeningPhases' in criteria:
        full_structure = {
            "searchString": {
                "description": "Base search string for database queries.",
                "query": "TO BE FILLED: Copy your search string here"
            },
            "screeningPhases": criteria
        }
    elif 'searchString' not in criteria:
        full_structure = {
            "searchString": {
                "description": "Base search string for database queries.",
                "query": "TO BE FILLED: Copy your search string here"
            },
            "screeningPhases": criteria
        }
    else:
        full_structure = criteria

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(full_structure, f, indent=2, ensure_ascii=False)

    print(f"\n[SUCCESS] Criteria saved to: {output_file}")


def interactive_review(criteria: Dict) -> Dict:
    """Permitir al usuario revisar y editar los criterios antes de guardar."""
    print("\n" + "="*70)
    print("REVIEW GENERATED CRITERIA")
    print("="*70)

    # Extraer screeningPhases si está anidado
    phases = criteria.get('screeningPhases', criteria)

    print("\nPhase 1 - Conceptos detectados:")
    inclusion = phases.get('phase_1_terminological', {}).get('inclusion_criteria', {}).get('must_contain_one_of_each_concept', [])
    for concept_dict in inclusion:
        for concept_name, keywords in concept_dict.items():
            print(f"  • {concept_name}: {len(keywords)} keywords")
            print(f"    {', '.join(keywords[:5])}")

    print("\nPhase 1 - Exclusion Keywords:")
    exclusions = phases.get('phase_1_terminological', {}).get('exclusion_criteria', {}).get('must_not_contain', [])
    for i, keyword in enumerate(exclusions[:10], 1):
        print(f"  {i}. {keyword}")
    if len(exclusions) > 10:
        print(f"  ... and {len(exclusions)-10} more")

    print("\nPhase 2 System Role:")
    system_role = phases.get('phase_2_semantic', {}).get('llm_prompt', {}).get('system_role', '')
    print(f"  {system_role[:200]}...")

    print("\nPhase 2 Task Instruction:")
    task_instruction = phases.get('phase_2_semantic', {}).get('llm_prompt', {}).get('task_instruction', '')
    print(f"  {task_instruction[:200]}...")

    # Mostrar si hay few-shot examples
    few_shot = phases.get('phase_2_semantic', {}).get('llm_prompt', {}).get('few_shot_examples', [])
    if few_shot:
        print(f"\nFew-shot examples included: {len(few_shot)} examples")

    print("\n" + "="*70)
    response = input("\nDo you want to (S)ave, (E)dit manually, or (C)ancel? [S/e/c]: ").strip().lower()

    if response == 'c':
        print("[INFO] Cancelled. Criteria not saved.")
        return None
    elif response == 'e':
        print("\n[INFO] Please edit the generated JSON manually and save.")
        return None
    else:
        return criteria


def main():
    parser = argparse.ArgumentParser(
        description="Generate inclusion/exclusion criteria using LLM (v2.0 - Adaptive)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use consolidated examples (recommended after running consolidate_few_shot_examples.py)
  python prompt_generator_criterios_v2.py --use-consolidated

  # Generate criteria with all examples (no truncation)
  python prompt_generator_criterios_v2.py --use-all-examples

  # Limit to maximum 8 examples
  python prompt_generator_criterios_v2.py --max-examples 8

  # Use DeepSeek instead of OpenRouter
  python prompt_generator_criterios_v2.py --provider deepseek

  # Complete workflow with consolidation
  python consolidate_few_shot_examples.py --input archivosIniciales/few_shot_examples.txt --interactive
  python prompt_generator_criterios_v2.py --use-consolidated --no-review
        """
    )

    parser.add_argument('--team', default='configuracion/config_team.json',
                       help='Path to team/project configuration file')
    parser.add_argument('--search', default='configuracion/config_search_query.json',
                       help='Path to search query configuration file (generated by search_query_parser.py)')
    parser.add_argument('--few-shot', default='archivosIniciales/few_shot_examples.txt',
                       help='Path to few-shot examples file (optional)')
    parser.add_argument('--use-consolidated', action='store_true',
                       help='Prefer consolidated examples file if it exists (recommended)')
    parser.add_argument('--use-all-examples', action='store_true',
                       help='Force use of ALL examples without truncation')
    parser.add_argument('--max-examples', type=int, default=None,
                       help='Maximum number of examples to include (default: all)')
    parser.add_argument('--output', default='configuracion/generated_screening_criteria.json',
                       help='Output file for generated criteria')
    parser.add_argument('--provider', choices=['openrouter', 'deepseek'], default='openrouter',
                       help='LLM provider to use')
    parser.add_argument('--no-review', action='store_true',
                       help='Skip interactive review and save directly')

    args = parser.parse_args()

    # Determinar archivo de few-shot a usar
    if args.use_consolidated:
        consolidated_path = Path(args.few_shot).parent / f"{Path(args.few_shot).stem}_consolidated{Path(args.few_shot).suffix}"
        if consolidated_path.exists():
            args.few_shot = str(consolidated_path)
            print(f"[INFO] Using consolidated examples: {args.few_shot}")
        else:
            print(f"[WARN] Consolidated file not found, using original: {args.few_shot}")
            print(f"[HINT] Run 'python consolidate_few_shot_examples.py --input {args.few_shot}' first")

    print("="*70)
    print("CRITERIA GENERATOR FOR SYSTEMATIC REVIEWS v2.0 (ADAPTIVE)")
    print("="*70)

    # 1. Cargar información del equipo
    print("\n[STEP 1] Loading project information...")
    try:
        team_info = load_team_info(args.team)
        print(f"  [OK] Team info loaded: {team_info.get('projectName', 'Unknown')}")
    except Exception as e:
        print(f"  [WARN] Could not load team file: {e}")
        print(f"  [INFO] Using defaults")
        team_info = {"projectName": "Systematic Review", "reviewPeriod": "Not specified"}

    # 2. Cargar configuración de búsqueda estructurada
    print("\n[STEP 2] Loading search query configuration...")
    try:
        search_config = load_search_query_config(args.search)
        print(f"  [OK] Search config loaded: {search_config.get('metadata', {}).get('concepts_count', 0)} concepts defined")

        for cg in search_config.get('concept_groups', []):
            print(f"    • {cg['concept']}: {len(cg['keywords'])} keywords")

        if search_config.get('temporal_constraints'):
            print(f"  [INFO] Temporal constraints: {search_config['temporal_constraints']}")

        if search_config.get('document_types'):
            print(f"  [INFO] Document types: {', '.join(search_config['document_types'])}")

    except Exception as e:
        print(f"  [ERROR] Error loading search file: {e}")
        print(f"  [HINT] Run 'python search_query_parser.py' first to generate this file")
        return

    # 3. Cargar few-shot examples si existen
    print("\n[STEP 3] Loading few-shot examples...")
    few_shot_examples = None
    try:
        few_shot_examples = load_few_shot_examples(args.few_shot)
        if few_shot_examples:
            print(f"  [OK] Loaded {len(few_shot_examples)} few-shot examples")

            include_count = sum(1 for ex in few_shot_examples if ex['decision'] == 'INCLUDE')
            exclude_count = sum(1 for ex in few_shot_examples if ex['decision'] == 'EXCLUDE')
            print(f"    • INCLUDE: {include_count} examples")
            print(f"    • EXCLUDE: {exclude_count} examples")
        else:
            print(f"  [INFO] No few-shot examples found at {args.few_shot}")
            print(f"  [INFO] Continuing without few-shot learning (less precise)")
    except Exception as e:
        print(f"  [WARN] Could not load few-shot examples: {e}")
        print(f"  [INFO] Continuing without few-shot learning")

    # 4. Generar prompt
    print("\n[STEP 4] Generating LLM prompt...")

    # Determinar cuántos ejemplos usar
    if few_shot_examples:
        if args.use_all_examples:
            print(f"  [INFO] Using ALL {len(few_shot_examples)} examples (--use-all-examples)")
        elif args.max_examples:
            actual_max = min(args.max_examples, len(few_shot_examples))
            print(f"  [INFO] Using up to {actual_max} examples (--max-examples {args.max_examples})")
        else:
            print(f"  [INFO] Using all {len(few_shot_examples)} examples (default)")

    prompt = generate_criteria_prompt(
        team_info,
        search_config,
        few_shot_examples,
        max_examples=args.max_examples,
        use_all_examples=args.use_all_examples
    )
    print(f"  [OK] Prompt generated ({len(prompt)} characters)")

    # Guardar prompt para referencia
    with open('last_generated_prompt.txt', 'w', encoding='utf-8') as f:
        f.write(prompt)
    print("  [INFO] Prompt saved to 'last_generated_prompt.txt' for reference")

    # 5. Llamar al LLM
    print("\n[STEP 5] Calling LLM to generate criteria...")
    try:
        llm_response = call_llm_for_criteria(prompt, args.provider)
        print(f"  [OK] LLM response received ({len(llm_response)} characters)")
    except Exception as e:
        print(f"  [ERROR] Error calling LLM: {e}")
        return

    # Guardar respuesta completa
    with open('last_llm_response.txt', 'w', encoding='utf-8') as f:
        f.write(llm_response)
    print("  [INFO] Full response saved to 'last_llm_response.txt'")

    # 6. Extraer JSON
    print("\n[STEP 6] Parsing LLM response...")
    try:
        criteria = extract_json_from_response(llm_response)
        print("  [OK] Criteria successfully parsed")
    except Exception as e:
        print(f"  [ERROR] Error parsing JSON: {e}")
        print("\n  Please check 'last_llm_response.txt' for the raw response")
        return

    # 7. Revisar y guardar
    if not args.no_review:
        criteria = interactive_review(criteria)
        if criteria is None:
            return

    print("\n[STEP 7] Saving criteria...")
    save_criteria(criteria, args.output)

    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print(f"1. Review the generated criteria in: {args.output}")
    print(f"2. Make any manual adjustments if needed")
    print(f"3. Copy to your main config: config_screening_criteria.json")
    print(f"4. Test with: python screener_v2.py --input sample.csv")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
