# -*- coding: utf-8 -*-
"""
FIGURAS PARA DISCUSION - Analisis Cruzado
Solo visualizaciones esenciales con alto valor agregado
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.sankey import Sankey
import json
import warnings
warnings.filterwarnings('ignore')

# Configuracion global
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False

# Cargar datos
with open('resultados_cruzados.json', 'r', encoding='utf-8') as f:
    datos = json.load(f)

df = pd.read_csv('analisis_cruzado_dataset.csv', encoding='utf-8-sig')

# Colores consistentes
COLORES = {
    'brecha': '#E74C3C',      # Rojo - deficit/brecha
    'logrado': '#27AE60',     # Verde - implementado
    'neutral': '#3498DB',     # Azul
    'advertencia': '#F39C12', # Naranja
    'gris': '#7F8C8D',
    'fondo': '#F8F9FA'
}

#==============================================================================
# FIGURA 1: PARADOJA LONGITUDINAL (La brecha mas critica)
#==============================================================================

fig1, ax1 = plt.subplots(figsize=(10, 6), facecolor='white')

# Datos
categorias = ['Studies\nRECOMMENDING\nlongitudinal research',
              'Studies\nIMPLEMENTING\nmulti-year designs']
valores = [77.6, 1.6]
colores = [COLORES['advertencia'], COLORES['logrado']]

# Barras
bars = ax1.barh(categorias, valores, color=colores, height=0.5, edgecolor='white', linewidth=2)

# Etiquetas en barras
ax1.text(valores[0] + 2, 0, f'{valores[0]}%', va='center', fontsize=14, fontweight='bold')
ax1.text(valores[1] + 2, 1, f'{valores[1]}%', va='center', fontsize=14, fontweight='bold')

# Flecha de brecha
ax1.annotate('', xy=(valores[1], 0.5), xytext=(valores[0], 0.5),
            arrowprops=dict(arrowstyle='<->', color=COLORES['brecha'], lw=3))
ax1.text((valores[0] + valores[1])/2, 0.65, 'GAP: 76 pp', ha='center',
         fontsize=16, fontweight='bold', color=COLORES['brecha'])

# Ratio
ax1.text(50, -0.5, 'Ratio 47:1', ha='center', fontsize=12,
         style='italic', color=COLORES['gris'])
ax1.text(50, -0.7, 'For every longitudinal study implemented,\n47 studies recommend it as future research',
         ha='center', fontsize=10, color=COLORES['gris'])

ax1.set_xlim(0, 100)
ax1.set_xlabel('Percentage of studies (n=192)', fontsize=12)
ax1.set_title('THE LONGITUDINAL PARADOX\nSystemic Epistemological Deficit in Active Learning Research',
              fontsize=14, fontweight='bold', pad=20)

# Box con implicacion
textstr = 'Implication: Knowledge about competency\nsustainability remains a "black box"'
props = dict(boxstyle='round,pad=0.5', facecolor=COLORES['fondo'], edgecolor=COLORES['brecha'], linewidth=2)
ax1.text(0.98, 0.02, textstr, transform=ax1.transAxes, fontsize=10,
        verticalalignment='bottom', horizontalalignment='right', bbox=props)

plt.tight_layout()
plt.savefig('Fig_Discusion_1_Paradoja_Longitudinal.png', dpi=300, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()

print("Figura 1 generada: Paradoja Longitudinal")

#==============================================================================
# FIGURA 2: PERFILES COMPARATIVOS DE MODALIDADES (CBL como excepcion)
#==============================================================================

fig2, axes = plt.subplots(1, 3, figsize=(14, 5), facecolor='white')

modalidades = ['Project-Based\nLearning', 'Problem-Based\nLearning', 'Challenge-Based\nLearning']
perfiles = datos['perfiles_modalidades']

# Panel A: Tamano de muestra
ax_a = axes[0]
medianas = [perfiles['Project-Based Learning']['muestra_mediana'],
            perfiles['Problem-Based Learning']['muestra_mediana'],
            perfiles['Challenge-Based Learning']['muestra_mediana']]
colores_muestra = [COLORES['neutral'], COLORES['neutral'], COLORES['logrado']]
bars_a = ax_a.bar(modalidades, medianas, color=colores_muestra, edgecolor='white', linewidth=2)
ax_a.set_ylabel('Median sample size', fontsize=11)
ax_a.set_title('A. Sample Size', fontsize=12, fontweight='bold')
for bar, val in zip(bars_a, medianas):
    ax_a.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
              f'n={int(val)}', ha='center', fontsize=11, fontweight='bold')
ax_a.axhline(y=100, color=COLORES['brecha'], linestyle='--', alpha=0.7, label='Methodological standard (n=100)')
ax_a.legend(loc='upper left', fontsize=9)

# Panel B: Enfoque metodologico (simplificado)
ax_b = axes[1]
enfoques = ['Quantitative/\nExperimental', 'Mixed', 'Qualitative/\nCase study']
# Datos aproximados del cruce
pbl_enfoques = [7/60*100, 16/60*100, 15/60*100]  # Cuant+Exp, Mixto, Cual+Caso
probl_enfoques = [6/31*100, 4/31*100, 10/31*100]
cbl_enfoques = [8/21*100, 6/21*100, 6/21*100]

x = np.arange(len(enfoques))
width = 0.25
bars1 = ax_b.bar(x - width, pbl_enfoques, width, label='PBL', color=COLORES['neutral'], alpha=0.7)
bars2 = ax_b.bar(x, probl_enfoques, width, label='ProblemBL', color=COLORES['advertencia'], alpha=0.7)
bars3 = ax_b.bar(x + width, cbl_enfoques, width, label='CBL', color=COLORES['logrado'], alpha=0.7)
ax_b.set_ylabel('Percentage within modality', fontsize=11)
ax_b.set_title('B. Methodological Approach', fontsize=12, fontweight='bold')
ax_b.set_xticks(x)
ax_b.set_xticklabels(enfoques, fontsize=9)
ax_b.legend(loc='upper right', fontsize=9)

# Panel C: % que recomienda longitudinal vs reconoce limitacion
ax_c = axes[2]
rec_long = [perfiles['Project-Based Learning']['pct_recomienda_longitudinal'],
            perfiles['Problem-Based Learning']['pct_recomienda_longitudinal'],
            perfiles['Challenge-Based Learning']['pct_recomienda_longitudinal']]
rec_gen = [perfiles['Project-Based Learning']['pct_reconoce_limitacion'],
           perfiles['Problem-Based Learning']['pct_reconoce_limitacion'],
           perfiles['Challenge-Based Learning']['pct_reconoce_limitacion']]

x = np.arange(len(modalidades))
width = 0.35
bars1 = ax_c.bar(x - width/2, rec_long, width, label='Recommends longitudinal', color=COLORES['advertencia'])
bars2 = ax_c.bar(x + width/2, rec_gen, width, label='Acknowledges limitations', color=COLORES['gris'])
ax_c.set_ylabel('Percentage', fontsize=11)
ax_c.set_title('C. Methodological Awareness', fontsize=12, fontweight='bold')
ax_c.set_xticks(x)
ax_c.set_xticklabels(modalidades, fontsize=9)
ax_c.legend(loc='lower right', fontsize=9)
ax_c.set_ylim(0, 110)

# Destacar CBL
for ax in axes:
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

fig2.suptitle('COMPARATIVE PROFILES BY MODALITY\nCBL as Methodological Exception',
              fontsize=14, fontweight='bold', y=1.02)

plt.tight_layout()
plt.savefig('Fig_Discusion_2_Perfiles_Modalidad.png', dpi=300, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()

print("Figura 2 generada: Perfiles Comparativos de Modalidades")

#==============================================================================
# FIGURA 3: MATRIZ DE BRECHAS CRITICAS (Agenda de investigacion)
#==============================================================================

fig3, ax3 = plt.subplots(figsize=(10, 7), facecolor='white')

# Datos de brechas
brechas = [
    {'nombre': 'Longitudinal designs', 'recomendado': 77.6, 'implementado': 1.6, 'tipo': 'critical'},
    {'nombre': 'Large samples (n>=100)', 'recomendado': 70, 'implementado': 29.7, 'tipo': 'high'},
    {'nombre': 'Graduate populations', 'recomendado': 20, 'implementado': 10.4, 'tipo': 'high'},
    {'nombre': 'Experimental designs', 'recomendado': 50, 'implementado': 11.5, 'tipo': 'high'},
    {'nombre': 'Multi-institutional', 'recomendado': 50, 'implementado': 17.7, 'tipo': 'moderate'},
    {'nombre': 'Generative AI integration', 'recomendado': 30, 'implementado': 0.5, 'tipo': 'emerging'},
]

y_pos = np.arange(len(brechas))
nombres = [b['nombre'] for b in brechas]
recomendado = [b['recomendado'] for b in brechas]
implementado = [b['implementado'] for b in brechas]
brechas_val = [r - i for r, i in zip(recomendado, implementado)]

# Colores por tipo
color_map = {'critical': COLORES['brecha'], 'high': COLORES['advertencia'],
             'moderate': COLORES['neutral'], 'emerging': '#9B59B6'}
colores_brechas = [color_map[b['tipo']] for b in brechas]

# Grafico de barras apiladas horizontal
bars_impl = ax3.barh(y_pos, implementado, height=0.6, color=COLORES['logrado'],
                      label='Implemented', edgecolor='white', linewidth=1)
bars_brecha = ax3.barh(y_pos, brechas_val, height=0.6, left=implementado,
                        color=colores_brechas, alpha=0.7, label='Gap', edgecolor='white', linewidth=1)

# Etiquetas
for i, (impl, brecha, rec) in enumerate(zip(implementado, brechas_val, recomendado)):
    ax3.text(impl/2, i, f'{impl:.0f}%', ha='center', va='center',
             fontsize=10, color='white', fontweight='bold')
    if brecha > 10:
        ax3.text(impl + brecha/2, i, f'{brecha:.0f}pp', ha='center', va='center',
                 fontsize=10, color='white', fontweight='bold')
    ax3.text(rec + 2, i, f'Target: {rec:.0f}%', ha='left', va='center',
             fontsize=9, color=COLORES['gris'])

ax3.set_yticks(y_pos)
ax3.set_yticklabels(nombres, fontsize=11)
ax3.set_xlabel('Percentage', fontsize=12)
ax3.set_xlim(0, 100)
ax3.invert_yaxis()

# Leyenda de prioridad
legend_elements = [
    mpatches.Patch(facecolor=COLORES['brecha'], label='Critical priority'),
    mpatches.Patch(facecolor=COLORES['advertencia'], label='High priority'),
    mpatches.Patch(facecolor=COLORES['neutral'], label='Moderate priority'),
    mpatches.Patch(facecolor='#9B59B6', label='Emerging priority'),
    mpatches.Patch(facecolor=COLORES['logrado'], label='Currently implemented')
]
ax3.legend(handles=legend_elements, loc='lower right', fontsize=9, framealpha=0.9)

ax3.set_title('CRITICAL GAPS MATRIX\nFuture Research Agenda in Active Learning for Engineering Education',
              fontsize=14, fontweight='bold', pad=15)

# Linea vertical de referencia
ax3.axvline(x=50, color=COLORES['gris'], linestyle=':', alpha=0.5)

plt.tight_layout()
plt.savefig('Fig_Discusion_3_Matriz_Brechas.png', dpi=300, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()

print("Figura 3 generada: Matriz de Brechas Criticas")

#==============================================================================
# FIGURA 4: PARADOJA DE AUTOCONCIENCIA (Saber vs Hacer)
#==============================================================================

fig4, ax4 = plt.subplots(figsize=(9, 7), facecolor='white')

# Datos para el diagrama
categorias = ['Acknowledges\ngeneralizability\nlimitations',
              'Recommends\nlongitudinal\nresearch',
              'Uses\nsingle-institution\ndesign',
              'Implements\nmulti-year\ndesign']
valores = [95.8, 77.6, 82.3, 1.6]
colores = [COLORES['advertencia'], COLORES['advertencia'], COLORES['brecha'], COLORES['logrado']]

# Posiciones para layout 2x2
posiciones = [(0, 1), (1, 1), (0, 0), (1, 0)]

for i, (cat, val, color, pos) in enumerate(zip(categorias, valores, colores, posiciones)):
    circle = plt.Circle(pos, 0.35, color=color, alpha=0.8)
    ax4.add_patch(circle)
    ax4.text(pos[0], pos[1] + 0.05, f'{val}%', ha='center', va='center',
             fontsize=18, fontweight='bold', color='white')
    ax4.text(pos[0], pos[1] - 0.55, cat, ha='center', va='top',
             fontsize=10, color='black', linespacing=1.2)

# Flechas y etiquetas de contradiccion
ax4.annotate('', xy=(0, 0.6), xytext=(0, 0.4),
            arrowprops=dict(arrowstyle='->', color=COLORES['gris'], lw=2))
ax4.annotate('', xy=(1, 0.6), xytext=(1, 0.4),
            arrowprops=dict(arrowstyle='->', color=COLORES['gris'], lw=2))

# Etiquetas de seccion
ax4.text(0.5, 1.5, 'METHODOLOGICAL AWARENESS\n(What the field KNOWS)', ha='center',
         fontsize=12, fontweight='bold', color=COLORES['advertencia'])
ax4.text(0.5, -0.5, 'RESEARCH PRACTICE\n(What the field DOES)', ha='center',
         fontsize=12, fontweight='bold', color=COLORES['brecha'])

# Linea divisoria
ax4.axhline(y=0.5, color=COLORES['gris'], linestyle='--', alpha=0.5, xmin=0.1, xmax=0.9)

# Cuadro de conclusion
textstr = 'PARADOX: High methodological reflexivity\ndoes NOT translate into transformed practices'
props = dict(boxstyle='round,pad=0.5', facecolor=COLORES['fondo'],
             edgecolor=COLORES['brecha'], linewidth=2)
ax4.text(0.5, -0.9, textstr, ha='center', fontsize=11,
         fontweight='bold', bbox=props)

ax4.set_xlim(-0.6, 1.6)
ax4.set_ylim(-1.2, 1.8)
ax4.set_aspect('equal')
ax4.axis('off')

ax4.set_title('THE SELF-AWARENESS PARADOX\nKnowing vs. Doing in Active Learning Research',
              fontsize=14, fontweight='bold', pad=10)

plt.tight_layout()
plt.savefig('Fig_Discusion_4_Paradoja_Autoconciencia.png', dpi=300, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()

print("Figura 4 generada: Paradoja de Autoconciencia")

#==============================================================================
# RESUMEN
#==============================================================================

print("\n" + "="*60)
print("FIGURAS GENERADAS PARA DISCUSION")
print("="*60)
print("""
1. Fig_Discusion_1_Paradoja_Longitudinal.png
   -> Visualiza la brecha de 76pp (hallazgo mas critico)

2. Fig_Discusion_2_Perfiles_Modalidad.png
   -> Compara PBL, ProblemBL y CBL (CBL como excepcion)

3. Fig_Discusion_3_Matriz_Brechas.png
   -> Sintesis de brechas para agenda de investigacion

4. Fig_Discusion_4_Paradoja_Autoconciencia.png
   -> Contraste entre saber y hacer del campo
""")
print("="*60)
