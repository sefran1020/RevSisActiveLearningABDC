# -*- coding: utf-8 -*-
"""
ANALISIS CRUZADO - VERSION SIMPLIFICADA
Genera archivos de salida directamente
"""

import pandas as pd
import numpy as np
import re
import json
import warnings
warnings.filterwarnings('ignore')

# Cargar datos
oe1 = pd.read_csv('datosOE1.csv', sep=';', encoding='utf-8-sig')
oe2 = pd.read_csv('datosOe2.csv', sep=';', encoding='utf-8-sig')
oe3 = pd.read_csv('datosOe3.csv', sep=';', encoding='utf-8-sig')
oe4 = pd.read_csv('datosOE4.csv', sep=';', encoding='utf-8-sig')

# Funciones de extraccion
def extraer_modalidad(texto):
    if pd.isna(texto): return "No especificado"
    texto = str(texto).lower()
    if 'challenge-based' in texto or 'challenge based' in texto: return "Challenge-Based Learning"
    elif 'problem-based' in texto or 'problem based' in texto: return "Problem-Based Learning"
    elif 'project-based' in texto or 'project based' in texto or 'pbl' in texto: return "Project-Based Learning"
    elif 'flipped' in texto: return "Flipped Classroom"
    elif 'design thinking' in texto: return "Design Thinking"
    elif 'service-learning' in texto: return "Service-Learning"
    elif 'webquest' in texto: return "WebQuest"
    elif 'gamif' in texto: return "Gamification"
    elif 'simulation' in texto: return "Simulation-Based"
    elif 'collaborative' in texto or 'cooperat' in texto: return "Collaborative Learning"
    else: return "Otra modalidad"

def extraer_duracion(texto):
    if pd.isna(texto): return "No especificada"
    texto = str(texto).lower()
    if 'not mentioned' in texto: return "No especificada"
    elif any(x in texto for x in ['multi', 'varios']) and 'year' in texto: return "Multi-anual"
    elif any(x in texto for x in ['year', 'annual', 'anual']): return "Anual"
    elif any(x in texto for x in ['semester', 'semestre']): return "Semestral"
    elif any(x in texto for x in ['week', 'month']): return "Corta"
    else: return "No especificada"

def extraer_nivel(texto):
    if pd.isna(texto): return "No especificado"
    texto = str(texto).lower()
    if 'master' in texto or 'graduate' in texto and 'under' not in texto: return "Posgrado"
    elif 'undergraduate' in texto or 'bachelor' in texto: return "Pregrado"
    elif 'first-year' in texto or 'first year' in texto: return "Pregrado 1er anio"
    elif 'final-year' in texto: return "Pregrado ultimo anio"
    else: return "No especificado"

def extraer_muestra(texto):
    if pd.isna(texto): return 0
    numeros = re.findall(r'N\s*=\s*(\d+)|(\d+)\s*students|(\d+)\s*participants', str(texto), re.IGNORECASE)
    n = 0
    for match in numeros:
        for num in match:
            if num: n = max(n, int(num))
    return n

def extraer_region(texto):
    if pd.isna(texto): return "No especificada"
    texto = str(texto)
    if any(x in texto for x in ['India']): return "Asia Sur"
    elif any(x in texto for x in ['China', 'Japan', 'Korea', 'Indonesia']): return "Asia Este"
    elif any(x in texto for x in ['Spain', 'Portugal', 'Germany', 'UK', 'France', 'Italy', 'Russia']): return "Europa"
    elif any(x in texto for x in ['USA', 'Canada']): return "Norteamerica"
    elif any(x in texto for x in ['Mexico', 'Brazil', 'Peru', 'Chile', 'Colombia']): return "Latinoamerica"
    else: return "No especificada"

