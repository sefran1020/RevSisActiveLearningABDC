#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validador de Archivos de Entrada para Sistema de Screening
Verifica que todos los archivos necesarios estén presentes y correctamente formateados.
"""

import os
import re
import json
import argparse
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple

class Colors:
    """ANSI color codes"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text: str):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"{Colors.BOLD}{text}{Colors.END}")
    print("="*70)

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_info(text: str):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

def validate_propuesta_revision(filepath: str) -> Tuple[bool, List[str]]:
    """
    Validar archivo propuestaRevision.txt
    Returns: (is_valid, list_of_issues)
    """
    issues = []

    if not os.path.exists(filepath):
        issues.append(f"Archivo no encontrado: {filepath}")
        return False, issues

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check for [COMPLETAR] markers (should be filled)
    completar_count = content.count('[COMPLETAR')
    if completar_count > 0:
        issues.append(f"Hay {completar_count} campos marcados con [COMPLETAR] que deben ser completados")

    # Check for search query block
    if '```' not in content:
        issues.append("No se encontró cadena de búsqueda entre ``` (bloques de código)")
    else:
        # Extract search query
        code_blocks = re.findall(r'```(?:scopus|wos|pubmed)?\s*\n(.*?)\n```', content, re.DOTALL | re.IGNORECASE)
        if not code_blocks:
            issues.append("Cadena de búsqueda presente pero mal formateada (debe estar entre ```)")
        else:
            query = code_blocks[0]
            # Check for boolean operators
            if 'AND' not in query.upper() and 'OR' not in query.upper():
                issues.append("Cadena de búsqueda no contiene operadores booleanos (AND/OR)")

            # Check for sufficient structure (at least 2 concepts)
            and_count = query.upper().count(' AND ')
            if and_count < 1:
                issues.append("Cadena de búsqueda debe tener al menos 2 conceptos unidos por AND")

    # Check for PICO structure
    if 'P (Población/Problema)' not in content or 'I (Intervención)' not in content:
        issues.append("Falta estructura PICO completa (P, I, C, O)")

    # Check for objective
    if 'Objetivo' not in content or content.count('Objetivo') < 2:
        issues.append("Falta sección de Objetivo")

    return len(issues) == 0, issues

def validate_few_shot_examples(filepath: str) -> Tuple[bool, List[str]]:
    """
    Validar archivo few_shot_examples.txt
    Returns: (is_valid, list_of_issues)
    """
    issues = []

    if not os.path.exists(filepath):
        issues.append(f"Archivo no encontrado: {filepath}")
        return False, issues

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check for [COMPLETAR] markers
    if '[COMPLETAR' in content:
        issues.append("Hay campos marcados con [COMPLETAR] que deben ser completados")

    # Count examples
    examples = re.findall(r'EXAMPLE:\s*\d+', content, re.IGNORECASE)
    example_count = len(examples)

    if example_count == 0:
        issues.append("No se encontraron ejemplos en el archivo")
        return False, issues
    elif example_count < 6:
        issues.append(f"Solo hay {example_count} ejemplos. Se recomiendan al menos 8-12 ejemplos (mínimo 6)")

    # Parse examples
    blocks = re.split(r'\n---+\n', content)
    valid_examples = 0
    include_count = 0
    exclude_count = 0

    for block in blocks:
        block = block.strip()
        if not block or block.startswith('#'):
            continue

        # Check required fields
        has_title = bool(re.search(r'TITLE:\s*.+', block, re.IGNORECASE))
        has_abstract = bool(re.search(r'ABSTRACT:\s*.+', block, re.IGNORECASE))
        has_decision = bool(re.search(r'DECISION:\s*(INCLUDE|EXCLUDE)', block, re.IGNORECASE))
        has_score = bool(re.search(r'SCORE:\s*[\d.]+', block, re.IGNORECASE))
        has_justification = bool(re.search(r'JUSTIFICATION:\s*.+', block, re.IGNORECASE))

        if all([has_title, has_abstract, has_decision, has_score, has_justification]):
            valid_examples += 1

            # Count INCLUDE/EXCLUDE
            decision_match = re.search(r'DECISION:\s*(INCLUDE|EXCLUDE)', block, re.IGNORECASE)
            if decision_match:
                if decision_match.group(1).upper() == 'INCLUDE':
                    include_count += 1
                else:
                    exclude_count += 1

            # Check if justification cites quotes from abstract
            justification_match = re.search(r'JUSTIFICATION:\s*(.+)', block, re.IGNORECASE | re.DOTALL)
            if justification_match:
                justification = justification_match.group(1)
                # Check for quotes
                if '"' not in justification and "'" not in justification:
                    issues.append(f"Ejemplo sin citas: La justificación debe citar frases específicas entre comillas")

    if valid_examples < example_count:
        issues.append(f"Solo {valid_examples} de {example_count} ejemplos tienen todos los campos requeridos")

    if include_count == 0:
        issues.append("No hay ejemplos INCLUDE. Se necesitan al menos 3 ejemplos positivos")
    elif include_count < 3:
        issues.append(f"Solo {include_count} ejemplos INCLUDE. Se recomiendan al menos 3")

    if exclude_count == 0:
        issues.append("No hay ejemplos EXCLUDE. Se necesitan al menos 3 ejemplos negativos")
    elif exclude_count < 3:
        issues.append(f"Solo {exclude_count} ejemplos EXCLUDE. Se recomiendan al menos 3")

    print_info(f"  Ejemplos válidos encontrados: {valid_examples}")
    print_info(f"  INCLUDE: {include_count}, EXCLUDE: {exclude_count}")

    return len(issues) == 0, issues

