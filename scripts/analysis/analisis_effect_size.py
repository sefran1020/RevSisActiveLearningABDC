"""
Analisis de datos cuantitativos para determinar viabilidad de meta-analisis
"""
import pandas as pd
import numpy as np
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Leer datos
df = pd.read_csv('extraccionGeneralizable/salida/extraccion_completa.csv')

print('='*70)
print('ANÁLISIS DE DATOS CUANTITATIVOS DISPONIBLES PARA SÍNTESIS')
print('='*70)
print(f'\nTotal estudios en la revisión: {len(df)}')

# Columnas relevantes
stat_col = 'gen.detailed_results.statistical_results'
quant_col = 'esp.quantitative_measurements'
study_type_col = 'gen.detailed_methodology.study_type'
approach_col = 'gen.detailed_methodology.research_approach'

# Asegurar que las columnas son strings
df[stat_col] = df[stat_col].fillna('').astype(str)
df[quant_col] = df[quant_col].fillna('').astype(str)

# 1. Estudios cuantitativos
quant_approach = df[approach_col].str.contains('quantitative|experimental|quasi-experimental', case=False, na=False)
print(f'\n--- DISEÑOS DE INVESTIGACIÓN ---')
print(f'Estudios con enfoque cuantitativo: {quant_approach.sum()} ({quant_approach.sum()/len(df)*100:.1f}%)')

# 2. Estudios con resultados estadísticos reportados
has_stats = (df[stat_col] != '') & (df[stat_col] != 'Not mentioned') & (df[stat_col].str.len() > 10)
print(f'Estudios con resultados estadísticos: {has_stats.sum()} ({has_stats.sum()/len(df)*100:.1f}%)')

# 3. Estudios con grupo control
control_pattern = r'control|comparison group|experimental group|treatment group|intervention group'
has_control = df[stat_col].str.contains(control_pattern, case=False, na=False) | \
              df[quant_col].str.contains(control_pattern, case=False, na=False) | \
              df[study_type_col].fillna('').str.contains('experimental|quasi-experimental', case=False, na=False)
print(f'Estudios con grupo control/comparación: {has_control.sum()} ({has_control.sum()/len(df)*100:.1f}%)')

# 4. Estudios con diseño pre-test/post-test
prepost_pattern = r'pre.?test|post.?test|pretest|posttest|before.*after|pre-intervention|post-intervention'
has_prepost = df[stat_col].str.contains(prepost_pattern, case=False, na=False) | \
              df[quant_col].str.contains(prepost_pattern, case=False, na=False)
print(f'Estudios con diseño pre-post: {has_prepost.sum()} ({has_prepost.sum()/len(df)*100:.1f}%)')

# 5. Buscar effect sizes reportados directamente
effect_pattern = r'effect\s*size|cohen|hedges|glass delta|eta.?squared|omega.?squared|\bd\s*=\s*[\d\.]|\br\s*=\s*[\d\.]'
has_effect = df[stat_col].str.contains(effect_pattern, case=False, na=False) | \
             df[quant_col].str.contains(effect_pattern, case=False, na=False)
print(f'Estudios con effect size reportado explícitamente: {has_effect.sum()} ({has_effect.sum()/len(df)*100:.1f}%)')

# 6. Estudios con métricas que permiten calcular effect size (M, SD, n)
metrics_pattern = r'mean\s*=|M\s*=|average\s*=|SD\s*=|standard deviation|std\.?\s*dev'
has_metrics = df[stat_col].str.contains(metrics_pattern, case=False, na=False) | \
              df[quant_col].str.contains(metrics_pattern, case=False, na=False)
print(f'Estudios con métricas calculables (M, SD): {has_metrics.sum()} ({has_metrics.sum()/len(df)*100:.1f}%)')

# 7. Estudios con test estadísticos
stat_test_pattern = r't-test|t\s*=|anova|f\s*=|chi.?square|χ²|wilcoxon|mann.?whitney|p\s*[<>=]\s*[\d\.]'
has_stat_test = df[stat_col].str.contains(stat_test_pattern, case=False, na=False)
print(f'Estudios con test estadísticos (t, F, χ²): {has_stat_test.sum()} ({has_stat_test.sum()/len(df)*100:.1f}%)')