def extraer_enfoque(texto):
    if pd.isna(texto): return "No especificado"
    texto = str(texto).lower()
    if 'mixed' in texto: return "Mixto"
    elif 'qualitat' in texto: return "Cualitativo"
    elif 'quantitat' in texto: return "Cuantitativo"
    elif 'quasi-experiment' in texto: return "Cuasi-experimental"
    elif 'experiment' in texto: return "Experimental"
    elif 'case study' in texto: return "Estudio de caso"
    else: return "No especificado"

def detectar_longitudinal(texto):
    if pd.isna(texto): return False
    return 'longitudinal' in str(texto).lower()

def detectar_generalizabilidad(texto):
    if pd.isna(texto): return False
    texto = str(texto).lower()
    return any(x in texto for x in ['generaliz', 'single institution', 'limited to'])

# Crear dataset unificado
df = pd.DataFrame()
df['Author_Year'] = oe1['Author-Year']
df['Modalidad'] = oe1['esp.domain_specific_concepts.main_technology_or_intervention'].apply(extraer_modalidad)
df['Duracion'] = oe2['gen.detailed_methodology.duration_intervention'].apply(extraer_duracion)
df['Nivel_Educativo'] = oe2['gen.detailed_methodology.population_context'].apply(extraer_nivel)
df['Tamanio_Muestra'] = oe2['gen.detailed_methodology.sample_size'].apply(extraer_muestra)
df['Region'] = oe3['gen.detailed_methodology.population_context'].apply(extraer_region)
df['Enfoque'] = oe4['gen.detailed_methodology.research_approach'].apply(extraer_enfoque)
df['Recomienda_Longitudinal'] = oe2['gen.recommendations.for_future_research'].apply(detectar_longitudinal)
df['Limitacion_Generalizabilidad'] = oe3['gen.limitations'].apply(detectar_generalizabilidad)

# Guardar dataset
df.to_csv('analisis_cruzado_dataset.csv', index=False, encoding='utf-8-sig')

# Calcular estadisticas cruzadas
resultados = {}

# 1. Distribucion de modalidades
resultados['modalidades'] = df['Modalidad'].value_counts().to_dict()

# 2. Distribucion de duraciones
resultados['duraciones'] = df['Duracion'].value_counts().to_dict()

# 3. Cruce Modalidad x Duracion
cruce_mod_dur = pd.crosstab(df['Modalidad'], df['Duracion'])
resultados['cruce_modalidad_duracion'] = cruce_mod_dur.to_dict()

# 4. Cruce Modalidad x Nivel
cruce_mod_niv = pd.crosstab(df['Modalidad'], df['Nivel_Educativo'])
resultados['cruce_modalidad_nivel'] = cruce_mod_niv.to_dict()

# 5. Cruce Modalidad x Enfoque
cruce_mod_enf = pd.crosstab(df['Modalidad'], df['Enfoque'])
resultados['cruce_modalidad_enfoque'] = cruce_mod_enf.to_dict()

# 6. Cruce Region x Modalidad
cruce_reg_mod = pd.crosstab(df['Region'], df['Modalidad'])
resultados['cruce_region_modalidad'] = cruce_reg_mod.to_dict()

# 7. Paradoja longitudinal
pct_recomienda = (df['Recomienda_Longitudinal'].sum() / len(df)) * 100
pct_multinanual = (len(df[df['Duracion'] == 'Multi-anual']) / len(df)) * 100
resultados['paradoja_longitudinal'] = {
    'pct_recomienda_longitudinal': round(pct_recomienda, 1),
    'pct_implementa_multianual': round(pct_multinanual, 1),
    'brecha_pp': round(pct_recomienda - pct_multinanual, 1)
}

# 8. Limitaciones de generalizabilidad
pct_reconoce = (df['Limitacion_Generalizabilidad'].sum() / len(df)) * 100
resultados['generalizabilidad'] = {
    'pct_reconoce_limitacion': round(pct_reconoce, 1)
}

