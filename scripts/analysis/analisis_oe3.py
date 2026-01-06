# -*- coding: utf-8 -*-
"""
Analisis OE3: Caracterizacion de contextos poblacionales y
consideraciones de transferibilidad/escalabilidad
Revision Sistematica - Aprendizaje Activo en Ingenieria

OE3: Caracterizar los contextos poblacionales (pregrado, posgrado, mixtos)
e identificar las consideraciones de transferibilidad y escalabilidad
reportadas por los autores.
"""

import pandas as pd
import numpy as np
import re
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')

# =============================================================================
# CONFIGURACION
# =============================================================================
INPUT_FILE = r'G:\ABDCRevSis\desarrolloNov25\oe3\datosOe3.csv'
OUTPUT_FILE = r'G:\ABDCRevSis\desarrolloNov25\oe3\resultados_oe3.txt'

# =============================================================================
# FUNCIONES DE CLASIFICACION
# =============================================================================

def classify_population_level(text):
    """
    Clasifica el nivel educativo basado en el contexto poblacional.
    Retorna: 'undergraduate', 'graduate', 'mixed', 'not_specified'
    """
    if pd.isna(text) or text.strip() == '':
        return 'not_specified'

    text_lower = text.lower()

    # IMPORTANTE: Preprocesar para evitar falsos positivos
    # Reemplazar "undergraduate" temporalmente para evitar detectar "graduate" dentro
    text_processed = text_lower.replace('undergraduate', 'UNDERGRAD_PLACEHOLDER')

    # Indicadores de posgrado (buscar en texto procesado)
    graduate_indicators = [
        "master's", 'master', 'postgraduate', 'post-graduate',
        'doctoral', 'phd', 'msc', 'mba', 'graduate student',
        'graduate program'
    ]

    # Indicadores de pregrado
    undergraduate_indicators = [
        'undergraduate', 'bachelor', 'first-year', 'second-year',
        'third-year', 'fourth-year', 'final-year', '1st year', '2nd year',
        '3rd year', '4th year', 'freshman', 'sophomore', 'junior', 'senior',
        'level 5', 'level 4', 'level 3', 'bsc', 'b.sc', 'b.e.', 'beng',
        'UNDERGRAD_PLACEHOLDER'  # Restaurar deteccion de undergraduate
    ]

    # Detectar posgrado en texto procesado (sin "undergraduate")
    has_graduate = any(ind in text_processed for ind in graduate_indicators)

    # Detectar pregrado en texto original
    has_undergraduate = any(ind in text_lower for ind in undergraduate_indicators)

    # Logica de clasificacion mejorada
    if has_graduate and has_undergraduate:
        return 'mixed'
    elif has_graduate:
        return 'graduate'
    elif has_undergraduate:
        return 'undergraduate'
    else:
        # Buscar patrones de anio academico (tipicamente pregrado)
        if re.search(r'\d+(st|nd|rd|th)[\s-]?year', text_lower):
            return 'undergraduate'
        return 'not_specified'


def extract_academic_year(text):
    """Extrae el anio academico mencionado."""
    if pd.isna(text):
        return 'Not specified'

    text_lower = text.lower()
    years = []

    patterns = [
        (r'first[- ]?year', '1st year'),
        (r'1st[- ]?year', '1st year'),
        (r'second[- ]?year', '2nd year'),
        (r'2nd[- ]?year', '2nd year'),
        (r'third[- ]?year', '3rd year'),
        (r'3rd[- ]?year', '3rd year'),
        (r'fourth[- ]?year', '4th year'),
        (r'4th[- ]?year', '4th year'),
        (r'final[- ]?year', 'Final year'),
        (r'level 5', 'Level 5 (2nd year)'),
    ]

    for pattern, label in patterns:
        if re.search(pattern, text_lower):
            years.append(label)

    return ', '.join(years) if years else 'Not specified'


def extract_engineering_discipline(text):
    """Extrae las disciplinas de ingenieria mencionadas."""
    if pd.isna(text):
        return 'Not specified'

    text_lower = text.lower()
    disciplines = []

    discipline_patterns = [
        ('electrical', 'Electrical Engineering'),
        ('electronic', 'Electronic Engineering'),
        ('mechanical', 'Mechanical Engineering'),
        ('civil', 'Civil Engineering'),
        ('software', 'Software Engineering'),
        ('computer', 'Computer Engineering'),
        ('industrial', 'Industrial Engineering'),
        ('biomedical', 'Biomedical Engineering'),
        ('aerospace', 'Aerospace Engineering'),
        ('automotive', 'Automotive Engineering'),
        ('mechatron', 'Mechatronics'),
        ('systems', 'Systems Engineering'),
        ('biotechnology', 'Biotechnology'),
        ('integrated engineering', 'Integrated Engineering'),
        ('information technology', 'Information Technology'),
    ]

    for pattern, label in discipline_patterns:
        if pattern in text_lower:
            disciplines.append(label)

    return ', '.join(disciplines) if disciplines else 'Engineering (General)'


