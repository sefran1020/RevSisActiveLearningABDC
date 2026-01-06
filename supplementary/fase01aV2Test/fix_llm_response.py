#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simple para procesar last_llm_response.txt y generar el JSON de criterios.
"""

import json
import re

def extract_and_clean_json(response_file: str, output_file: str):
    """Extraer y limpiar JSON de la respuesta del LLM."""

    # Leer el archivo de respuesta
    with open(response_file, 'r', encoding='utf-8') as f:
        response = f.read()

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

    print("[INFO] JSON extracted from response")

    # Intentar parsear directamente
    try:
        criteria = json.loads(json_str)
        print("[OK] JSON parsed successfully (no cleanup needed)")
    except json.JSONDecodeError as e:
        print(f"[WARN] Initial parse failed: {e}")
        print("[INFO] Cleaning control characters...")

        # Limpiar caracteres de control
        cleaned_json = json_str.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')

        try:
            criteria = json.loads(cleaned_json)
            print("[OK] JSON parsed successfully after cleanup")
        except json.JSONDecodeError as e2:
            print(f"[ERROR] Cleanup failed: {e2}")
            raise

    # Guardar el JSON limpio
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(criteria, f, indent=2, ensure_ascii=False)

    print(f"[SUCCESS] Criteria saved to: {output_file}")

    # Mostrar resumen
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)

    phases = criteria.get('screeningPhases', criteria)

    # Phase 1 concepts
    inclusion = phases.get('phase_1_terminological', {}).get('inclusion_criteria', {}).get('must_contain_one_of_each_concept', [])
    print(f"\nPhase 1 Concepts: {len(inclusion)}")
    for concept_dict in inclusion:
        for concept_name, keywords in concept_dict.items():
            print(f"  • {concept_name}: {len(keywords)} keywords")

    # Phase 1 exclusions
    exclusions = phases.get('phase_1_terminological', {}).get('exclusion_criteria', {}).get('must_not_contain', [])
    print(f"\nPhase 1 Exclusion Keywords: {len(exclusions)}")

    # Phase 2 examples
    few_shot = phases.get('phase_2_semantic', {}).get('llm_prompt', {}).get('few_shot_examples', [])
    print(f"\nPhase 2 Few-shot Examples: {len(few_shot)}")

    print("="*70)

if __name__ == "__main__":
    import sys

    input_file = 'last_llm_response.txt'
    output_file = 'configuracion/generated_screening_criteria.json'

    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]

    print("="*70)
    print("FIX LLM RESPONSE - Extract and Clean JSON")
    print("="*70)
    print(f"\nInput:  {input_file}")
    print(f"Output: {output_file}\n")

    try:
        extract_and_clean_json(input_file, output_file)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)
