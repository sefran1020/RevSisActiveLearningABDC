#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Few-Shot Examples Consolidator
===============================

Sistema generalizable para consolidar ejemplos few-shot mediante:
- Análisis semántico de similitud
- Detección automática de redundancia
- Interfaz interactiva de supervisión
- Generación de conjunto optimizado

Uso:
    python consolidate_few_shot_examples.py --input few_shot_examples.txt --interactive
"""

import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Agregar utils al path
sys.path.insert(0, str(Path(__file__).parent / "utils"))

from example_analyzer import ExampleAnalyzer, Example, SimilarityCluster
from prompt_generator_criterios_v2 import load_few_shot_examples


def print_banner():
    """Imprime banner del sistema."""
    print("\n" + "="*70)
    print("FEW-SHOT EXAMPLE CONSOLIDATION SYSTEM")
    print("Generalizable for any Systematic Review")
    print("="*70)


def print_summary(examples: List[Example], coverage: Dict):
    """Imprime resumen de ejemplos."""
    print("\n📊 SUMMARY:")
    print(f"  Total examples: {coverage['total']}")
    print(f"  INCLUDE: {coverage['by_decision'].get('INCLUDE', 0)} "
          f"({coverage['by_decision'].get('INCLUDE', 0)/coverage['total']*100:.1f}%)")
    print(f"  EXCLUDE: {coverage['by_decision'].get('EXCLUDE', 0)} "
          f"({coverage['by_decision'].get('EXCLUDE', 0)/coverage['total']*100:.1f}%)")

    print("\n  By Category:")
    for cat, count in sorted(coverage['by_category'].items()):
        print(f"    • {cat}: {count}")

    if coverage['by_pattern']:
        print("\n  Exclusion Patterns:")
        for pattern, count in sorted(coverage['by_pattern'].items()):
            print(f"    • {pattern}: {count}")

    print("\n  Score Distribution:")
    for range_label, count in coverage['score_distribution'].items():
        print(f"    • {range_label}: {count}")


def print_cluster(cluster: SimilarityCluster, cluster_num: int):
    """Imprime información de un cluster redundante."""
    print(f"\n┌─ Cluster {cluster_num}: {cluster.pattern_type} "
          f"({'HIGH' if cluster.avg_similarity > 0.85 else 'MEDIUM'} REDUNDANCY) ─┐")
    print(f"│ Avg Similarity: {cluster.avg_similarity:.2f}                                ")

    for i, ex in enumerate(cluster.examples, 1):
        status = "✓ KEEP" if ex.example_id in cluster.examples_to_keep else "✗ REMOVE"
        print(f"│                                                              │")
        print(f"│ {status} Example {ex.example_id} (score {ex.score:.2f})                           │")
        print(f"│   Title: {ex.title[:50]}{'...' if len(ex.title) > 50 else ''}│")

    print(f"│                                                              │")
    print(f"│ 💡 RECOMMENDATION: {cluster.recommendation[:40]}              │")
    print(f"│    → KEEP: Example {', '.join(cluster.examples_to_keep)}                    │")
    print(f"│    → REMOVE: Examples {', '.join(cluster.examples_to_remove)}                │")
    print("└" + "─"*66 + "┘")


def interactive_review_cluster(cluster: SimilarityCluster, cluster_num: int) -> Optional[List[str]]:
    """
    Permite al usuario revisar y aprobar/modificar un cluster.

    Returns:
        Lista de example_ids a mantener, o None si se rechaza el cluster
    """
    print_cluster(cluster, cluster_num)

    while True:
        response = input("\n❓ Do you accept this consolidation? [Y/n/edit/skip]: ").strip().lower()

        if response in ['y', 'yes', '']:
            return cluster.examples_to_keep

        elif response in ['n', 'no']:
            print("[INFO] Consolidation rejected. Keeping all examples from this cluster.")
            return [ex.example_id for ex in cluster.examples]

        elif response == 'skip':
            print("[INFO] Skipping this cluster (will not consolidate).")
            return [ex.example_id for ex in cluster.examples]

        elif response == 'edit':
            print("\n[EDIT MODE] Select which examples to keep (comma-separated IDs):")
            for i, ex in enumerate(cluster.examples):
                print(f"  {ex.example_id}. {ex.title[:60]}")

            try:
                keep_ids = input("Enter example IDs to keep: ").strip().split(',')
                keep_ids = [ex_id.strip() for ex_id in keep_ids]

                # Validar IDs
                valid_ids = [ex.example_id for ex in cluster.examples]
                if all(ex_id in valid_ids for ex_id in keep_ids):
                    return keep_ids
                else:
                    print("[ERROR] Invalid example ID. Please try again.")
            except Exception as e:
                print(f"[ERROR] Invalid input: {e}")

        else:
            print("[ERROR] Invalid option. Please enter 'y', 'n', 'edit', or 'skip'.")


def auto_consolidate_clusters(clusters: List[SimilarityCluster]) -> List[str]:
    """
    Consolidación automática (sin supervisión).

    Returns:
        Lista de example_ids a mantener
    """
    examples_to_keep = []

    for cluster in clusters:
        examples_to_keep.extend(cluster.examples_to_keep)

    return examples_to_keep


def save_consolidated_examples(
    examples: List[Example],
    keep_ids: List[str],
    output_file: str,
    original_file: str,
    metadata: Dict
):
    """
    Guarda ejemplos consolidados en formato original.

    Args:
        examples: Lista completa de ejemplos
        keep_ids: IDs de ejemplos a mantener
        output_file: Ruta del archivo de salida
        original_file: Ruta del archivo original
        metadata: Metadata de consolidación
    """
    # Filtrar ejemplos a mantener
    kept_examples = [ex for ex in examples if ex.example_id in keep_ids]

    # Leer archivo original para preservar formato y comentarios
    with open(original_file, 'r', encoding='utf-8') as f:
        original_content = f.read()

    # Crear encabezado con metadata
    header = f"""# ============================================================================