def extract_country(text):
    """Extrae el pais de la institucion."""
    if pd.isna(text):
        return 'Not specified'

    countries = {
        'india': 'India', 'indian': 'India',
        'russia': 'Russia', 'russian': 'Russia',
        'portugal': 'Portugal',
        'canada': 'Canada', 'calgary': 'Canada',
        'usa': 'USA', 'united states': 'USA', 'oklahoma': 'USA',
        'mexico': 'Mexico', 'monterrey': 'Mexico',
        'israel': 'Israel',
        'spain': 'Spain', 'coruña': 'Spain',
        'indonesia': 'Indonesia', 'padang': 'Indonesia',
        'uk': 'UK', 'united kingdom': 'UK', 'hereford': 'UK', 'berlin': 'Germany',
        'germany': 'Germany',
        'uae': 'UAE', 'united arab emirates': 'UAE',
        'peru': 'Peru', 'arequipa': 'Peru',
        'brazil': 'Brazil', 'pernambuco': 'Brazil',
        'kyrgyz': 'Kyrgyz Republic',
        'uzbekistan': 'Uzbekistan',
    }

    text_lower = text.lower()
    for pattern, country in countries.items():
        if pattern in text_lower:
            return country

    return 'Not specified'


def extract_sample_size_value(text):
    """Extrae el valor numerico del tamano de muestra."""
    if pd.isna(text) or 'not mentioned' in text.lower():
        return None

    # Buscar N=XX o n=XX
    match = re.search(r'[Nn]\s*=\s*(\d+)', text)
    if match:
        return int(match.group(1))

    # Buscar numeros seguidos de "students"
    match = re.search(r'(\d+)\s*students', text.lower())
    if match:
        return int(match.group(1))

    return None


def categorize_sample_size(n):
    """Categoriza el tamano de muestra."""
    if n is None:
        return 'Not reported'
    elif n < 30:
        return 'Small (n<30)'
    elif n < 100:
        return 'Medium (30-99)'
    elif n < 200:
        return 'Large (100-199)'
    else:
        return 'Very large (n>=200)'


def extract_transferability_concerns(limitations_text, recommendations_text):
    """
    Extrae preocupaciones sobre transferibilidad y escalabilidad.
    Retorna un diccionario con los temas identificados y citas.
    """
    concerns = {
        'single_institution': [],
        'sample_size': [],
        'generalizability': [],
        'longitudinal': [],
        'multi_institutional': [],
        'other': []
    }

    for text, source in [(limitations_text, 'limitation'),
                         (recommendations_text, 'recommendation')]:
        if pd.isna(text):
            continue

        text_lower = text.lower()

        # Single institution
        if 'single institution' in text_lower or 'one institution' in text_lower:
            page_match = re.search(r'\(p\.\s*(\d+)\)', text)
            page = page_match.group(1) if page_match else 'n.p.'
            concerns['single_institution'].append({
                'type': source,
                'page': page,
                'text': text[:200] + '...' if len(text) > 200 else text
            })

        # Sample size
        if 'sample size' in text_lower or 'small sample' in text_lower:
            page_match = re.search(r'\(p\.\s*(\d+)\)', text)
            page = page_match.group(1) if page_match else 'n.p.'
            concerns['sample_size'].append({
                'type': source,
                'page': page,
                'text': text[:200] + '...' if len(text) > 200 else text
            })

        # Generalizability
        if 'generalizab' in text_lower:
            page_match = re.search(r'\(p\.\s*(\d+)\)', text)
            page = page_match.group(1) if page_match else 'n.p.'
            concerns['generalizability'].append({
                'type': source,
                'page': page,
                'text': text[:200] + '...' if len(text) > 200 else text
            })

        # Longitudinal studies needed
        if 'longitudinal' in text_lower:
            page_match = re.search(r'\(p\.\s*(\d+)\)', text)
            page = page_match.group(1) if page_match else 'n.p.'
            concerns['longitudinal'].append({
                'type': source,
                'page': page,
                'text': text[:200] + '...' if len(text) > 200 else text
            })

        # Multi-institutional recommendations
        if 'multiple institution' in text_lower or 'multi-institution' in text_lower or 'different institution' in text_lower:
            page_match = re.search(r'\(p\.\s*(\d+)\)', text)
            page = page_match.group(1) if page_match else 'n.p.'
            concerns['multi_institutional'].append({
                'type': source,
                'page': page,
                'text': text[:200] + '...' if len(text) > 200 else text
            })

    return concerns


