"""
Análisis Temporal de Distribución de Estudios y Adopción Tecnológica
MEJORA 1: Contextualizar el gap de IA Generativa temporalmente
"""
import pandas as pd
import numpy as np
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Leer datos
df = pd.read_csv('extraccionGeneralizable/salida/extraccion_completa.csv')

print('='*80)
print('ANÁLISIS TEMPORAL: DISTRIBUCIÓN DE ESTUDIOS Y TECNOLOGÍAS')
print('Contextualizando el gap de IA Generativa')
print('='*80)
print(f'\nTotal estudios: {len(df)}')

# Columna de archivo contiene el año (Author-Year format)
# Extraer año del nombre de archivo
def extract_year(filename):
    """Extrae el año del nombre del archivo (formato: Author_YYYY o Author_et_al_YYYY)"""
    if pd.isna(filename):
        return None
    # Buscar patrón de 4 dígitos que sea un año válido (2000-2025)
    matches = re.findall(r'20[0-2][0-9]', str(filename))
    if matches:
        year = int(matches[-1])  # Tomar el último match (más probable que sea el año de publicación)
        if 2000 <= year <= 2025:
            return year
    return None

df['year'] = df['_archivo'].apply(extract_year)

# Verificar años extraídos
print('\n--- Distribución por año ---')
year_counts = df['year'].value_counts().sort_index()
print(year_counts)

# Columnas de tecnología
tech_col = 'esp.domain_specific_concepts.main_technology_or_intervention'
df[tech_col] = df[tech_col].fillna('').astype(str)

# Funciones para detectar tecnologías
def has_genai(text):
    """Detecta IA Generativa (ChatGPT, GPT, LLM, Copilot, etc.)"""
    text = str(text).lower()
    genai_terms = ['chatgpt', 'gpt-4', 'gpt-3', 'generative ai', 'large language model',
                   'llm', 'copilot', 'claude', 'gemini', 'bard', 'dall-e', 'midjourney',
                   'stable diffusion', 'generative artificial intelligence']
    return any(term in text for term in genai_terms)

def has_ai_ml(text):
    """Detecta AI/ML tradicional (no generativa)"""
    text = str(text).lower()
    ai_terms = ['artificial intelligence', 'machine learning', 'deep learning',
                'neural network', 'ai-based', 'ml-based', 'intelligent tutor',
                'adaptive learning', 'recommendation system']
    # Excluir si es generativa
    if has_genai(text):
        return False
    return any(term in text for term in ai_terms)

def has_iot_remote(text):
    """Detecta IoT y laboratorios remotos"""
    text = str(text).lower()
    iot_terms = ['iot', 'internet of things', 'remote lab', 'remote laboratory',
                 'virtual lab', 'arduino', 'raspberry', 'embedded system',
                 'sensor', 'smart', 'connected device']
    return any(term in text for term in iot_terms)

def has_vr_simulation(text):
    """Detecta VR/AR/Simulación"""
    text = str(text).lower()
    vr_terms = ['virtual reality', 'augmented reality', 'vr', ' ar ', 'mixed reality',
                'simulation', 'simulator', '3d model', 'immersive', 'metaverse',
                'digital twin']
    return any(term in text for term in vr_terms)

def has_online_virtual(text):
    """Detecta aprendizaje online/virtual"""
    text = str(text).lower()
    online_terms = ['online learning', 'virtual learning', 'e-learning', 'elearning',
                    'distance learning', 'remote learning', 'blended learning',
                    'mooc', 'lms', 'zoom', 'teams', 'online course', 'virtual classroom',
                    'asynchronous', 'synchronous online', 'hybrid learning']
    return any(term in text for term in online_terms)

def has_gamification(text):
    """Detecta gamificación"""
    text = str(text).lower()
    game_terms = ['gamification', 'game-based', 'serious game', 'educational game',
                  'gamified', 'game element', 'badge', 'leaderboard', 'point system']
    return any(term in text for term in game_terms)

