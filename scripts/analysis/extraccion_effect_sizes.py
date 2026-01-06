"""
Extraccion detallada de effect sizes para evaluar meta-analisis
"""
import pandas as pd
import numpy as np
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Leer datos
df = pd.read_csv('extraccionGeneralizable/salida/extraccion_completa.csv')

stat_col = 'gen.detailed_results.statistical_results'
quant_col = 'esp.quantitative_measurements'
modality_col = 'esp.domain_specific_concepts.main_technology_or_intervention'

df[stat_col] = df[stat_col].fillna('').astype(str)
df[quant_col] = df[quant_col].fillna('').astype(str)
df[modality_col] = df[modality_col].fillna('').astype(str)

print('='*80)
print('ESTUDIOS CON EFFECT SIZES REPORTADOS EXPLÍCITAMENTE')
print('='*80)

# Buscar Cohen's d, Hedges' g, r, eta-squared
effect_patterns = [
    (r"cohen['']?s?\s*d\s*[=:]\s*([\d\.]+)", 'Cohen d'),
    (r"hedges['']?\s*g\s*[=:]\s*([\d\.]+)", 'Hedges g'),
    (r"\bd\s*=\s*([\d\.]+)", 'd'),
    (r"\br\s*=\s*([\d\.]+)", 'r'),
    (r"eta.?squared?\s*[=:]\s*([\d\.]+)", 'eta-squared'),
    (r"effect\s*size[:\s]+([\d\.]+)", 'effect size'),
]

effect_size_studies = []

for idx, row in df.iterrows():
    study_name = row['_archivo']
    combined_text = row[stat_col] + ' ' + row[quant_col]

    effects_found = []
    for pattern, effect_type in effect_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        for match in matches:
            try:
                value = float(match)
                if 0 < value < 5:  # Rango razonable para effect sizes
                    effects_found.append({
                        'type': effect_type,
                        'value': value,
                        'study': study_name,
                        'modality': row[modality_col][:80],
                        'stat_text': row[stat_col][:300]
                    })
            except:
                pass

    if effects_found:
        effect_size_studies.extend(effects_found)

# Crear DataFrame
df_effects = pd.DataFrame(effect_size_studies)

if len(df_effects) > 0:
    print(f'\nTotal effect sizes extraídos: {len(df_effects)}')
    print(f'Estudios únicos con effect sizes: {df_effects["study"].nunique()}')

    print('\n' + '-'*80)
    print('DETALLE DE EFFECT SIZES POR ESTUDIO')
    print('-'*80)

    for study in df_effects['study'].unique():
        study_effects = df_effects[df_effects['study'] == study]
        print(f'\n{study}')
        modality = study_effects.iloc[0]['modality']
        print(f'  Modalidad: {modality}')
        for _, effect in study_effects.iterrows():
            print(f'  {effect["type"]}: {effect["value"]:.3f}')
        print(f'  Texto: {study_effects.iloc[0]["stat_text"][:200]}...')

    # Analisis por tipo de effect size
    print('\n' + '='*80)
    print('RESUMEN DE EFFECT SIZES POR TIPO')
    print('='*80)

    type_summary = df_effects.groupby('type').agg({
        'value': ['count', 'mean', 'std', 'min', 'max'],
        'study': 'nunique'
    }).round(3)
    type_summary.columns = ['n_effects', 'mean', 'std', 'min', 'max', 'n_studies']
    print(type_summary)

    # Cohen's d especificamente
    cohend = df_effects[df_effects['type'].isin(['Cohen d', 'd'])]
    if len(cohend) > 0:
        print('\n' + '='*80)
        print("EFFECT SIZES TIPO COHEN'S d")
        print('='*80)
        print(f'Total: {len(cohend)} effect sizes de {cohend["study"].nunique()} estudios')
        print(f'Rango: {cohend["value"].min():.3f} - {cohend["value"].max():.3f}')
        print(f'Media: {cohend["value"].mean():.3f} (SD={cohend["value"].std():.3f})')
        print(f'Mediana: {cohend["value"].median():.3f}')

        # Interpretación según Cohen
        small = (cohend['value'] >= 0.2) & (cohend['value'] < 0.5)
        medium = (cohend['value'] >= 0.5) & (cohend['value'] < 0.8)
        large = cohend['value'] >= 0.8
        print(f'\nDistribución por magnitud (Cohen, 1988):')
        print(f'  Pequeño (0.2-0.5): {small.sum()} ({small.sum()/len(cohend)*100:.1f}%)')
        print(f'  Mediano (0.5-0.8): {medium.sum()} ({medium.sum()/len(cohend)*100:.1f}%)')
        print(f'  Grande (>=0.8): {large.sum()} ({large.sum()/len(cohend)*100:.1f}%)')