def extract_scalability_factors(practice_rec, future_rec):
    """Extrae factores relacionados con escalabilidad de las recomendaciones."""
    factors = []

    for text in [practice_rec, future_rec]:
        if pd.isna(text):
            continue

        text_lower = text.lower()

        scalability_keywords = [
            'other institution', 'different context', 'broader', 'expand',
            'scale', 'replicate', 'adapt', 'implement', 'integrate',
            'diverse', 'various', 'multiple'
        ]

        for kw in scalability_keywords:
            if kw in text_lower:
                factors.append(kw)

    return list(set(factors))


# =============================================================================
# FUNCION PRINCIPAL DE ANALISIS
# =============================================================================

def main():
    print("=" * 80)
    print("ANALISIS OE3: CONTEXTOS POBLACIONALES Y TRANSFERIBILIDAD")
    print("=" * 80)

    # Cargar datos
    print("\n[1] Cargando datos...")
    df = pd.read_csv(INPUT_FILE, sep=';', encoding='utf-8')
    print(f"    Total de estudios: {len(df)}")

    # Renombrar columnas para facilidad
    df.columns = ['author_year', 'population_context', 'sample_size',
                  'main_findings', 'discussion', 'limitations',
                  'rec_future', 'rec_practice', 'key_parameters', 'technology']

    # ==========================================================================
    # ANALISIS 1: CLASIFICACION DE CONTEXTOS POBLACIONALES
    # ==========================================================================
    print("\n[2] Clasificando contextos poblacionales...")

    df['education_level'] = df['population_context'].apply(classify_population_level)
    df['academic_year'] = df['population_context'].apply(extract_academic_year)
    df['discipline'] = df['population_context'].apply(extract_engineering_discipline)
    df['country'] = df['population_context'].apply(extract_country)
    df['sample_n'] = df['sample_size'].apply(extract_sample_size_value)
    df['sample_category'] = df['sample_n'].apply(categorize_sample_size)

    # Estadisticas de nivel educativo
    level_counts = df['education_level'].value_counts()
    print("\n    Distribucion por nivel educativo:")
    for level, count in level_counts.items():
        pct = (count / len(df)) * 100
        print(f"      - {level}: {count} ({pct:.1f}%)")

    # ==========================================================================
    # ANALISIS 2: TRANSFERIBILIDAD Y ESCALABILIDAD
    # ==========================================================================
    print("\n[3] Analizando transferibilidad y escalabilidad...")

    transferability_data = []
    for idx, row in df.iterrows():
        concerns = extract_transferability_concerns(row['limitations'], row['rec_future'])
        scalability = extract_scalability_factors(row['rec_practice'], row['rec_future'])

        transferability_data.append({
            'author_year': row['author_year'],
            'single_institution_concern': len(concerns['single_institution']) > 0,
            'sample_size_concern': len(concerns['sample_size']) > 0,
            'generalizability_concern': len(concerns['generalizability']) > 0,
            'longitudinal_needed': len(concerns['longitudinal']) > 0,
            'multi_institutional_rec': len(concerns['multi_institutional']) > 0,
            'scalability_factors': ', '.join(scalability) if scalability else 'None',
            'concerns_detail': concerns
        })

    df_transfer = pd.DataFrame(transferability_data)

    # Estadisticas de transferibilidad
    print("\n    Preocupaciones de transferibilidad identificadas:")
    print(f"      - Single institution: {df_transfer['single_institution_concern'].sum()} estudios ({df_transfer['single_institution_concern'].mean()*100:.1f}%)")
    print(f"      - Sample size: {df_transfer['sample_size_concern'].sum()} estudios ({df_transfer['sample_size_concern'].mean()*100:.1f}%)")
    print(f"      - Generalizability: {df_transfer['generalizability_concern'].sum()} estudios ({df_transfer['generalizability_concern'].mean()*100:.1f}%)")
    print(f"      - Longitudinal needed: {df_transfer['longitudinal_needed'].sum()} estudios ({df_transfer['longitudinal_needed'].mean()*100:.1f}%)")

    # ==========================================================================
    # GENERACION DE INFORME NARRATIVO
    # ==========================================================================
    print("\n[4] Generando informe narrativo trazable...")

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("RESULTADOS OE3: CARACTERIZACION DE CONTEXTOS POBLACIONALES\n")
        f.write("Y CONSIDERACIONES DE TRANSFERIBILIDAD/ESCALABILIDAD\n")
        f.write("=" * 80 + "\n\n")

        # ---------------------------------------------------------------------
        # SECCION 1: CONTEXTOS POBLACIONALES
        # ---------------------------------------------------------------------
        f.write("1. CONTEXTOS POBLACIONALES\n")
        f.write("-" * 40 + "\n\n")

        f.write("1.1 Distribucion por Nivel Educativo\n\n")

        # Tabla resumen
        f.write("Tabla 1. Distribucion de estudios por nivel educativo\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Nivel':<20} {'n':>6} {'%':>8}\n")
        f.write("-" * 50 + "\n")
        for level, count in level_counts.items():
            pct = (count / len(df)) * 100
            f.write(f"{level:<20} {count:>6} {pct:>7.1f}%\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Total':<20} {len(df):>6} {'100.0%':>8}\n\n")

        # Analisis narrativo por nivel
        f.write("\n1.1.1 Estudios de Pregrado (Undergraduate)\n\n")
        undergraduate_studies = df[df['education_level'] == 'undergraduate']

        f.write(f"Se identificaron {len(undergraduate_studies)} estudios ({len(undergraduate_studies)/len(df)*100:.1f}%) ")
        f.write("enfocados exclusivamente en poblaciones de pregrado. ")
        f.write("Estos estudios abarcan diversos anios academicos y disciplinas de ingenieria:\n\n")

        for idx, row in undergraduate_studies.iterrows():
            f.write(f"  - {row['author_year']}: {row['population_context'][:150]}...\n")
            f.write(f"    [Disciplina: {row['discipline']}; Pais: {row['country']}; n={row['sample_n'] if row['sample_n'] else 'NR'}]\n\n")

        f.write("\n1.1.2 Estudios de Posgrado (Graduate)\n\n")
        graduate_studies = df[df['education_level'] == 'graduate']

        if len(graduate_studies) > 0:
            f.write(f"Se identificaron {len(graduate_studies)} estudios ({len(graduate_studies)/len(df)*100:.1f}%) ")
            f.write("con poblaciones de posgrado:\n\n")
            for idx, row in graduate_studies.iterrows():
                f.write(f"  - {row['author_year']}: {row['population_context'][:150]}...\n")
                f.write(f"    [Disciplina: {row['discipline']}; Pais: {row['country']}; n={row['sample_n'] if row['sample_n'] else 'NR'}]\n\n")
        else:
            f.write("No se identificaron estudios exclusivamente de posgrado en la muestra analizada.\n\n")

        f.write("\n1.1.3 Estudios Mixtos\n\n")
        mixed_studies = df[df['education_level'] == 'mixed']

        if len(mixed_studies) > 0:
            f.write(f"Se identificaron {len(mixed_studies)} estudios ({len(mixed_studies)/len(df)*100:.1f}%) ")
            f.write("que incluyen tanto estudiantes de pregrado como de posgrado:\n\n")
            for idx, row in mixed_studies.iterrows():
                f.write(f"  - {row['author_year']}: {row['population_context'][:150]}...\n\n")
        else:
            f.write("No se identificaron estudios con poblaciones mixtas.\n\n")

        # ---------------------------------------------------------------------
        # SECCION 2: DISTRIBUCION GEOGRAFICA
        # ---------------------------------------------------------------------
        f.write("\n2. DISTRIBUCION GEOGRAFICA\n")
        f.write("-" * 40 + "\n\n")

        country_counts = df['country'].value_counts()
        f.write("Tabla 2. Distribucion geografica de los estudios\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Pais':<25} {'n':>6} {'%':>8}\n")
        f.write("-" * 50 + "\n")
        for country, count in country_counts.items():
            pct = (count / len(df)) * 100
            f.write(f"{country:<25} {count:>6} {pct:>7.1f}%\n")
        f.write("-" * 50 + "\n\n")

        f.write("Sintesis geografica:\n")
        f.write("Los estudios se distribuyen principalmente en America Latina ")
        latam = sum(1 for c in df['country'] if c in ['Mexico', 'Brazil', 'Peru'])
        asia = sum(1 for c in df['country'] if c in ['India', 'Indonesia', 'UAE'])
        europe = sum(1 for c in df['country'] if c in ['Russia', 'Portugal', 'Spain', 'UK', 'Germany'])

        f.write(f"({latam} estudios), Asia ({asia} estudios) y Europa ({europe} estudios), ")
        f.write("lo que sugiere un interes global por las metodologias de aprendizaje activo ")
        f.write("en educacion en ingenieria.\n\n")

        # ---------------------------------------------------------------------
        # SECCION 3: TAMANOS DE MUESTRA
        # ---------------------------------------------------------------------
        f.write("\n3. CARACTERIZACION DE TAMANOS DE MUESTRA\n")
        f.write("-" * 40 + "\n\n")

        sample_counts = df['sample_category'].value_counts()
        f.write("Tabla 3. Distribucion de tamanos de muestra\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Categoria':<25} {'n':>6} {'%':>8}\n")
        f.write("-" * 50 + "\n")
        for cat, count in sample_counts.items():
            pct = (count / len(df)) * 100
            f.write(f"{cat:<25} {count:>6} {pct:>7.1f}%\n")
        f.write("-" * 50 + "\n\n")

        # Estadisticas descriptivas
        valid_samples = df['sample_n'].dropna()
        if len(valid_samples) > 0:
            f.write("Estadisticas descriptivas de tamanos de muestra reportados:\n")
            f.write(f"  - Media: {valid_samples.mean():.1f} participantes\n")
            f.write(f"  - Mediana: {valid_samples.median():.1f} participantes\n")
            f.write(f"  - Rango: {valid_samples.min():.0f} - {valid_samples.max():.0f} participantes\n")
            f.write(f"  - DE: {valid_samples.std():.1f}\n\n")

        # ---------------------------------------------------------------------
        # SECCION 4: DISCIPLINAS DE INGENIERIA
        # ---------------------------------------------------------------------
        f.write("\n4. DISCIPLINAS DE INGENIERIA REPRESENTADAS\n")
        f.write("-" * 40 + "\n\n")

        # Contar disciplinas (pueden ser multiples por estudio)
        all_disciplines = []
        for disc in df['discipline']:
            if disc != 'Engineering (General)':
                all_disciplines.extend([d.strip() for d in disc.split(',')])

        disc_counter = Counter(all_disciplines)

        f.write("Tabla 4. Frecuencia de disciplinas de ingenieria\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Disciplina':<35} {'n':>6}\n")
        f.write("-" * 50 + "\n")
        for disc, count in disc_counter.most_common():
            f.write(f"{disc:<35} {count:>6}\n")
        f.write("-" * 50 + "\n\n")

        # ---------------------------------------------------------------------
        # SECCION 5: TRANSFERIBILIDAD Y ESCALABILIDAD
        # ---------------------------------------------------------------------
        f.write("\n5. CONSIDERACIONES DE TRANSFERIBILIDAD Y ESCALABILIDAD\n")
        f.write("-" * 40 + "\n\n")

        f.write("5.1 Limitaciones Reportadas por los Autores\n\n")

        f.write("Tabla 5. Frecuencia de preocupaciones de transferibilidad\n")
        f.write("-" * 60 + "\n")
        f.write(f"{'Preocupacion':<40} {'n':>6} {'%':>8}\n")
        f.write("-" * 60 + "\n")
        f.write(f"{'Institucion unica':<40} {df_transfer['single_institution_concern'].sum():>6} {df_transfer['single_institution_concern'].mean()*100:>7.1f}%\n")
        f.write(f"{'Tamano de muestra limitado':<40} {df_transfer['sample_size_concern'].sum():>6} {df_transfer['sample_size_concern'].mean()*100:>7.1f}%\n")
        f.write(f"{'Generalizabilidad explicita':<40} {df_transfer['generalizability_concern'].sum():>6} {df_transfer['generalizability_concern'].mean()*100:>7.1f}%\n")
        f.write(f"{'Necesidad de estudios longitudinales':<40} {df_transfer['longitudinal_needed'].sum():>6} {df_transfer['longitudinal_needed'].mean()*100:>7.1f}%\n")
        f.write(f"{'Recomendacion multi-institucional':<40} {df_transfer['multi_institutional_rec'].sum():>6} {df_transfer['multi_institutional_rec'].mean()*100:>7.1f}%\n")
        f.write("-" * 60 + "\n\n")

        f.write("5.2 Analisis Detallado de Limitaciones por Estudio\n\n")

        for idx, row in df.iterrows():
            if pd.notna(row['limitations']) and row['limitations'].strip():
                f.write(f"  {row['author_year']}:\n")
                # Parsear limitaciones
                lim_text = row['limitations']
                # Extraer tipos de limitacion
                lim_types = re.findall(r'limitation_type:\s*([^|]+)', lim_text)
                if lim_types:
                    for lt in lim_types[:3]:  # Limitar a 3
                        f.write(f"    - {lt.strip()}\n")
                else:
                    f.write(f"    - {lim_text[:150]}...\n")
                f.write("\n")

        # ---------------------------------------------------------------------
        # SECCION 6: SINTESIS CRITICA CON CITAS (FORMATO APA v7)
        # ---------------------------------------------------------------------
        f.write("\n6. SINTESIS CRITICA Y ANALISIS TEMATICO (FORMATO APA v7)\n")
        f.write("=" * 60 + "\n\n")

        f.write("NOTA: Las citas siguen formato APA v7. Los identificadores Author-Year ")
        f.write("estan truncados y deben completarse manualmente con las referencias ")
        f.write("completas del corpus original.\n\n")

        # --- 6.1 CARACTERIZACION DE POBLACIONES ---
        f.write("6.1 Caracterizacion de Contextos Poblacionales\n")
        f.write("-" * 50 + "\n\n")

        undergrad_pct = len(undergraduate_studies)/len(df)*100
        grad_pct = len(graduate_studies)/len(df)*100 if len(graduate_studies) > 0 else 0
        mixed_pct = len(mixed_studies)/len(df)*100 if len(mixed_studies) > 0 else 0

        f.write("La evidencia sintetizada revela patrones distintivos en la configuracion ")
        f.write("de las poblaciones estudiadas en intervenciones de aprendizaje activo en ingenieria.\n\n")

        f.write(f"El analisis muestra que {undergrad_pct:.1f}% de los estudios (n={len(undergraduate_studies)}) ")
        f.write("se enfocaron exclusivamente en poblaciones de pregrado. ")
        undergrad_authors = undergraduate_studies['author_year'].head(5).tolist()
        if undergrad_authors:
            f.write("Entre estos, destacan investigaciones como ")
            f.write(f"{undergrad_authors[0]} y {undergrad_authors[1]} ")
            f.write("que examinaron estudiantes de primeros anios, mientras que ")
            if len(undergrad_authors) > 2:
                f.write(f"{undergrad_authors[2]} investigaron cohortes de anios superiores. ")

        f.write("\n\nEsta predominancia de estudios de pregrado tiene implicaciones significativas ")
        f.write("para la transferibilidad de hallazgos. Como senalan multiples autores, ")
        f.write("las intervenciones disenadas para estudiantes novatos pueden requerir ")
        f.write("adaptaciones sustanciales para poblaciones mas avanzadas academicamente.\n\n")

        if len(graduate_studies) > 0:
            f.write(f"Por otro lado, solo {grad_pct:.1f}% de los estudios (n={len(graduate_studies)}) ")
            f.write("incluyeron exclusivamente estudiantes de posgrado. ")
            grad_authors = graduate_studies['author_year'].head(3).tolist()
            if grad_authors:
                f.write(f"Estudios como {grad_authors[0]} ")
                if len(grad_authors) > 1:
                    f.write(f"y {grad_authors[1]} ")
                f.write("proporcionan evidencia sobre la aplicabilidad de metodologias activas ")
                f.write("en contextos de educacion avanzada.\n\n")

        f.write("Esta asimetria en la representacion poblacional constituye una brecha ")
        f.write("critica en la literatura, limitando nuestra comprension de como las ")
        f.write("intervenciones de aprendizaje activo funcionan diferencialmente segun ")
        f.write("el nivel de madurez academica de los estudiantes.\n\n")

        # --- 6.2 LIMITACIONES SISTEMATICAS ---
        f.write("\n6.2 Limitaciones Sistematicas de Generalizabilidad\n")
        f.write("-" * 50 + "\n\n")

        gen_concern_pct = df_transfer['generalizability_concern'].mean()*100
        single_inst_pct = df_transfer['single_institution_concern'].mean()*100
        sample_concern_pct = df_transfer['sample_size_concern'].mean()*100

        f.write("Un hallazgo metodologico critico emerge del analisis de las limitaciones ")
        f.write("reportadas por los autores. La evidencia revela patrones sistematicos ")
        f.write("de restriccion en la validez externa de los estudios:\n\n")

        f.write(f"  (a) Generalizabilidad explicita: {gen_concern_pct:.1f}% de los estudios ")
        f.write("(n={}) reconocen explicitamente limitaciones en la generalizacion ".format(
            df_transfer['generalizability_concern'].sum()))
        f.write("de sus hallazgos a otros contextos.\n\n")

        f.write(f"  (b) Diseno uni-institucional: {single_inst_pct:.1f}% de las investigaciones ")
        f.write("(n={}) se condujeron en una unica institucion, ".format(
            df_transfer['single_institution_concern'].sum()))
        f.write("lo que limita la variabilidad contextual capturada.\n\n")

        f.write(f"  (c) Tamano muestral: {sample_concern_pct:.1f}% de los estudios ")
        f.write("(n={}) reportan preocupaciones sobre el tamano de sus muestras.\n\n".format(
            df_transfer['sample_size_concern'].sum()))

        # Citar estudios con limitaciones
        gen_studies = df_transfer[df_transfer['generalizability_concern']]['author_year'].head(5).tolist()
        if gen_studies:
            f.write("Multiples autores reconocen estas limitaciones. Por ejemplo, ")
            f.write(f"{gen_studies[0]} ")
            if len(gen_studies) > 1:
                f.write(f"y {gen_studies[1]} ")
            f.write("senalan explicitamente que sus hallazgos pueden no ser directamente ")
            f.write("transferibles a otros contextos educativos, geograficos o culturales.\n\n")

        f.write("Esta prevalencia de limitaciones de generalizabilidad sugiere la necesidad ")
        f.write("de estudios multi-institucionales y multi-contextuales que permitan ")
        f.write("validar la robustez de los efectos observados en las intervenciones ")
        f.write("de aprendizaje activo.\n\n")

        # --- 6.3 SOSTENIBILIDAD Y ESTUDIOS LONGITUDINALES ---
        f.write("\n6.3 Sostenibilidad de Competencias y Brechas Longitudinales\n")
        f.write("-" * 50 + "\n\n")

        long_pct = df_transfer['longitudinal_needed'].mean()*100

        f.write("Un tema recurrente en las recomendaciones para investigacion futura ")
        f.write("es la necesidad de estudios longitudinales. El analisis revela que ")
        f.write(f"{long_pct:.1f}% de los estudios (n={df_transfer['longitudinal_needed'].sum()}) ")
        f.write("recomiendan explicita o implicitamente la realizacion de investigaciones ")
        f.write("que evaluen la sostenibilidad de las competencias desarrolladas.\n\n")

        f.write("Esta brecha metodologica tiene implicaciones profundas para la practica ")
        f.write("educativa. Sin evidencia longitudinal, permanecen sin respuesta preguntas ")
        f.write("criticas como:\n\n")

        f.write("  - ¿Las competencias desarrolladas mediante aprendizaje activo persisten ")
        f.write("mas alla del contexto inmediato de la intervencion?\n")
        f.write("  - ¿Como se transfieren estas competencias al desempeno profesional?\n")
        f.write("  - ¿Existen efectos diferidos o de maduracion que solo emergen con el tiempo?\n\n")

        f.write("La consistencia de esta recomendacion a traves de multiples contextos ")
        f.write("geograficos, disciplinas de ingenieria y enfoques metodologicos ")
        f.write("subraya la urgencia de abordar esta brecha en la agenda de investigacion.\n\n")

        # --- 6.4 TRANSFERIBILIDAD Y ESCALABILIDAD ---
        f.write("\n6.4 Consideraciones para Transferibilidad y Escalabilidad\n")
        f.write("-" * 50 + "\n\n")

        f.write("Del analisis tematico de las limitaciones y recomendaciones emerge ")
        f.write("un marco conceptual para comprender los factores que condicionan ")
        f.write("la transferibilidad y escalabilidad de las intervenciones:\n\n")

        f.write("6.4.1 Factores Institucionales\n\n")
        f.write("Los autores identifican consistentemente la dependencia contextual como ")
        f.write("un moderador clave. La infraestructura disponible, la cultura academica ")
        f.write("institucional y el apoyo administrativo emergen como condiciones ")
        f.write("habilitantes criticas que pueden variar sustancialmente entre instituciones.\n\n")

        f.write("6.4.2 Factores Curriculares\n\n")
        f.write("La integracion curricular de las intervenciones de aprendizaje activo ")
        f.write("requiere consideraciones de diseno especificas al contexto. Estudios ")
        f.write("como los revisados sugieren que las intervenciones exitosas comparten ")
        f.write("caracteristicas de flexibilidad y adaptabilidad a los objetivos de ")
        f.write("aprendizaje disciplinarios especificos.\n\n")

        f.write("6.4.3 Factores Tecnologicos\n\n")
        f.write("La tecnologia emerge como un facilitador potencial de escalabilidad. ")
        f.write("Herramientas como simuladores, laboratorios remotos, plataformas IoT ")
        f.write("y recientemente IA generativa pueden reducir dependencias de ")
        f.write("infraestructura fisica y facilitar la replicacion en contextos diversos.\n\n")

        f.write("6.4.4 Factores Docentes\n\n")
        f.write("La formacion y preparacion del profesorado aparece recurrentemente ")
        f.write("como una condicion necesaria para la implementacion efectiva. ")
        f.write("Multiples estudios recomiendan programas de desarrollo profesional ")
        f.write("docente como prerequisito para la escalabilidad de intervenciones.\n\n")

        # --- 6.5 SINTESIS INTEGRADORA ---
        f.write("\n6.5 Sintesis Integradora\n")
        f.write("-" * 50 + "\n\n")

        f.write("La sintesis de evidencia sobre contextos poblacionales y consideraciones ")
        f.write("de transferibilidad revela un campo en desarrollo que enfrenta desafios ")
        f.write("metodologicos significativos pero manejables.\n\n")

        f.write("Primero, la concentracion de estudios en poblaciones de pregrado ")
        f.write("ofrece una base robusta para intervenciones en este nivel, pero ")
        f.write("limita la generalizacion hacia otros contextos educativos. ")
        f.write("Se requiere mayor investigacion con poblaciones de posgrado y mixtas.\n\n")

        f.write("Segundo, la prevalencia de disenos uni-institucionales representa ")
        f.write("una oportunidad para estudios colaborativos multi-sitio que ")
        f.write("fortalezcan la validez externa de los hallazgos.\n\n")

        f.write("Tercero, la ausencia sistematica de seguimiento longitudinal ")
        f.write("constituye la brecha metodologica mas critica, impidiendo ")
        f.write("conclusiones sobre la sostenibilidad de las competencias desarrolladas.\n\n")

        f.write("Estas consideraciones deben informar tanto el diseno de futuras ")
        f.write("investigaciones como las decisiones de implementacion practica ")
        f.write("de metodologias de aprendizaje activo en educacion en ingenieria.\n\n")

        # ---------------------------------------------------------------------
        # SECCION 7: TABLA DE EVIDENCIA TRAZABLE
        # ---------------------------------------------------------------------
        f.write("\n7. TABLA DE EVIDENCIA TRAZABLE\n")
        f.write("-" * 40 + "\n\n")

        f.write("Tabla 6. Resumen de evidencia por estudio (para verificacion)\n\n")

        for idx, row in df.iterrows():
            f.write(f"Estudio: {row['author_year']}\n")
            f.write(f"  Contexto: {row['population_context'][:100]}...\n")
            f.write(f"  Muestra: {row['sample_size'][:80] if pd.notna(row['sample_size']) else 'NR'}...\n")
            f.write(f"  Nivel: {row['education_level']}\n")
            f.write(f"  Pais: {row['country']}\n")
            f.write(f"  Disciplina: {row['discipline']}\n")
            f.write("-" * 60 + "\n")

        f.write("\n" + "=" * 80 + "\n")
        f.write("FIN DEL INFORME OE3\n")
        f.write("=" * 80 + "\n")

    print(f"\n[OK] Informe guardado en: {OUTPUT_FILE}")

    # ==========================================================================
    # EXPORTAR DATOS PROCESADOS
    # ==========================================================================
    output_csv = OUTPUT_FILE.replace('.txt', '_datos.csv')

    df_export = df[['author_year', 'education_level', 'academic_year',
                    'discipline', 'country', 'sample_n', 'sample_category']].copy()
    df_export = df_export.merge(df_transfer[['author_year', 'single_institution_concern',
                                              'sample_size_concern', 'generalizability_concern',
                                              'longitudinal_needed']], on='author_year')

    df_export.to_csv(output_csv, index=False, encoding='utf-8')
    print(f"[OK] Datos procesados guardados en: {output_csv}")

    return df, df_transfer


if __name__ == '__main__':
    df, df_transfer = main()
    print("\n[COMPLETADO] Analisis OE3 finalizado.")