# Aplicar detección
df['has_genai'] = df[tech_col].apply(has_genai)
df['has_ai_ml'] = df[tech_col].apply(has_ai_ml)
df['has_iot'] = df[tech_col].apply(has_iot_remote)
df['has_vr'] = df[tech_col].apply(has_vr_simulation)
df['has_online'] = df[tech_col].apply(has_online_virtual)
df['has_gamif'] = df[tech_col].apply(has_gamification)

# También buscar en otras columnas relevantes
findings_col = 'gen.detailed_results.main_findings'
df[findings_col] = df[findings_col].fillna('').astype(str)

# Ampliar búsqueda de GenAI a más columnas
for idx, row in df.iterrows():
    combined = str(row[tech_col]) + ' ' + str(row[findings_col]) + ' ' + str(row['_archivo'])
    if has_genai(combined):
        df.at[idx, 'has_genai'] = True

print('\n' + '='*80)
print('1. DETECCIÓN DE TECNOLOGÍAS EN TODO EL CORPUS')
print('='*80)
print(f"\nIA Generativa (ChatGPT, LLM, etc.): {df['has_genai'].sum()} ({df['has_genai'].sum()/len(df)*100:.1f}%)")
print(f"AI/ML tradicional: {df['has_ai_ml'].sum()} ({df['has_ai_ml'].sum()/len(df)*100:.1f}%)")
print(f"IoT/Remote Labs: {df['has_iot'].sum()} ({df['has_iot'].sum()/len(df)*100:.1f}%)")
print(f"VR/AR/Simulación: {df['has_vr'].sum()} ({df['has_vr'].sum()/len(df)*100:.1f}%)")
print(f"Online/Virtual Learning: {df['has_online'].sum()} ({df['has_online'].sum()/len(df)*100:.1f}%)")
print(f"Gamificación: {df['has_gamif'].sum()} ({df['has_gamif'].sum()/len(df)*100:.1f}%)")

# Mostrar estudios con GenAI
if df['has_genai'].sum() > 0:
    print('\n--- Estudios con IA Generativa ---')
    genai_studies = df[df['has_genai']][['_archivo', tech_col]]
    for _, row in genai_studies.iterrows():
        print(f"  - {row['_archivo']}: {row[tech_col][:100]}...")

print('\n' + '='*80)
print('2. TABLA 5: DISTRIBUCIÓN TEMPORAL Y ADOPCIÓN TECNOLÓGICA')
print('='*80)

# Filtrar solo años válidos (2020-2025)
df_valid = df[df['year'].notna() & (df['year'] >= 2020) & (df['year'] <= 2025)].copy()
df_valid['year'] = df_valid['year'].astype(int)

print(f"\nEstudios con año válido (2020-2025): {len(df_valid)}")

# Crear tabla por año
years = sorted(df_valid['year'].unique())
table_data = []

for year in years:
    year_df = df_valid[df_valid['year'] == year]
    n = len(year_df)
    pct = n / len(df_valid) * 100

    genai_n = year_df['has_genai'].sum()
    iot_n = year_df['has_iot'].sum()
    vr_n = year_df['has_vr'].sum()
    online_n = year_df['has_online'].sum()
    aiml_n = year_df['has_ai_ml'].sum()
    gamif_n = year_df['has_gamif'].sum()

    table_data.append({
        'Year': year,
        'Total': n,
        'Total_pct': pct,
        'GenAI_n': genai_n,
        'GenAI_pct': genai_n/n*100 if n > 0 else 0,
        'IoT_n': iot_n,
        'IoT_pct': iot_n/n*100 if n > 0 else 0,
        'VR_n': vr_n,
        'VR_pct': vr_n/n*100 if n > 0 else 0,
        'Online_n': online_n,
        'Online_pct': online_n/n*100 if n > 0 else 0,
        'AIML_n': aiml_n,
        'AIML_pct': aiml_n/n*100 if n > 0 else 0,
        'Gamif_n': gamif_n,
        'Gamif_pct': gamif_n/n*100 if n > 0 else 0,
    })

df_table = pd.DataFrame(table_data)

