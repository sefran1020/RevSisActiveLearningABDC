#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Configuraciones Iniciales para Revisión Sistemática (v2.0)
Lee archivos .txt de la carpeta archivosIniciales/ y genera los JSON necesarios
para prompt_generator_criterios.py

NEW in v2.0:
- Soporte para N bloques en la cadena de búsqueda (sin límite de 3)
- Mejora en la extracción automática de conceptos

INPUT:
  - archivosIniciales/equipo.txt
  - archivosIniciales/propuestaRevision.txt

OUTPUT:
  - configuracion/config_team.json
  - configuracion/config_search_query.json
"""

import os
import json
import re
import argparse
from typing import Dict, List


def parse_equipo_txt(filepath: str) -> Dict:
    """
    Parsea equipo.txt y extrae información del equipo.

    Estructura esperada:
    1. Rol:
    Función: ...
    Cualificaciones Específicas: ... (opcional)
    Justificación: ...
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Dividir el contenido en secciones por número de rol (con o sin espacio después del punto)
    # Acepta tanto "\n1. Rol" como "\n1.Rol"
    role_sections = re.split(r'(?=\n\d+\.)', content)

    roles = []

    for section in role_sections:
        if not section.strip():
            continue

        # Extraer número y nombre del rol (primera línea después del número)
        # Formato: "1. Nombre (descripción opcional)" o "1.Nombre"
        first_line = section.strip().split('\n')[0]
        role_header = re.search(r'(\d+)\.\s*(.+)', first_line)
        if not role_header:
            continue

        role_number = role_header.group(1)
        role_name = role_header.group(2).strip().rstrip(':')

        # Extraer Función o Rol (acepta ambos)
        function_match = re.search(r'(?:Función|Rol):\s*([^\n]+(?:\n(?!Cualificaciones|Justificación)[^\n]+)*)', section, re.MULTILINE)
        responsibilities = function_match.group(1).strip() if function_match else ""

        # Extraer Cualificaciones Específicas (si existe)
        expertise_match = re.search(r'Cualificaciones Específicas:\s*([^\n]+(?:\n(?!Justificación:|\d+\.)[^\n]+)*)', section, re.MULTILINE)
        expertise = ""
        if expertise_match:
            # Extraer las líneas de expertise
            expertise_lines = []
            expertise_text = expertise_match.group(1).strip()

            # Buscar líneas después de "Cualificaciones Específicas:"
            additional_lines = re.findall(r'([A-Z][^\n]+(?:LoRaWAN|NB-IoT|MQTT|Sigfox|Edge Computing)[^\n]*)', section)
            if additional_lines:
                expertise = " | ".join(additional_lines)

        # Extraer Justificación
        justification_match = re.search(r'Justificación:\s*([^\n]+(?:\n(?!\d+\.)[^\n]+)*)', section, re.MULTILINE)
        justification = justification_match.group(1).strip() if justification_match else ""

        roles.append({
            "role": role_name,
            "name": "[NOMBRE]",
            "email": "[EMAIL]",
            "responsibilities": responsibilities,
            "justification": justification,
            "expertise": expertise if expertise else None,
            "assignedTo": "TBD"
        })

    return {
        "roles": roles
    }