print('\n' + '='*70)
print('EVALUACIÓN DE ELEGIBILIDAD PARA META-ANÁLISIS')
print('='*70)

# Criterio estricto: grupo control + effect size o métricas calculables
meta_strict = has_control & (has_effect | has_metrics)
print(f'\nEstudios con grupo control + métricas calculables: {meta_strict.sum()} ({meta_strict.sum()/len(df)*100:.1f}%)')

# Criterio moderado: pre-post + métricas o effect size
meta_moderate = has_prepost & (has_effect | has_metrics | has_stat_test)
print(f'Estudios con diseño pre-post + resultados estadísticos: {meta_moderate.sum()} ({meta_moderate.sum()/len(df)*100:.1f}%)')

# Unión de ambos criterios
meta_eligible = meta_strict | meta_moderate
print(f'Total estudios potencialmente elegibles: {meta_eligible.sum()} ({meta_eligible.sum()/len(df)*100:.1f}%)')

# Identificar los estudios elegibles
if meta_eligible.sum() > 0:
    print('\n--- ESTUDIOS POTENCIALMENTE ELEGIBLES PARA META-ANÁLISIS ---')
    eligible_studies = df[meta_eligible]['_archivo'].tolist()
    for i, study in enumerate(eligible_studies[:30], 1):
        print(f'{i}. {study}')
    if len(eligible_studies) > 30:
        print(f'... y {len(eligible_studies) - 30} estudios más')

# Analizar por modalidad
print('\n' + '='*70)
print('DISTRIBUCIÓN POR MODALIDAD DE APRENDIZAJE ACTIVO')
print('='*70)

# Leer datos OE1 para modalidades
try:
    df_oe1 = pd.read_csv('datosOE1.csv', sep=';', encoding='utf-8')
    # Verificar estructura
    print(f'\nColumnas en OE1: {df_oe1.columns.tolist()[:5]}...')
except Exception as e:
    print(f'Error leyendo OE1: {e}')

# Mostrar muestra de resultados estadísticos disponibles
print('\n' + '='*70)
print('MUESTRA DE RESULTADOS ESTADÍSTICOS REPORTADOS')
print('='*70)

stats_available = df[has_stats][[stat_col, '_archivo']].head(15)
for idx, row in stats_available.iterrows():
    study = row['_archivo'][:50] if len(row['_archivo']) > 50 else row['_archivo']
    result = row[stat_col][:200] if len(row[stat_col]) > 200 else row[stat_col]
    print(f'\n{study}:')
    print(f'  {result}')

# Resumen final
print('\n' + '='*70)
print('CONCLUSIÓN SOBRE VIABILIDAD DE META-ANÁLISIS')
print('='*70)

if meta_eligible.sum() < 10:
    print(f'''
RESULTADO: OPCIÓN B RECOMENDADA (Análisis Descriptivo)

Justificación:
- Solo {meta_eligible.sum()} estudios ({meta_eligible.sum()/len(df)*100:.1f}%) cumplen criterios mínimos para meta-análisis
- {has_effect.sum()} estudios reportan effect sizes explícitamente
- {has_control.sum()} estudios tienen grupo control ({has_control.sum()/len(df)*100:.1f}%)
- Alta heterogeneidad metodológica impide síntesis cuantitativa formal

Se recomienda:
1. Crear tabla descriptiva de efectos para los {has_control.sum()} estudios con grupo control
2. Reportar rangos de efectos por modalidad (PjBL, CBL, PBL)
3. Justificar explícitamente la imposibilidad de meta-análisis propio
4. Referirse al meta-análisis de Hidayat et al. (2024) como benchmark cuantitativo
''')
else:
    print(f'''
RESULTADO: EVALUAR OPCIÓN A (Meta-análisis de subgrupos)

{meta_eligible.sum()} estudios potencialmente elegibles permiten considerar meta-análisis.
Sin embargo, verificar:
- Homogeneidad de outcomes
- Comparabilidad de métricas
- Calidad metodológica
''')