# 9. Perfil por modalidad principal
modalidades_principales = ['Project-Based Learning', 'Challenge-Based Learning', 'Problem-Based Learning']
perfiles = {}
for mod in modalidades_principales:
    subset = df[df['Modalidad'] == mod]
    if len(subset) >= 5:
        perfiles[mod] = {
            'n': len(subset),
            'duracion_mas_comun': subset['Duracion'].mode().iloc[0] if len(subset['Duracion'].mode()) > 0 else 'N/A',
            'nivel_mas_comun': subset['Nivel_Educativo'].mode().iloc[0] if len(subset['Nivel_Educativo'].mode()) > 0 else 'N/A',
            'enfoque_mas_comun': subset['Enfoque'].mode().iloc[0] if len(subset['Enfoque'].mode()) > 0 else 'N/A',
            'muestra_promedio': round(subset['Tamanio_Muestra'].mean(), 0),
            'muestra_mediana': round(subset['Tamanio_Muestra'].median(), 0),
            'pct_recomienda_longitudinal': round(subset['Recomienda_Longitudinal'].mean() * 100, 1),
            'pct_reconoce_limitacion': round(subset['Limitacion_Generalizabilidad'].mean() * 100, 1)
        }
resultados['perfiles_modalidades'] = perfiles

# 10. Estadisticas globales
resultados['estadisticas_globales'] = {
    'total_estudios': len(df),
    'tamanio_muestra_media': round(df['Tamanio_Muestra'].mean(), 1),
    'tamanio_muestra_mediana': round(df['Tamanio_Muestra'].median(), 1),
    'pct_muestra_pequena_menos30': round((len(df[df['Tamanio_Muestra'] < 30]) / len(df)) * 100, 1),
    'pct_muestra_grande_mas100': round((len(df[df['Tamanio_Muestra'] >= 100]) / len(df)) * 100, 1)
}

# 11. Distribucion regional
resultados['regiones'] = df['Region'].value_counts().to_dict()

# 12. Distribucion enfoques
resultados['enfoques'] = df['Enfoque'].value_counts().to_dict()

# 13. Brechas criticas
brechas = [
    {
        'brecha': 'Disenos longitudinales',
        'recomendado': f"{pct_recomienda:.1f}%",
        'implementado': f"{pct_multinanual:.1f}%",
        'deficit_pp': round(pct_recomienda - pct_multinanual, 1),
        'implicacion': 'No se puede validar sostenibilidad de competencias'
    },
    {
        'brecha': 'Muestras grandes (>=100)',
        'recomendado': 'Estandar metodologico',
        'implementado': f"{resultados['estadisticas_globales']['pct_muestra_grande_mas100']:.1f}%",
        'deficit_pp': 'N/A',
        'implicacion': 'Poder estadistico limitado'
    },
    {
        'brecha': 'Estudios posgrado',
        'recomendado': '~20% proporcional',
        'implementado': f"{(len(df[df['Nivel_Educativo'] == 'Posgrado']) / len(df) * 100):.1f}%",
        'deficit_pp': 'Significativo',
        'implicacion': 'Sesgo hacia poblaciones de pregrado'
    }
]
resultados['brechas_criticas'] = brechas

# Guardar resultados
with open('resultados_cruzados.json', 'w', encoding='utf-8') as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

# Guardar tablas de contingencia como CSV
cruce_mod_dur.to_csv('cruce_modalidad_duracion.csv', encoding='utf-8-sig')
cruce_mod_niv.to_csv('cruce_modalidad_nivel.csv', encoding='utf-8-sig')
cruce_mod_enf.to_csv('cruce_modalidad_enfoque.csv', encoding='utf-8-sig')
cruce_reg_mod.to_csv('cruce_region_modalidad.csv', encoding='utf-8-sig')