def validate_csv(filepath: str) -> Tuple[bool, List[str]]:
    """
    Validar archivo CSV de entrada
    Returns: (is_valid, list_of_issues)
    """
    issues = []

    if not os.path.exists(filepath):
        issues.append(f"Archivo no encontrado: {filepath}")
        return False, issues

    try:
        # Try to read CSV
        df = pd.read_csv(filepath, sep=';', encoding='utf-8-sig', nrows=5)
    except Exception as e:
        issues.append(f"Error leyendo CSV: {str(e)}")
        return False, issues

    # Check required columns
    required_cols = {'Author', 'Year', 'Title', 'Abstract'}
    missing_cols = required_cols - set(df.columns)

    if missing_cols:
        issues.append(f"Columnas faltantes: {', '.join(missing_cols)}")

    # Check if columns have data
    for col in required_cols.intersection(df.columns):
        if df[col].isna().all():
            issues.append(f"Columna '{col}' está completamente vacía")
        elif df[col].isna().sum() > 0:
            empty_count = df[col].isna().sum()
            print_warning(f"  Columna '{col}' tiene {empty_count} valores vacíos en las primeras 5 filas")

    # Load full CSV to get stats
    try:
        df_full = pd.read_csv(filepath, sep=';', encoding='utf-8-sig')
        total_rows = len(df_full)
        print_info(f"  Total de artículos en CSV: {total_rows}")

        if 'Abstract' in df_full.columns:
            abstracts_empty = df_full['Abstract'].isna().sum()
            if abstracts_empty > 0:
                print_warning(f"  {abstracts_empty} artículos sin abstract ({abstracts_empty/total_rows*100:.1f}%)")

        # Check for duplicates
        if 'Title' in df_full.columns:
            duplicates = df_full['Title'].duplicated().sum()
            if duplicates > 0:
                issues.append(f"Se encontraron {duplicates} títulos duplicados. Debe eliminar duplicados antes de procesar")

    except Exception as e:
        print_warning(f"  No se pudo cargar CSV completo para estadísticas: {str(e)}")

    return len(issues) == 0, issues