def parse_propuesta_txt(filepath: str) -> Dict:
    """
    Parsea propuestaRevision.txt y extrae:
    - Pregunta de investigación PICO/SPICE
    - Cadena de búsqueda
    - Conceptos y keywords
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extraer título
    # Formato 1: "### Propuesta 1: Título" o "### Propuesta: Título"
    title_match = re.search(r'###\s*Propuesta\s*\d*:\s*([^\n]+)', content)
    if title_match:
        title = title_match.group(1).strip()
    else:
        # Formato 2: Primera línea no vacía del archivo
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        title = lines[0] if lines else "Systematic Review"

    # Extraer componentes SPICE/PICO (formato: "- S: valor" o "- S (Setting): valor")
    pico = {}
    # Intentar primero el formato con paréntesis: "- P (Population): valor"
    pico_pattern_full = r'-\s*([SPICEO])\s*\(([^)]+)\):\s*([^\n]+)'
    matches_full = list(re.finditer(pico_pattern_full, content))

    if matches_full:
        # Formato con paréntesis encontrado
        for match in matches_full:
            full_name = match.group(2)
            value = match.group(3).strip()
            pico[full_name.lower()] = value
    else:
        # Intentar formato simplificado: "- S: valor"
        pico_pattern_simple = r'-\s*([SPICEO]):\s*([^\n]+)'
        matches_simple = re.finditer(pico_pattern_simple, content)

        # Mapear letras a nombres completos para SPICE
        key_names = {
            'S': 'setting',
            'P': 'perspective',
            'I': 'intervention',
            'C': 'comparison',
            'E': 'evaluation',
            'O': 'outcome'  # Por si se usa PICO con O
        }

        for match in matches_simple:
            key_letter = match.group(1)
            value = match.group(2).strip()
            pico[key_names.get(key_letter, key_letter.lower())] = value

    # Extraer RQ formulada (acepta varios formatos con o sin ":")
    rq_match = re.search(r'(?:RQ Formulada|Pregunta de Investigación Formulada):?\s*\n([^\n]+(?:\n(?!Objetivo)[^\n]+)*)', content, re.IGNORECASE)
    research_question = rq_match.group(1).strip() if rq_match else ""

    # Extraer objetivo (con o sin ":")
    objective_match = re.search(r'Objetivo:?\s*\n([^\n]+(?:\n(?!Cadena)[^\n]+)*)', content)
    objective = objective_match.group(1).strip() if objective_match else ""

    # Extraer cadena de búsqueda de Scopus
    search_string_match = re.search(r'```\s*(TITLE-ABS-KEY.*?)```', content, re.DOTALL)
    search_string = search_string_match.group(1).strip() if search_string_match else ""

    # Extraer período de revisión
    year_match = re.search(r'PUBYEAR\s*>\s*(\d{4})', search_string)
    start_year = int(year_match.group(1)) if year_match else 2020
    current_year = 2025
    review_period = f"{start_year}-{current_year}"

    return {
        "title": title,
        "pico": pico,
        "research_question": research_question,
        "objective": objective,
        "search_string": search_string,
        "review_period": review_period
    }


def generate_concept_name(keywords: List[str]) -> str:
    """
    Genera un nombre descriptivo para un concepto basándose en sus keywords.

    Estrategia:
    1. Toma las primeras 2-3 keywords más representativas
    2. Limpia caracteres especiales y wildcards
    3. Convierte a PascalCase
    4. Elimina palabras duplicadas
    """
    if not keywords:
        return "Concept"

    # Tomar las primeras 2 keywords (las más importantes suelen estar primero)
    representative_keywords = keywords[:2]

    # Limpiar y procesar
    cleaned = []
    seen_words = set()  # Para evitar duplicados

    for kw in representative_keywords:
        # Remover wildcards y caracteres especiales
        clean_kw = re.sub(r'[*\-_]', ' ', kw)
        # Separar por espacios y capitalizar
        words = clean_kw.strip().split()
        # Tomar máximo 2 palabras por keyword
        words = words[:2]

        # Agregar solo palabras únicas (case-insensitive)
        for word in words:
            word_lower = word.lower()
            if word_lower not in seen_words and len(cleaned) < 3:
                cleaned.append(word)
                seen_words.add(word_lower)

    # Si no hay suficientes palabras, tomar de más keywords
    if len(cleaned) < 2 and len(keywords) > 2:
        for kw in keywords[2:4]:
            clean_kw = re.sub(r'[*\-_]', ' ', kw)
            words = clean_kw.strip().split()
            for word in words[:1]:
                word_lower = word.lower()
                if word_lower not in seen_words and len(cleaned) < 3:
                    cleaned.append(word)
                    seen_words.add(word_lower)

    # Convertir a PascalCase
    concept_name = '_'.join(word.capitalize() for word in cleaned)

    return concept_name if concept_name else "Concept"


def extract_concepts_from_search_string(search_string: str) -> List[Dict]:
    """
    Extrae conceptos y keywords de la cadena de búsqueda de Scopus.
    Genera nombres de conceptos automáticamente basándose en las keywords.

    Ejemplo input:
    TITLE-ABS-KEY ( ( "internet of things" OR "IoT" OR "WSN" )
    AND ( "water quality" OR "water monitor*" )
    AND ( sensor* OR lora OR mqtt ) )

    Output: conceptos con nombres como "Internet_Of", "Water_Quality", "Sensor_Lora"

    v2.0: Ahora soporta N bloques (sin límite de 3)
    """
    # Limpiar el string
    search_clean = search_string.replace('TITLE-ABS-KEY', '').strip()

    # Encontrar bloques entre paréntesis principales
    # Buscar patrones: ( keyword1 OR keyword2 OR ... )
    block_pattern = r'\(\s*([^()]+(?:OR[^()]+)+)\s*\)'
    blocks = re.findall(block_pattern, search_clean)

    concepts = []

    # v2.0: Procesar TODOS los bloques encontrados (sin límite)
    for idx, block in enumerate(blocks):
        # Extraer keywords (entre comillas o palabras sueltas)
        keywords = []

        # Primero extraer los que están entre comillas
        quoted = re.findall(r'"([^"]+)"', block)
        keywords.extend(quoted)

        # Luego extraer palabras sueltas (no entre comillas, no OR/AND)
        block_no_quotes = re.sub(r'"[^"]+"', '', block)
        unquoted = re.findall(r'\b(?!OR\b|AND\b)([a-z][a-z0-9*_-]+)\b', block_no_quotes, re.IGNORECASE)
        keywords.extend(unquoted)

        # Limpiar keywords
        keywords = [k.strip() for k in keywords if k.strip() and k.lower() not in ['or', 'and']]

        if keywords:
            # Generar nombre de concepto automáticamente
            concept_name = generate_concept_name(keywords)

            concepts.append({
                "concept": concept_name,
                "operator": "OR",
                "keywords": keywords
            })

    return concepts


def generate_config_team(equipo_data: Dict, propuesta_data: Dict, output_path: str):
    """Genera config_team.json"""

    config = {
        "projectName": propuesta_data["title"],
        "projectLead": "[NOMBRE DEL INVESTIGADOR PRINCIPAL]",
        "reviewPeriod": propuesta_data["review_period"],
        "researchQuestion": propuesta_data["research_question"],
        "picoFramework": propuesta_data["pico"],
        "objective": propuesta_data["objective"],
        "teamRoles": []
    }

    # Agregar roles del equipo
    for role in equipo_data["roles"]:
        role_entry = {
            "role": role["role"],
            "name": role["name"],
            "email": role["email"],
            "responsibilities": role["responsibilities"],
            "justification": role["justification"],
            "assignedTo": role["assignedTo"]
        }

        if role["expertise"]:
            role_entry["expertise"] = role["expertise"]

        config["teamRoles"].append(role_entry)

    # Agregar información adicional
    config["targetJournals"] = [
        "Q1/Q2 journals in Engineering and Computer Science",
        "IEEE Sensors Journal",
        "Sensors",
        "Water Research",
        "Environmental Science and Technology"
    ]

    config["databases"] = [
        "Scopus",
        "IEEE Xplore",
        "ACM Digital Library",
        "Web of Science"
    ]

    config["notes"] = "Este equipo garantiza rigor metodológico, profundidad analítica e impacto de la revisión sistemática, cumpliendo con estándares PRISMA 2020 para publicación en revistas de alto impacto."

    # Guardar archivo
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"[OK] Generado: {output_path}")


def generate_config_search_query(propuesta_data: Dict, output_path: str):
    """Genera config_search_query.json"""

    # Extraer conceptos de la cadena de búsqueda
    concepts = extract_concepts_from_search_string(propuesta_data["search_string"])

    config = {
        "queryName": f"{propuesta_data['title']} - Primary Search Strategy",
        "lastUpdated": "2025-10-17",
        "version": "2.0",
        "description": "Search strategy for systematic review. This file contains the conceptual keyword groups. The script will combine these groups using AND operators.",
        "scopusSearchString": propuesta_data["search_string"],
        "concept_groups": concepts
    }

    # Guardar archivo
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"[OK] Generado: {output_path}")
    print(f"[INFO] Se detectaron {len(concepts)} bloques de conceptos")


def main():
    parser = argparse.ArgumentParser(
        description="Genera config_team.json y config_search_query.json desde archivos .txt",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplo:
  python generar_configs_iniciales.py --input-dir archivosIniciales --output-dir configuracion

Archivos requeridos en input-dir:
  - equipo.txt
  - propuestaRevision.txt

Archivos generados en output-dir:
  - config_team.json
  - config_search_query.json
        """
    )

    parser.add_argument('--input-dir', default='archivosIniciales',
                       help='Directorio con archivos .txt de entrada (default: archivosIniciales)')
    parser.add_argument('--output-dir', default='configuracion',
                       help='Directorio donde guardar los JSON (default: configuracion)')

    args = parser.parse_args()

    print("="*70)
    print("GENERADOR DE CONFIGURACIONES INICIALES v2.0")
    print("="*70)
    print("[INFO] Soporte para N bloques en la cadena de búsqueda")
    print("="*70)

    # Verificar archivos de entrada
    equipo_path = os.path.join(args.input_dir, 'equipo.txt')
    propuesta_path = os.path.join(args.input_dir, 'propuestaRevision.txt')

    if not os.path.exists(equipo_path):
        print(f"[ERROR] No se encuentra {equipo_path}")
        return

    if not os.path.exists(propuesta_path):
        print(f"[ERROR] No se encuentra {propuesta_path}")
        return

    # Crear directorio de salida si no existe
    os.makedirs(args.output_dir, exist_ok=True)

    print("\n[PASO 1] Parseando equipo.txt...")
    equipo_data = parse_equipo_txt(equipo_path)
    print(f"  [OK] Encontrados {len(equipo_data['roles'])} roles")

    print("\n[PASO 2] Parseando propuestaRevision.txt...")
    propuesta_data = parse_propuesta_txt(propuesta_path)
    print(f"  [OK] Proyecto: {propuesta_data['title']}")
    print(f"  [OK] Periodo: {propuesta_data['review_period']}")

    print("\n[PASO 3] Generando config_team.json...")
    team_output = os.path.join(args.output_dir, 'config_team.json')
    generate_config_team(equipo_data, propuesta_data, team_output)

    print("\n[PASO 4] Generando config_search_query.json...")
    search_output = os.path.join(args.output_dir, 'config_search_query.json')
    generate_config_search_query(propuesta_data, search_output)

    print("\n" + "="*70)
    print("[SUCCESS] PROCESO COMPLETADO")
    print("="*70)
    print("\nPróximos pasos:")
    print("1. Revisar los archivos JSON generados")
    print("2. Completar los campos [NOMBRE] y [EMAIL] en config_team.json")
    print("3. Ejecutar: python prompt_generator_criterios.py \\")
    print("             --team configuracion/config_team.json \\")
    print("             --search configuracion/config_search_query.json \\")
    print("             --output configuracion/generated_screening_criteria.json")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