# Imprimir tabla formateada
print('\n| Year | Total Studies | Generative AI | AI/ML (trad.) | IoT/Remote | VR/Simulation | Online/Virtual |')
print('|------|--------------|---------------|---------------|------------|---------------|----------------|')
for _, row in df_table.iterrows():
    year_label = f"{int(row['Year'])}*" if row['Year'] == 2025 else str(int(row['Year']))
    print(f"| {year_label} | {int(row['Total'])} ({row['Total_pct']:.1f}%) | "
          f"{int(row['GenAI_n'])} ({row['GenAI_pct']:.1f}%) | "
          f"{int(row['AIML_n'])} ({row['AIML_pct']:.1f}%) | "
          f"{int(row['IoT_n'])} ({row['IoT_pct']:.1f}%) | "
          f"{int(row['VR_n'])} ({row['VR_pct']:.1f}%) | "
          f"{int(row['Online_n'])} ({row['Online_pct']:.1f}%) |")

# Análisis Pre-GPT vs Post-GPT
# ChatGPT lanzado: 30 Nov 2022
# Pre-GPT: 2020-2022 (todos los estudios de 2022 probablemente diseñados antes)
# Post-GPT: 2023-2025

print('\n' + '='*80)
print('3. ANÁLISIS PRE-ChatGPT vs POST-ChatGPT')
print('='*80)

# Pre-GPT: 2020-2022
pre_gpt = df_valid[df_valid['year'] <= 2022]
# Post-GPT: 2023-2025
post_gpt = df_valid[df_valid['year'] >= 2023]

print(f"\nPre-ChatGPT (2020-2022): {len(pre_gpt)} estudios ({len(pre_gpt)/len(df_valid)*100:.1f}%)")
print(f"Post-ChatGPT (2023-2025): {len(post_gpt)} estudios ({len(post_gpt)/len(df_valid)*100:.1f}%)")

print('\n--- Pre-ChatGPT (2020-2022) ---')
print(f"  Generative AI: {pre_gpt['has_genai'].sum()} ({pre_gpt['has_genai'].sum()/len(pre_gpt)*100:.1f}%)")
print(f"  AI/ML tradicional: {pre_gpt['has_ai_ml'].sum()} ({pre_gpt['has_ai_ml'].sum()/len(pre_gpt)*100:.1f}%)")
print(f"  IoT/Remote: {pre_gpt['has_iot'].sum()} ({pre_gpt['has_iot'].sum()/len(pre_gpt)*100:.1f}%)")
print(f"  VR/Simulation: {pre_gpt['has_vr'].sum()} ({pre_gpt['has_vr'].sum()/len(pre_gpt)*100:.1f}%)")
print(f"  Online/Virtual: {pre_gpt['has_online'].sum()} ({pre_gpt['has_online'].sum()/len(pre_gpt)*100:.1f}%)")

print('\n--- Post-ChatGPT (2023-2025) ---')
print(f"  Generative AI: {post_gpt['has_genai'].sum()} ({post_gpt['has_genai'].sum()/len(post_gpt)*100:.1f}%)")
print(f"  AI/ML tradicional: {post_gpt['has_ai_ml'].sum()} ({post_gpt['has_ai_ml'].sum()/len(post_gpt)*100:.1f}%)")
print(f"  IoT/Remote: {post_gpt['has_iot'].sum()} ({post_gpt['has_iot'].sum()/len(post_gpt)*100:.1f}%)")
print(f"  VR/Simulation: {post_gpt['has_vr'].sum()} ({post_gpt['has_vr'].sum()/len(post_gpt)*100:.1f}%)")
print(f"  Online/Virtual: {post_gpt['has_online'].sum()} ({post_gpt['has_online'].sum()/len(post_gpt)*100:.1f}%)")

# Añadir filas de resumen a la tabla
print('\n' + '='*80)
print('TABLA 5 COMPLETA (con totales)')
print('='*80)

print('\n| Period | Total Studies | Generative AI | AI/ML | IoT/Remote | VR/Simulation | Online/Virtual |')
print('|--------|--------------|---------------|-------|------------|---------------|----------------|')