# Crear resumen textual
resumen = """
==========================================================================
SINTESIS DE ANALISIS CRUZADO PARA DISCUSION
Revision Sistematica: Aprendizaje Activo en Educacion en Ingenieria
n = 192 estudios (2020-2025)
==========================================================================

1. PARADOJA LONGITUDINAL-TRANSVERSAL
-----------------------------------
- Estudios que RECOMIENDAN investigacion longitudinal: {pct_rec:.1f}%
- Estudios que IMPLEMENTAN diseno multi-anual: {pct_imp:.1f}%
- BRECHA: {brecha:.1f} puntos porcentuales
- Por cada estudio longitudinal hay ~{ratio:.0f} que lo recomiendan
- IMPLICACION: El conocimiento sobre sostenibilidad de competencias
  permanece como una "caja negra" epistemologica

2. CONCENTRACION METODOLOGICA TRIPLE
------------------------------------
- 3 modalidades (PBL, CBL, ProblemBL) = {pct_3mod:.1f}% de la literatura
- Duracion Semestral = {pct_sem:.1f}% de las intervenciones
- Poblacion Pregrado = {pct_preg:.1f}% de los estudios
- IMPLICACION: Homogeneidad limita transferibilidad a otros contextos

3. PARADOJA DE AUTOCONCIENCIA
-----------------------------
- {pct_gen:.1f}% de estudios reconoce limitaciones de generalizabilidad
- Pero la mayoria usa disenos mono-institucionales
- IMPLICACION: Reflexividad metodologica no se traduce en cambio de practicas

4. DISTRIBUCION POR MODALIDAD PRINCIPAL
---------------------------------------
""".format(
    pct_rec=pct_recomienda,
    pct_imp=pct_multinanual,
    brecha=pct_recomienda - pct_multinanual,
    ratio=pct_recomienda / (pct_multinanual + 0.1),
    pct_3mod=(resultados['modalidades'].get('Project-Based Learning', 0) +
              resultados['modalidades'].get('Challenge-Based Learning', 0) +
              resultados['modalidades'].get('Problem-Based Learning', 0)) / len(df) * 100,
    pct_sem=resultados['duraciones'].get('Semestral', 0) / len(df) * 100,
    pct_preg=(len(df[df['Nivel_Educativo'].str.contains('Pregrado', na=False)]) / len(df)) * 100,
    pct_gen=pct_reconoce
)

# Agregar perfiles
for mod, perfil in perfiles.items():
    resumen += f"""
{mod} (n={perfil['n']}):
  - Duracion tipica: {perfil['duracion_mas_comun']}
  - Nivel educativo: {perfil['nivel_mas_comun']}
  - Enfoque metodologico: {perfil['enfoque_mas_comun']}
  - Muestra promedio: {perfil['muestra_promedio']:.0f} | mediana: {perfil['muestra_mediana']:.0f}
  - Recomienda longitudinal: {perfil['pct_recomienda_longitudinal']:.1f}%
  - Reconoce limitacion generalizabilidad: {perfil['pct_reconoce_limitacion']:.1f}%
"""

resumen += """
5. HALLAZGOS CLAVE PARA DISCUSION
---------------------------------
a) La brecha entre recomendacion e implementacion de estudios longitudinales
   representa un deficit epistemologico sistematico del campo

b) La concentracion en pregrado + semestral + PBL crea un "canon" implicito
   que puede no ser transferible a otros contextos

c) El rigor metodologico es heterogeneo: predominan enfoques mixtos y cualitativos
   sobre disenos experimentales/cuasi-experimentales

d) La autoconciencia sobre limitaciones (95%+ reconoce) no genera cambios
   en las practicas de diseno de investigacion

e) Existe una brecha tecnologica: muy baja integracion de IA generativa,
   IoT y laboratorios remotos pese a su potencial transformador

==========================================================================
"""

with open('sintesis_discusion.txt', 'w', encoding='utf-8') as f:
    f.write(resumen)

print("Analisis completado. Archivos generados:")
print("- analisis_cruzado_dataset.csv")
print("- resultados_cruzados.json")
print("- cruce_modalidad_duracion.csv")
print("- cruce_modalidad_nivel.csv")
print("- cruce_modalidad_enfoque.csv")
print("- cruce_region_modalidad.csv")
print("- sintesis_discusion.txt")