def validate_env_file() -> Tuple[bool, List[str]]:
    """
    Validar archivo .env con API keys
    Returns: (is_valid, list_of_issues)
    """
    issues = []

    if not os.path.exists('.env'):
        issues.append("Archivo .env no encontrado en la raíz del proyecto")
        issues.append("Debe crear archivo .env con al menos una API key:")
        issues.append("  OPENROUTER_API_KEY=tu_clave_aquí")
        issues.append("  o")
        issues.append("  DEEPSEEK_API_KEY=tu_clave_aquí")
        return False, issues

    with open('.env', 'r') as f:
        env_content = f.read()

    has_openrouter = 'OPENROUTER_API_KEY' in env_content
    has_deepseek = 'DEEPSEEK_API_KEY' in env_content

    if not (has_openrouter or has_deepseek):
        issues.append("No se encontró ninguna API key en .env")
        issues.append("Debe agregar al menos una de:")
        issues.append("  OPENROUTER_API_KEY=tu_clave_aquí")
        issues.append("  DEEPSEEK_API_KEY=tu_clave_aquí")
    else:
        if has_openrouter:
            print_info("  OPENROUTER_API_KEY configurada")
        if has_deepseek:
            print_info("  DEEPSEEK_API_KEY configurada")

    return len(issues) == 0, issues

def main():
    parser = argparse.ArgumentParser(
        description="Validador de archivos de entrada para sistema de screening",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplo:
  python validate_inputs.py
  python validate_inputs.py --csv inFase1.csv
        """
    )

    parser.add_argument('--propuesta', default='archivosIniciales/propuestaRevision.txt',
                       help='Ruta a propuestaRevision.txt')
    parser.add_argument('--few-shot', default='archivosIniciales/few_shot_examples.txt',
                       help='Ruta a few_shot_examples.txt')
    parser.add_argument('--csv', default='inFase1.csv',
                       help='Ruta a CSV de entrada')
    parser.add_argument('--skip-csv', action='store_true',
                       help='No validar CSV (útil antes de exportar desde base de datos)')

    args = parser.parse_args()

    print_header("VALIDADOR DE ARCHIVOS DE ENTRADA")
    print(f"Este script verifica que todos los archivos necesarios estén presentes")
    print(f"y correctamente formateados antes de ejecutar el pipeline.\n")

    all_valid = True

    # Validate propuestaRevision.txt
    print_header("1. Validando propuestaRevision.txt")
    valid, issues = validate_propuesta_revision(args.propuesta)
    if valid:
        print_success(f"Archivo válido: {args.propuesta}")
    else:
        all_valid = False
        print_error(f"Problemas encontrados en {args.propuesta}:")
        for issue in issues:
            print(f"  - {issue}")

    # Validate few_shot_examples.txt
    print_header("2. Validando few_shot_examples.txt")
    valid, issues = validate_few_shot_examples(args.few_shot)
    if valid:
        print_success(f"Archivo válido: {args.few_shot}")
    else:
        all_valid = False
        print_error(f"Problemas encontrados en {args.few_shot}:")
        for issue in issues:
            print(f"  - {issue}")

    # Validate CSV
    if not args.skip_csv:
        print_header("3. Validando CSV de entrada")
        valid, issues = validate_csv(args.csv)
        if valid:
            print_success(f"Archivo válido: {args.csv}")
        else:
            all_valid = False
            print_error(f"Problemas encontrados en {args.csv}:")
            for issue in issues:
                print(f"  - {issue}")
    else:
        print_header("3. Validación de CSV omitida (--skip-csv)")

    # Validate .env
    print_header("4. Validando configuración de API keys")
    valid, issues = validate_env_file()
    if valid:
        print_success("Archivo .env configurado correctamente")
    else:
        all_valid = False
        print_error("Problemas encontrados en .env:")
        for issue in issues:
            print(f"  - {issue}")

    # Final summary
    print_header("RESUMEN DE VALIDACIÓN")
    if all_valid:
        print_success("¡Todos los archivos son válidos!")
        print_info("\nPróximos pasos:")
        print("  1. python search_query_parser.py")
        print("  2. python prompt_generator_criterios_v2.py")
        print("  3. cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json")
        print("  4. python screener_v2.py")
    else:
        print_error("Se encontraron problemas que deben corregirse antes de continuar")
        print_info("\nConsulte:")
        print("  - GUIA_USUARIO.md para instrucciones detalladas")
        print("  - plantillas/README_PLANTILLAS.md para ayuda con plantillas")

    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()