# CONSOLIDATED FEW-SHOT EXAMPLES
# Generated: {metadata['timestamp']}
# Original: {metadata['original_count']} examples → Consolidated: {metadata['consolidated_count']} examples
# ============================================================================
# CONSOLIDATION METADATA:
# - Removed: {metadata['removed_count']} examples ({', '.join(metadata['removed_ids'])})
# - Kept: {metadata['consolidated_count']} examples ({', '.join(keep_ids)})
# - Similarity threshold: {metadata['similarity_threshold']}
# - User supervised: {metadata['interactive']}
# ============================================================================

"""

    # Extraer solo los ejemplos que se mantienen del contenido original
    import re
    example_pattern = r'EXAMPLE:\s*(\d+)(.*?)(?=EXAMPLE:\s*\d+|$)'
    matches = re.finditer(example_pattern, original_content, re.DOTALL)

    consolidated_content = header

    for match in matches:
        example_id = match.group(1)
        if example_id in keep_ids:
            # Preservar el ejemplo completo con su formato original
            example_block = f"EXAMPLE: {example_id}{match.group(2)}"
            consolidated_content += example_block.strip() + "\n\n---\n"

    # Guardar archivo consolidado
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(consolidated_content)

    print(f"\n[SUCCESS] Consolidated examples saved to: {output_file}")


def generate_consolidation_report(
    examples: List[Example],
    clusters: List[SimilarityCluster],
    coverage: Dict,
    gaps: List[str],
    keep_ids: List[str],
    output_file: str
):
    """Genera reporte detallado de consolidación."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "original_count": len(examples),
        "consolidated_count": len(keep_ids),
        "removed_count": len(examples) - len(keep_ids),
        "removed_ids": [ex.example_id for ex in examples if ex.example_id not in keep_ids],
        "kept_ids": keep_ids,
        "clusters": [
            {
                "pattern": cluster.pattern_type,
                "avg_similarity": cluster.avg_similarity,
                "examples": [ex.example_id for ex in cluster.examples],
                "kept": cluster.examples_to_keep,
                "removed": cluster.examples_to_remove
            }
            for cluster in clusters
        ],
        "coverage": coverage,
        "gaps": gaps
    }

    report_file = output_file.replace('.txt', '_report.json')
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[INFO] Consolidation report saved to: {report_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Consolidate few-shot examples using semantic similarity analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive consolidation (recommended)
  python consolidate_few_shot_examples.py --input archivosIniciales/few_shot_examples.txt --interactive

  # Automatic consolidation
  python consolidate_few_shot_examples.py --input archivosIniciales/few_shot_examples.txt --auto

  # Custom similarity threshold
  python consolidate_few_shot_examples.py --input few_shot_examples.txt --threshold 0.80 --target-size 10

  # Use OpenAI instead of OpenRouter
  python consolidate_few_shot_examples.py --input few_shot_examples.txt --provider openai
        """
    )

    parser.add_argument('--input', default='archivosIniciales/few_shot_examples.txt',
                       help='Input file with few-shot examples')
    parser.add_argument('--output', default=None,
                       help='Output file for consolidated examples (default: input_consolidated.txt)')
    parser.add_argument('--similarity-threshold', type=float, default=0.85,
                       help='Similarity threshold for redundancy detection (default: 0.85)')
    parser.add_argument('--target-size', type=int, default=8,
                       help='Target number of examples after consolidation (default: 8)')
    parser.add_argument('--min-per-category', type=int, default=3,
                       help='Minimum examples per INCLUDE/EXCLUDE category (default: 3)')
    parser.add_argument('--interactive', action='store_true',
                       help='Enable interactive review mode (recommended)')
    parser.add_argument('--auto', action='store_true',
                       help='Automatic consolidation without supervision')
    parser.add_argument('--provider', choices=['openrouter', 'openai'], default='openrouter',
                       help='Embedding provider (default: openrouter)')
    parser.add_argument('--no-report', action='store_true',
                       help='Skip generating consolidation report')

    args = parser.parse_args()

    # Determinar modo
    if args.auto:
        interactive = False
    elif args.interactive:
        interactive = True
    else:
        # Por defecto, preguntar al usuario
        print_banner()
        response = input("\n❓ Run in interactive mode? (Recommended) [Y/n]: ").strip().lower()
        interactive = response in ['y', 'yes', '']

    print_banner()
    print(f"\n[MODE] {'Interactive' if interactive else 'Automatic'} consolidation")

    # Determinar output file
    if args.output is None:
        input_path = Path(args.input)
        args.output = str(input_path.parent / f"{input_path.stem}_consolidated{input_path.suffix}")

    # 1. Cargar ejemplos
    print("\n[STEP 1] Loading few-shot examples...")
    try:
        raw_examples = load_few_shot_examples(args.input)
        if not raw_examples:
            print(f"[ERROR] No valid examples found in {args.input}")
            return

        examples = [
            Example(
                example_id=ex['example_id'],
                title=ex['title'],
                abstract=ex['abstract'],
                decision=ex['decision'],
                score=ex['score'],
                justification=ex['justification']
            )
            for ex in raw_examples
        ]

        print(f"  [OK] Loaded {len(examples)} examples")

    except Exception as e:
        print(f"  [ERROR] Error loading examples: {e}")
        return

    # 2. Inicializar analizador
    print(f"\n[STEP 2] Initializing semantic analyzer (provider: {args.provider})...")
    try:
        analyzer = ExampleAnalyzer(provider=args.provider)
        print(f"  [OK] Analyzer ready")
    except Exception as e:
        print(f"  [ERROR] Error initializing analyzer: {e}")
        return

    # 3. Analizar cobertura
    print("\n[STEP 3] Analyzing coverage...")
    coverage = analyzer.analyze_coverage(examples)
    print_summary(examples, coverage)

    # 4. Detectar gaps
    print("\n[STEP 4] Identifying coverage gaps...")
    gaps = analyzer.identify_gaps(coverage)

    if gaps:
        print("\n⚠️  COVERAGE GAPS DETECTED:")
        for gap in gaps:
            print(f"  • {gap}")
    else:
        print("  ✓ No significant gaps detected")

    # 5. Calcular matriz de similitud
    print("\n[STEP 5] Computing semantic similarity...")
    try:
        similarity_matrix = analyzer.compute_similarity_matrix(examples)
        print(f"  [OK] Similarity matrix computed ({len(examples)}x{len(examples)})")
    except Exception as e:
        print(f"  [ERROR] Error computing similarity: {e}")
        return

    # 6. Encontrar clusters redundantes
    print(f"\n[STEP 6] Detecting redundant clusters (threshold: {args.similarity_threshold})...")
    clusters = analyzer.find_redundant_clusters(examples, similarity_matrix, args.similarity_threshold)

    if not clusters:
        print("  [INFO] No redundant clusters found. All examples are sufficiently unique.")
        print(f"\n[RESULT] Keeping all {len(examples)} examples.")
        return

    print(f"  [OK] Found {len(clusters)} redundant clusters")

    # 7. Revisión (interactiva o automática)
    print("\n[STEP 7] Consolidation review...")

    examples_to_keep = []

    if interactive:
        print("\n🔍 REDUNDANCY ANALYSIS:\n")

        for i, cluster in enumerate(clusters, 1):
            keep_ids = interactive_review_cluster(cluster, i)
            if keep_ids:
                examples_to_keep.extend(keep_ids)

        # Agregar ejemplos que no están en ningún cluster
        clustered_ids = set()
        for cluster in clusters:
            clustered_ids.update(ex.example_id for ex in cluster.examples)

        non_clustered = [ex.example_id for ex in examples if ex.example_id not in clustered_ids]
        examples_to_keep.extend(non_clustered)

    else:
        # Consolidación automática
        examples_to_keep = auto_consolidate_clusters(clusters)

        # Agregar ejemplos no clusterizados
        clustered_ids = set()
        for cluster in clusters:
            clustered_ids.update(ex.example_id for ex in cluster.examples)

        non_clustered = [ex.example_id for ex in examples if ex.example_id not in clustered_ids]
        examples_to_keep.extend(non_clustered)

        print(f"  [OK] Automatic consolidation: {len(examples)} → {len(examples_to_keep)} examples")

    # 8. Verificar límites mínimos
    keep_examples = [ex for ex in examples if ex.example_id in examples_to_keep]
    keep_coverage = analyzer.analyze_coverage(keep_examples)

    include_count = keep_coverage['by_decision'].get('INCLUDE', 0)
    exclude_count = keep_coverage['by_decision'].get('EXCLUDE', 0)

    if include_count < args.min_per_category or exclude_count < args.min_per_category:
        print(f"\n⚠️  WARNING: Consolidated set has too few examples in some categories:")
        print(f"    INCLUDE: {include_count} (min: {args.min_per_category})")
        print(f"    EXCLUDE: {exclude_count} (min: {args.min_per_category})")

        if interactive:
            response = input("\n❓ Continue anyway? [y/N]: ").strip().lower()
            if response not in ['y', 'yes']:
                print("[INFO] Consolidation cancelled.")
                return

    # 9. Guardar resultados
    print("\n[STEP 8] Saving consolidated examples...")

    metadata = {
        "timestamp": datetime.now().isoformat(),
        "original_count": len(examples),
        "consolidated_count": len(examples_to_keep),
        "removed_count": len(examples) - len(examples_to_keep),
        "removed_ids": [ex.example_id for ex in examples if ex.example_id not in examples_to_keep],
        "similarity_threshold": args.similarity_threshold,
        "interactive": interactive
    }

    save_consolidated_examples(examples, examples_to_keep, args.output, args.input, metadata)

    # 10. Generar reporte
    if not args.no_report:
        print("\n[STEP 9] Generating consolidation report...")
        generate_consolidation_report(examples, clusters, coverage, gaps, examples_to_keep, args.output)

    # Resumen final
    print("\n" + "="*70)
    print("CONSOLIDATION COMPLETE")
    print("="*70)
    print(f"Original examples: {len(examples)}")
    print(f"Consolidated examples: {len(examples_to_keep)}")
    print(f"Removed: {len(examples) - len(examples_to_keep)}")
    print(f"\nOutput file: {args.output}")
    print("\nNext steps:")
    print(f"1. Review consolidated examples in: {args.output}")
    print(f"2. Use with prompt generator:")
    print(f"   python prompt_generator_criterios_v2.py --few-shot {args.output}")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
