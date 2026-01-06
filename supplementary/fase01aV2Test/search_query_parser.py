#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parser Adaptativo de Cadenas de Búsqueda para Revisiones Sistemáticas

Extrae automáticamente:
- Bloques AND → Conceptos obligatorios
- Keywords dentro de cada bloque (OR)
- Restricciones temporales (PUBYEAR, años)
- Filtros de tipo de documento (DOCTYPE)
- Estructura de la búsqueda para configuración automática

Soporta formatos:
- Scopus (TITLE-ABS-KEY)
- WoS (TS=)
- PubMed (formato libre con AND/OR)
"""

import re
import json
import argparse
from typing import Dict, List, Tuple, Optional
from pathlib import Path


def extract_search_string_from_file(filepath: str) -> str:
    """
    Extrae la cadena de búsqueda de un archivo de texto.
    Busca bloques entre ``` o detecta patrones de búsqueda.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Intentar extraer de bloque de código markdown
    code_block_pattern = r'```(?:scopus|wos|pubmed)?\s*\n(.*?)\n```'
    matches = re.findall(code_block_pattern, content, re.DOTALL | re.IGNORECASE)

    if matches:
        # Tomar el primer bloque que contenga operadores de búsqueda
        for match in matches:
            if any(op in match.upper() for op in ['AND', 'OR', 'TITLE-ABS-KEY', 'TS=']):
                return match.strip()

    # Si no hay bloques, buscar líneas que contengan patrones de búsqueda
    lines = content.split('\n')
    search_lines = []
    in_search = False

    for line in lines:
        line_upper = line.upper()
        if any(pattern in line_upper for pattern in ['TITLE-ABS-KEY', 'TS=', 'TI=', 'AB=']):
            in_search = True

        if in_search:
            search_lines.append(line)
            # Terminar si encontramos el fin de la query (usualmente con paréntesis cerrado)
            if line.strip().endswith(')') and 'PUBYEAR' in line_upper:
                break

    if search_lines:
        return '\n'.join(search_lines).strip()

    raise ValueError("No se encontró una cadena de búsqueda válida en el archivo")


def clean_search_string(query: str) -> str:
    """
    Limpia la cadena de búsqueda para facilitar el parsing.
    """
    # Remover prefijos de base de datos
    query = re.sub(r'TITLE-ABS-KEY\s*\(', '(', query, flags=re.IGNORECASE)
    query = re.sub(r'TS\s*=\s*\(', '(', query, flags=re.IGNORECASE)

    # Normalizar espacios
    query = re.sub(r'\s+', ' ', query)

    return query.strip()


def extract_year_constraints(query: str) -> Optional[Dict[str, int]]:
    """
    Extrae restricciones temporales de la búsqueda.

    Returns:
        Dict con 'min_year' y/o 'max_year', o None si no hay restricciones
    """
    constraints = {}

    # Patrón Scopus: PUBYEAR > 2019, PUBYEAR < 2026, etc.
    pubyear_patterns = [
        r'PUBYEAR\s*>\s*(\d{4})',
        r'PUBYEAR\s*>=\s*(\d{4})',
        r'PUBYEAR\s*<\s*(\d{4})',
        r'PUBYEAR\s*<=\s*(\d{4})',
    ]

    for pattern in pubyear_patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            year = int(match.group(1))
            if '>' in pattern:
                constraints['min_year'] = year + 1 if '>=' not in pattern else year
            else:
                constraints['max_year'] = year - 1 if '<=' not in pattern else year

    # Patrón alternativo: "2020-2026", "between 2020 and 2026", etc.
    range_match = re.search(r'(\d{4})\s*[-–—]\s*(\d{4})', query)
    if range_match:
        constraints['min_year'] = int(range_match.group(1))
        constraints['max_year'] = int(range_match.group(2))

    return constraints if constraints else None


def extract_doctype_filters(query: str) -> List[str]:
    """
    Extrae filtros de tipo de documento.

    Returns:
        Lista de tipos de documento permitidos (ar=article, cp=conference paper, etc.)
    """
    doctypes = []

    # Patrón Scopus: LIMIT-TO ( DOCTYPE, "ar" )
    doctype_pattern = r'LIMIT-TO\s*\(\s*DOCTYPE\s*,\s*["\'](\w+)["\']\s*\)'
    matches = re.findall(doctype_pattern, query, re.IGNORECASE)

    doctype_map = {
        'ar': 'article',
        'cp': 'conference paper',
        're': 'review',
        'bk': 'book',
        'ch': 'book chapter',
    }

    for match in matches:
        doctype_full = doctype_map.get(match.lower(), match)
        doctypes.append(doctype_full)

    return doctypes


def parse_concept_blocks(query: str) -> List[Dict[str, List[str]]]:
    """
    Parsea bloques AND para extraer conceptos y sus keywords.

    Estrategia:
    1. Identificar bloques entre paréntesis unidos por AND
    2. Dentro de cada bloque, extraer términos unidos por OR
    3. Limpiar comillas y normalizar

    Returns:
        Lista de diccionarios {concept_name: [keywords]}
    """
    # Limpiar query
    query_clean = clean_search_string(query)

    # Extraer solo la parte de keywords (antes de AND PUBYEAR o LIMIT-TO)
    main_query = query_clean
    for terminator in ['AND PUBYEAR', 'AND ( LIMIT-TO', 'LIMIT-TO']:
        if terminator in main_query.upper():
            main_query = main_query[:main_query.upper().index(terminator)]

    # Estrategia: Dividir por AND a nivel superior
    # Usamos un enfoque de contador de paréntesis para respetar anidamiento
    blocks = []
    current_block = ""
    paren_level = 0

    i = 0
    while i < len(main_query):
        char = main_query[i]

        if char == '(':
            paren_level += 1
            current_block += char
        elif char == ')':
            paren_level -= 1
            current_block += char

            # Si cerramos el paréntesis de nivel superior, tenemos un bloque
            if paren_level == 0 and current_block.strip():
                blocks.append(current_block.strip())
                current_block = ""
                # Saltar el AND que viene después
                and_match = re.match(r'\s+AND\s+', main_query[i+1:], re.IGNORECASE)
                if and_match:
                    i += len(and_match.group(0))
        else:
            current_block += char

        i += 1

    # Si quedó algo sin procesar
    if current_block.strip():
        blocks.append(current_block.strip())

    # Procesar cada bloque para extraer keywords
    concept_groups = []

    for idx, block in enumerate(blocks):
        # Remover paréntesis externos
        block = block.strip()
        if block.startswith('(') and block.endswith(')'):
            block = block[1:-1].strip()

        # Extraer términos OR
        # Dividir por OR, respetando comillas
        keywords = []

        # Patrón para extraer términos entre comillas o palabras simples
        terms = re.findall(r'"([^"]+)"|(\w+(?:\s+\w+)*)', block)

        for term_tuple in terms:
            term = term_tuple[0] if term_tuple[0] else term_tuple[1]
            term_clean = term.strip()

            # Filtrar operadores
            if term_clean.upper() not in ['AND', 'OR', 'NOT', '']:
                keywords.append(term_clean)

        # Si no encontramos términos con el patrón anterior, dividir por OR directamente
        if not keywords:
            parts = re.split(r'\s+OR\s+', block, flags=re.IGNORECASE)
            for part in parts:
                # Limpiar comillas y espacios
                term = part.strip().strip('"\'').strip()
                if term.upper() not in ['AND', 'OR', 'NOT', '']:
                    keywords.append(term)

        # Generar nombre de concepto
        if keywords:
            # Usar las primeras palabras del primer keyword como nombre
            first_keyword_words = keywords[0].split()[:3]
            concept_name = '_'.join(first_keyword_words).replace(' ', '_')
            # Limpiar caracteres especiales
            concept_name = re.sub(r'[^\w]', '_', concept_name)
            concept_name = f"Concept_{idx+1}_{concept_name}"

            concept_groups.append({
                "concept": concept_name,
                "keywords": keywords,
                "description": f"Bloque AND #{idx+1} de la búsqueda"
            })

    return concept_groups


def generate_config_from_query(
    query: str,
    query_name: str = "Systematic Review Query",
    description: str = ""
) -> Dict:
    """
    Genera la estructura completa de configuración a partir de una cadena de búsqueda.
    """
    # Extraer componentes
    concept_groups = parse_concept_blocks(query)
    year_constraints = extract_year_constraints(query)
    doctypes = extract_doctype_filters(query)

    config = {
        "queryName": query_name,
        "description": description,
        "originalQuery": query,
        "concept_groups": concept_groups,
        "temporal_constraints": year_constraints,
        "document_types": doctypes if doctypes else ["article", "conference paper"],
        "metadata": {
            "concepts_count": len(concept_groups),
            "total_keywords": sum(len(cg["keywords"]) for cg in concept_groups),
            "has_temporal_filter": year_constraints is not None,
            "has_doctype_filter": len(doctypes) > 0
        }
    }

    return config


def parse_from_file(
    input_file: str,
    output_file: str = "configuracion/config_search_query.json",
    query_name: str = "Systematic Review Query"
):
    """
    Lee archivo con propuesta de revisión, extrae y parsea la cadena de búsqueda.
    """
    print("="*70)
    print("SEARCH QUERY PARSER - Extracción Automática de Estructura")
    print("="*70)

    # 1. Extraer cadena de búsqueda
    print(f"\n[STEP 1] Extrayendo cadena de búsqueda de: {input_file}")
    try:
        query = extract_search_string_from_file(input_file)
        print(f"[OK] Cadena extraída ({len(query)} caracteres)")
        print(f"\n{query[:200]}...\n")
    except Exception as e:
        print(f"[ERROR] No se pudo extraer la cadena: {e}")
        return None

    # 2. Parsear estructura
    print("[STEP 2] Parseando estructura de conceptos...")
    try:
        config = generate_config_from_query(query, query_name)
        print(f"[OK] Estructura parseada:")
        print(f"  - Conceptos detectados: {config['metadata']['concepts_count']}")
        print(f"  - Total keywords: {config['metadata']['total_keywords']}")

        if config['temporal_constraints']:
            print(f"  - Restricción temporal: {config['temporal_constraints']}")

        if config['document_types']:
            print(f"  - Tipos de documento: {', '.join(config['document_types'])}")

        print("\n[INFO] Conceptos detectados:")
        for cg in config['concept_groups']:
            print(f"  • {cg['concept']}: {len(cg['keywords'])} keywords")
            print(f"    Ejemplos: {', '.join(cg['keywords'][:3])}")

    except Exception as e:
        print(f"[ERROR] Error en parsing: {e}")
        import traceback
        traceback.print_exc()
        return None

    # 3. Guardar configuración
    print(f"\n[STEP 3] Guardando configuración en: {output_file}")
    try:
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        print("[SUCCESS] Configuración guardada exitosamente")
    except Exception as e:
        print(f"[ERROR] Error guardando archivo: {e}")
        return None

    print("="*70 + "\n")
    return config


def main():
    parser = argparse.ArgumentParser(
        description="Parser automático de cadenas de búsqueda para revisiones sistemáticas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  # Parsear desde propuestaRevision.txt
  python search_query_parser.py --input archivosIniciales/propuestaRevision.txt

  # Especificar archivo de salida
  python search_query_parser.py --input propuesta.txt --output config_search.json

  # Con nombre personalizado
  python search_query_parser.py --input propuesta.txt --name "Mi Revisión Sistemática"
"""
    )

    parser.add_argument('--input', '-i',
                       default='archivosIniciales/propuestaRevision.txt',
                       help='Archivo con la propuesta (contiene cadena de búsqueda)')
    parser.add_argument('--output', '-o',
                       default='configuracion/config_search_query.json',
                       help='Archivo de salida para configuración parseada')
    parser.add_argument('--name', '-n',
                       default='Systematic Review Query',
                       help='Nombre descriptivo de la revisión')

    args = parser.parse_args()

    result = parse_from_file(
        input_file=args.input,
        output_file=args.output,
        query_name=args.name
    )

    if result:
        print("\n[NEXT STEPS]")
        print("1. Revisar config_search_query.json generado")
        print("2. Ajustar nombres de conceptos si es necesario")
        print("3. Ejecutar: python prompt_generator_criterios.py")


if __name__ == "__main__":
    main()