else:
    print('No se encontraron effect sizes explícitos')

# Buscar estudios con datos para calcular effect size (M, SD, n por grupo)
print('\n' + '='*80)
print('ESTUDIOS CON DATOS PARA CALCULAR EFFECT SIZE (M, SD, n)')
print('='*80)

calc_pattern = r'(mean|M)\s*[=:]\s*([\d\.]+).*(SD|standard deviation)\s*[=:]\s*([\d\.]+)'
studies_with_calc_data = []

for idx, row in df.iterrows():
    combined = row[stat_col] + ' ' + row[quant_col]
    if re.search(calc_pattern, combined, re.IGNORECASE):
        studies_with_calc_data.append({
            'study': row['_archivo'],
            'modality': row[modality_col][:80],
            'data': combined[:300]
        })

print(f'\nEstudios con M y SD reportados: {len(studies_with_calc_data)}')

# Analisis por modalidad
print('\n' + '='*80)
print('DISTRIBUCIÓN POR MODALIDAD DE APRENDIZAJE')
print('='*80)

# Categorizar modalidades
def categorize_modality(text):
    text = str(text).lower()
    if 'project' in text or 'pjbl' in text:
        return 'Project-Based Learning (PjBL)'
    elif 'challenge' in text or 'cbl' in text:
        return 'Challenge-Based Learning (CBL)'
    elif 'problem' in text or 'pbl' in text:
        return 'Problem-Based Learning (PBL)'
    elif 'design thinking' in text:
        return 'Design Thinking'
    elif 'flipped' in text:
        return 'Flipped Classroom'
    else:
        return 'Other/Mixed'

if len(df_effects) > 0:
    df_effects['modality_cat'] = df_effects['modality'].apply(categorize_modality)

    mod_summary = df_effects.groupby('modality_cat').agg({
        'value': ['count', 'mean', 'std'],
        'study': 'nunique'
    }).round(3)
    mod_summary.columns = ['n_effects', 'mean_d', 'sd_d', 'n_studies']
    print('\nEffect sizes por modalidad:')
    print(mod_summary)

# Conclusión final
print('\n' + '='*80)
print('CONCLUSIÓN PARA LA SECCIÓN 3.5 DEL ARTÍCULO')
print('='*80)

n_explicit = df_effects['study'].nunique() if len(df_effects) > 0 else 0
n_calculable = len(studies_with_calc_data)

print(f'''
DATOS DISPONIBLES PARA SÍNTESIS CUANTITATIVA:
- Estudios con effect size reportado: {n_explicit}
- Estudios con datos calculables (M, SD): {n_calculable}
- Total con grupo control: 81 estudios (42.0%)

VIABILIDAD DE META-ANÁLISIS:
''')

if n_explicit >= 10:
    print('''
OPCIÓN A PARCIALMENTE VIABLE:
- {n_explicit} estudios reportan effect sizes explícitos
- Se puede realizar un análisis descriptivo de tamaños del efecto
- Meta-análisis formal limitado por:
  * Heterogeneidad de outcomes (múltiples competencias medidas)
  * Diversidad de instrumentos (5.9 instrumentos/estudio promedio)
  * Variación en diseños (pre-post vs grupos paralelos)

RECOMENDACIÓN:
1. Crear Tabla de Effect Sizes Descriptivos (no forest plot formal)
2. Reportar rangos por modalidad (PjBL, CBL, PBL)
3. Comparar con benchmark de Hidayat et al. (2024): r=0.315
4. Justificar heterogeneidad metodológica como barrera a síntesis formal
''')
else:
    print('''
OPCIÓN B RECOMENDADA:
- Insuficientes effect sizes estandarizados para meta-análisis
- Alta heterogeneidad metodológica (ver artículo original)
- Crear tabla descriptiva de efectos para estudios con grupo control
- Usar benchmark de Hidayat et al. (2024) como referencia cuantitativa
''')

# Guardar datos para la tabla
if len(df_effects) > 0:
    df_effects.to_csv('effect_sizes_extraidos.csv', index=False, encoding='utf-8')
    print(f'\nDatos exportados a: effect_sizes_extraidos.csv')