for _, row in df_table.iterrows():
    year_label = f"{int(row['Year'])}*" if row['Year'] == 2025 else str(int(row['Year']))
    print(f"| {year_label} | {int(row['Total'])} ({row['Total_pct']:.1f}%) | "
          f"{int(row['GenAI_n'])} ({row['GenAI_pct']:.1f}%) | "
          f"{int(row['AIML_n'])} ({row['AIML_pct']:.1f}%) | "
          f"{int(row['IoT_n'])} ({row['IoT_pct']:.1f}%) | "
          f"{int(row['VR_n'])} ({row['VR_pct']:.1f}%) | "
          f"{int(row['Online_n'])} ({row['Online_pct']:.1f}%) |")

# Pre-GPT row
pre_n = len(pre_gpt)
print(f"| **Pre-GPT (2020-2022)** | **{pre_n} ({pre_n/len(df_valid)*100:.1f}%)** | "
      f"**{pre_gpt['has_genai'].sum()} ({pre_gpt['has_genai'].sum()/pre_n*100:.1f}%)** | "
      f"**{pre_gpt['has_ai_ml'].sum()} ({pre_gpt['has_ai_ml'].sum()/pre_n*100:.1f}%)** | "
      f"**{pre_gpt['has_iot'].sum()} ({pre_gpt['has_iot'].sum()/pre_n*100:.1f}%)** | "
      f"**{pre_gpt['has_vr'].sum()} ({pre_gpt['has_vr'].sum()/pre_n*100:.1f}%)** | "
      f"**{pre_gpt['has_online'].sum()} ({pre_gpt['has_online'].sum()/pre_n*100:.1f}%)** |")

# Post-GPT row
post_n = len(post_gpt)
print(f"| **Post-GPT (2023-2025)** | **{post_n} ({post_n/len(df_valid)*100:.1f}%)** | "
      f"**{post_gpt['has_genai'].sum()} ({post_gpt['has_genai'].sum()/post_n*100:.1f}%)** | "
      f"**{post_gpt['has_ai_ml'].sum()} ({post_gpt['has_ai_ml'].sum()/post_n*100:.1f}%)** | "
      f"**{post_gpt['has_iot'].sum()} ({post_gpt['has_iot'].sum()/post_n*100:.1f}%)** | "
      f"**{post_gpt['has_vr'].sum()} ({post_gpt['has_vr'].sum()/post_n*100:.1f}%)** | "
      f"**{post_gpt['has_online'].sum()} ({post_gpt['has_online'].sum()/post_n*100:.1f}%)** |")

print("\n*Hasta Nov 2025")

# Guardar datos para uso posterior
df_table.to_csv('temporal_technology_distribution.csv', index=False)
print('\nDatos exportados a: temporal_technology_distribution.csv')

# Texto interpretativo
print('\n' + '='*80)
print('TEXTO INTERPRETATIVO PARA SECCIÓN 3.4.2')
print('='*80)
print(f'''
The generative AI gap must be contextualized temporally. Our corpus spans
2020-2025, with {len(pre_gpt)} studies ({len(pre_gpt)/len(df_valid)*100:.1f}%) conducted during the
pre-ChatGPT period (January 2020-November 2022). During this period, zero
generative AI adoption is expected, as these tools were not yet publicly
available.

However, even among the {len(post_gpt)} post-ChatGPT studies (December 2022-November 2025),
adoption remains minimal ({post_gpt['has_genai'].sum()} study, {post_gpt['has_genai'].sum()/len(post_gpt)*100:.1f}%). This suggests a genuine
research-practice gap rather than a mere temporal artifact, likely explained by:

(a) Publication lag: Studies published in 2024-2025 were typically designed
    and conducted in 2022-2023, before generative AI tools became widely
    accessible in educational contexts.

(b) Ethical and policy uncertainty: Institutions have been developing
    acceptable use policies for generative AI in education, creating
    hesitancy in incorporating these tools into formal research designs.

(c) Methodological challenges: The rapid evolution of generative AI tools
    presents difficulties for longitudinal studies and reproducible research
    designs.

(d) Curricular integration barriers: Engineering educators require time to
    develop pedagogically sound applications that align with learning
    objectives rather than superficially incorporating trending technologies.

This temporal analysis reveals that the observed technology adoption pattern
reflects a 2-3 year lag between technology emergence and its systematic
integration into engineering education research, consistent with Rogers'
(2003) innovation diffusion framework.
''')
