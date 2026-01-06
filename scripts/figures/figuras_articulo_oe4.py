# -*- coding: utf-8 -*-
"""
================================================================================
FIGURAS DE ALTO IMPACTO PARA OE4
Mapeo de Herramientas Tecnológicas y Técnicas Analíticas en Aprendizaje Activo
================================================================================
3 Figuras individuales para revista de alto impacto
- Figure 1: Technology Integration Landscape
- Figure 2: Methodological Gaps Analysis
- Figure 3: Engagement-Performance Outcome Matrix
================================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import seaborn as sns
from pathlib import Path
import re

# ==============================================================================
# CONFIGURACIÓN GLOBAL PARA REVISTA DE ALTO IMPACTO
# ==============================================================================

plt.rcParams.update({
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif', 'Georgia'],
    'font.size': 9,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 8,
    'figure.figsize': (7, 5),
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.8,
    'grid.linewidth': 0.5,
    'lines.linewidth': 1.5,
    'patch.linewidth': 0.5,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.1,
    'text.usetex': False,
})

# Paleta profesional para publicación
COLORS = {
    'primary': '#2C3E50',      # Azul oscuro
    'secondary': '#3498DB',    # Azul medio
    'accent': '#E74C3C',       # Rojo (para brechas)
    'success': '#27AE60',      # Verde
    'warning': '#F39C12',      # Naranja
    'purple': '#9B59B6',       # Púrpura
    'teal': '#1ABC9C',         # Verde azulado
    'gray': '#7F8C8D',         # Gris
    'light_gray': '#ECF0F1',   # Gris claro
    'dark': '#1A252F',         # Casi negro
}

# Paleta secuencial para categorías
SEQUENTIAL_PALETTE = ['#3498DB', '#2980B9', '#1F618D', '#1A5276', '#154360']
CATEGORICAL_PALETTE = ['#3498DB', '#27AE60', '#9B59B6', '#F39C12', '#1ABC9C',
                       '#E74C3C', '#34495E', '#16A085', '#8E44AD', '#D35400']

OUTPUT_DIR = Path("G:/ABDCRevSis/desarrolloNov25/oe4/figuras_articulo")
OUTPUT_DIR.mkdir(exist_ok=True)

# ==============================================================================
# CARGA Y PROCESAMIENTO DE DATOS
# ==============================================================================

def load_and_process_data():
    """Carga datos y realiza codificación."""
    df = pd.read_csv("G:/ABDCRevSis/desarrolloNov25/oe4/datosOe4.csv",
                     sep=';', encoding='utf-8-sig')

    total = len(df)
    print(f"Total studies: {total}")

    # Categorías tecnológicas
    tech_categories = {
        'Project-Based Learning': ['project-based learning', 'pbl', 'project-based', 'project work', 'capstone'],
        'Problem-Based Learning': ['problem-based learning', 'problem-based'],
        'Challenge-Based Learning': ['challenge-based learning', 'cbl', 'challenge-based', 'grand challenge'],
        'Online/Virtual Learning': ['online', 'virtual', 'webquest', 'remote', 'lms', 'e-learning', 'blended', 'flipped'],
        'Simulation Software': ['simulation', 'simulator', 'ansys', 'matlab', 'geogebra', 'tinkercad', 'virtual lab'],
        'Design Thinking/CDIO': ['design thinking', 'cdio', 'prototyping', 'design sprint', 'engineering design process'],
        'IoT & Remote Labs': ['iot', 'internet of things', 'remote lab', 'arduino', 'raspberry', 'sensor', 'robotics'],
        'Service Learning': ['service learning', 'service-learning', 'community', 'aprendizaje-servicio'],
        'Collaborative Tools': ['collaborative', 'teamwork', 'scrum', 'agile', 'trello', 'peer learning'],
        'Generative AI/LLM': ['generative ai', 'chatgpt', 'gpt', 'llm', 'large language model', 'ai-assisted']
    }

    tech_results = {}
    for cat, keywords in tech_categories.items():
        count = 0
        for idx, row in df.iterrows():
            combined = (str(row.get('esp.domain_specific_concepts.main_technology_or_intervention', '')) +
                       str(row.get('gen.detailed_methodology.data_collection_instruments', ''))).lower()
            if any(kw in combined for kw in keywords):
                count += 1
        tech_results[cat] = {'count': count, 'percentage': round(count/total*100, 1)}

    # Técnicas analíticas
    technique_categories = {
        'Descriptive Statistics': ['mean', 'standard deviation', 'frequency', 'percentage', 'descriptive', 'median'],
        'Inferential Statistics': ['t-test', 'anova', 'p-value', 'p <', 'regression', 'correlation', 'chi-square', 'mann-whitney'],
        'Thematic Analysis': ['thematic analysis', 'themes', 'thematic', 'coding'],
        'Content Analysis': ['content analysis', 'categorization', 'qualitative coding'],
        'SEM/PLS Modeling': ['pls-sem', 'sem', 'structural equation', 'factor analysis', 'path analysis'],
        'Case Study': ['case study', 'case-based', 'phenomenological']
    }

    technique_results = {}
    for cat, keywords in technique_categories.items():
        count = 0
        for idx, row in df.iterrows():
            combined = (str(row.get('gen.detailed_methodology.data_analysis', '')) +
                       str(row.get('gen.detailed_methodology.research_approach', '')) +
                       str(row.get('gen.detailed_results.statistical_results', ''))).lower()
            if any(kw in combined for kw in keywords):
                count += 1
        technique_results[cat] = {'count': count, 'percentage': round(count/total*100, 1)}

    # Engagement indicators
    engagement_indicators = {
        'Cognitive\nEngagement': ['understanding', 'learning', 'knowledge', 'critical thinking', 'problem-solving', 'analytical'],
        'Emotional\nEngagement': ['satisfaction', 'motivation', 'interest', 'enjoyment', 'confidence', 'enthusiasm'],
        'Social\nEngagement': ['collaboration', 'teamwork', 'communication', 'peer', 'group work', 'discussion'],
        'Behavioral\nEngagement': ['participation', 'attendance', 'completion', 'activity', 'interaction', 'hands-on']
    }

    performance_indicators = {
        'Skill\nDevelopment': ['skill', 'competence', 'ability', 'soft skills', 'technical skills', 'professional'],
        'Academic\nPerformance': ['grade', 'score', 'academic performance', 'exam', 'gpa', 'marks', 'pass rate'],
        'Project\nQuality': ['project outcome', 'prototype', 'deliverable', 'quality', 'creativity', 'innovation']
    }

    engagement_results = {}
    for ind, keywords in engagement_indicators.items():
        count = 0
        for idx, row in df.iterrows():
            combined = (str(row.get('gen.detailed_results.main_findings', '')) +
                       str(row.get('gen.detailed_results.secondary_findings', ''))).lower()
            if any(kw in combined for kw in keywords):
                count += 1
        engagement_results[ind] = {'count': count, 'percentage': round(count/total*100, 1)}

    performance_results = {}
    for ind, keywords in performance_indicators.items():
        count = 0
        for idx, row in df.iterrows():
            combined = (str(row.get('gen.detailed_results.main_findings', '')) +
                       str(row.get('gen.detailed_results.secondary_findings', ''))).lower()
            if any(kw in combined for kw in keywords):
                count += 1
        performance_results[ind] = {'count': count, 'percentage': round(count/total*100, 1)}

    # Brechas metodológicas
    gaps = {
        'No Generative AI\nIntegration': 0,
        'No Longitudinal\nDesign': 0,
        'No Control\nGroup': 0,
        'Limited Statistical\nRigor': 0,
        'Small Sample\nSize (N<50)': 0
    }

    for idx, row in df.iterrows():
        # GenAI
        tech = str(row.get('esp.domain_specific_concepts.main_technology_or_intervention', '')).lower()
        if not any(kw in tech for kw in ['generative ai', 'chatgpt', 'gpt', 'llm']):
            gaps['No Generative AI\nIntegration'] += 1

        # Longitudinal
        approach = str(row.get('gen.detailed_methodology.research_approach', '')).lower()
        findings = str(row.get('gen.detailed_results.main_findings', '')).lower()
        if not any(kw in approach + findings for kw in ['longitudinal', 'follow-up', 'long-term']):
            gaps['No Longitudinal\nDesign'] += 1

        # Control group
        if not any(kw in approach for kw in ['control group', 'experimental', 'comparison group', 'quasi-experimental']):
            gaps['No Control\nGroup'] += 1

        # Statistical rigor
        stats = str(row.get('gen.detailed_results.statistical_results', '')).lower()
        if 'not mentioned' in stats or stats.strip() == '' or stats == 'nan':
            gaps['Limited Statistical\nRigor'] += 1

        # Sample size
        sample = str(row.get('gen.detailed_methodology.sample_size', ''))
        numbers = re.findall(r'\d+', sample)
        if numbers:
            max_n = max(int(n) for n in numbers if int(n) < 10000)
            if max_n < 50:
                gaps['Small Sample\nSize (N<50)'] += 1

    gap_results = {k: {'count': v, 'percentage': round(v/total*100, 1)} for k, v in gaps.items()}

    return {
        'total': total,
        'technology': tech_results,
        'techniques': technique_results,
        'engagement': engagement_results,
        'performance': performance_results,
        'gaps': gap_results
    }

# ==============================================================================
# FIGURE 1: TECHNOLOGY INTEGRATION LANDSCAPE
# ==============================================================================

def create_figure1_technology_landscape(data):
    """
    Figure 1: Technology Integration Landscape in Active Learning Studies
    Gráfico de barras horizontal con categorías tecnológicas y brecha de IA destacada.
    """
    tech = data['technology']
    total = data['total']

    # Ordenar por frecuencia (descendente)
    sorted_tech = sorted(tech.items(), key=lambda x: x[1]['count'], reverse=True)
    categories = [x[0] for x in sorted_tech]
    counts = [x[1]['count'] for x in sorted_tech]
    percentages = [x[1]['percentage'] for x in sorted_tech]

    # Crear figura
    fig, ax = plt.subplots(figsize=(7, 5.5))

    # Colores: destacar Generative AI como brecha crítica
    colors = []
    for cat in categories:
        if 'Generative AI' in cat:
            colors.append(COLORS['accent'])
        elif percentages[categories.index(cat)] >= 30:
            colors.append(COLORS['secondary'])
        elif percentages[categories.index(cat)] >= 15:
            colors.append('#5DADE2')
        else:
            colors.append('#85C1E9')

    # Crear barras
    y_pos = np.arange(len(categories))
    bars = ax.barh(y_pos, percentages, height=0.7, color=colors,
                   edgecolor='white', linewidth=0.8)

    # Destacar la barra de AI con patrón
    for i, (bar, cat) in enumerate(zip(bars, categories)):
        if 'Generative AI' in cat:
            bar.set_hatch('///')
            bar.set_edgecolor(COLORS['accent'])
            bar.set_linewidth(1.5)

    # Configurar ejes
    ax.set_yticks(y_pos)
    ax.set_yticklabels(categories, fontsize=9)
    ax.set_xlabel('Percentage of Studies (%)', fontsize=10, fontweight='medium')
    ax.set_xlim(0, 60)

    # Líneas de referencia
    ax.axvline(x=25, color=COLORS['gray'], linestyle='--', alpha=0.4, linewidth=0.8)
    ax.axvline(x=50, color=COLORS['gray'], linestyle='--', alpha=0.4, linewidth=0.8)

    # Grid sutil
    ax.xaxis.grid(True, linestyle='-', alpha=0.2)
    ax.set_axisbelow(True)

    # Etiquetas de valor
    for i, (bar, pct, cnt) in enumerate(zip(bars, percentages, counts)):
        if pct >= 5:
            ax.text(pct + 0.8, i, f'{pct}%\n(n={cnt})', va='center', ha='left',
                   fontsize=8, color=COLORS['dark'])
        else:
            ax.text(pct + 0.5, i, f'{pct}% (n={cnt})', va='center', ha='left',
                   fontsize=7, color=COLORS['accent'] if 'Generative AI' in categories[i] else COLORS['dark'])

    # Anotación de brecha crítica
    ai_idx = categories.index([c for c in categories if 'Generative AI' in c][0])
    ax.annotate('CRITICAL GAP',
               xy=(percentages[ai_idx] + 1, ai_idx),
               xytext=(20, ai_idx + 0.8),
               fontsize=8, fontweight='bold', color=COLORS['accent'],
               arrowprops=dict(arrowstyle='->', color=COLORS['accent'], lw=1.2),
               bbox=dict(boxstyle='round,pad=0.3', facecolor='#FADBD8',
                        edgecolor=COLORS['accent'], alpha=0.9))

    # Título
    ax.set_title('Technology Integration in Active Learning\nfor Engineering Education',
                fontsize=11, fontweight='bold', pad=12, loc='left')

    # Subtítulo con N
    ax.text(0, 1.02, f'N = {total} studies', transform=ax.transAxes,
           fontsize=9, style='italic', color=COLORS['gray'])

    # Leyenda
    legend_elements = [
        mpatches.Patch(facecolor=COLORS['secondary'], edgecolor='white',
                      label='High adoption (≥30%)'),
        mpatches.Patch(facecolor='#85C1E9', edgecolor='white',
                      label='Moderate adoption (<30%)'),
        mpatches.Patch(facecolor=COLORS['accent'], edgecolor=COLORS['accent'],
                      hatch='///', label='Identified research gap')
    ]
    ax.legend(handles=legend_elements, loc='lower right', framealpha=0.95,
             fontsize=8, edgecolor=COLORS['light_gray'])

    # Nota al pie
    fig.text(0.12, 0.02,
            'Note: Categories are not mutually exclusive; studies may employ multiple technologies.',
            fontsize=7, style='italic', color=COLORS['gray'])

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.08)

    # Guardar
    fig.savefig(OUTPUT_DIR / 'Figure1_Technology_Landscape.png', dpi=300,
               facecolor='white', edgecolor='none')
    fig.savefig(OUTPUT_DIR / 'Figure1_Technology_Landscape.pdf',
               facecolor='white', edgecolor='none')
    fig.savefig(OUTPUT_DIR / 'Figure1_Technology_Landscape.tiff', dpi=300,
               facecolor='white', edgecolor='none')
    plt.close()

    print("Figure 1: Technology Integration Landscape - SAVED")

# ==============================================================================
# FIGURE 2: METHODOLOGICAL GAPS RADAR
# ==============================================================================

def create_figure2_methodological_gaps(data):
    """
    Figure 2: Methodological Gaps in Active Learning Research
    Gráfico combinado: barras + radar para mostrar brechas críticas.
    """
    gaps = data['gaps']
    total = data['total']

    # Ordenar por porcentaje
    sorted_gaps = sorted(gaps.items(), key=lambda x: x[1]['percentage'], reverse=True)
    categories = [x[0] for x in sorted_gaps]
    percentages = [x[1]['percentage'] for x in sorted_gaps]
    counts = [x[1]['count'] for x in sorted_gaps]

    # Crear figura con dos subplots
    fig = plt.figure(figsize=(9, 4.5))

    # === SUBPLOT 1: Barras horizontales ===
    ax1 = fig.add_subplot(121)

    # Colores según severidad
    colors = []
    for pct in percentages:
        if pct >= 90:
            colors.append(COLORS['accent'])
        elif pct >= 50:
            colors.append(COLORS['warning'])
        else:
            colors.append(COLORS['success'])

    y_pos = np.arange(len(categories))
    bars = ax1.barh(y_pos, percentages, height=0.65, color=colors,
                   edgecolor='white', linewidth=1)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(categories, fontsize=9)
    ax1.set_xlabel('Percentage of Studies with Gap (%)', fontsize=9)
    ax1.set_xlim(0, 110)

    # Líneas de umbral
    ax1.axvline(x=50, color=COLORS['warning'], linestyle='--', alpha=0.6, linewidth=1, label='Moderate concern')
    ax1.axvline(x=75, color=COLORS['accent'], linestyle='--', alpha=0.6, linewidth=1, label='Critical threshold')

    # Etiquetas
    for i, (bar, pct, cnt) in enumerate(zip(bars, percentages, counts)):
        label_x = min(pct + 1.5, 95)
        ax1.text(label_x, i, f'{pct}%', va='center', ha='left',
                fontsize=9, fontweight='bold', color=colors[i])

    ax1.set_title('(a) Gap Prevalence Analysis', fontsize=10, fontweight='bold', loc='left')
    ax1.xaxis.grid(True, linestyle='-', alpha=0.2)
    ax1.set_axisbelow(True)

    # Leyenda de severidad
    legend_elements = [
        mpatches.Patch(facecolor=COLORS['accent'], label='Critical (≥90%)'),
        mpatches.Patch(facecolor=COLORS['warning'], label='Moderate (50-89%)'),
        mpatches.Patch(facecolor=COLORS['success'], label='Low (<50%)')
    ]
    ax1.legend(handles=legend_elements, loc='lower right', fontsize=7,
              framealpha=0.9, title='Severity', title_fontsize=8)

    # === SUBPLOT 2: Radar chart ===
    ax2 = fig.add_subplot(122, projection='polar')

    # Preparar datos para radar
    N = len(categories)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]  # Cerrar el círculo
    percentages_radar = percentages + percentages[:1]

    # Plot
    ax2.plot(angles, percentages_radar, 'o-', linewidth=2, color=COLORS['accent'], markersize=6)
    ax2.fill(angles, percentages_radar, alpha=0.25, color=COLORS['accent'])

    # Configurar radar
    ax2.set_xticks(angles[:-1])
    # Etiquetas más cortas para radar
    short_labels = ['GenAI Gap', 'Longitudinal', 'Control Group', 'Statistical\nRigor', 'Sample Size']
    ax2.set_xticklabels(short_labels, fontsize=8)
    ax2.set_ylim(0, 100)
    ax2.set_yticks([25, 50, 75, 100])
    ax2.set_yticklabels(['25%', '50%', '75%', '100%'], fontsize=7, color=COLORS['gray'])

    # Línea de umbral crítico
    critical_line = [75] * (N + 1)
    ax2.plot(angles, critical_line, '--', color=COLORS['accent'], alpha=0.5, linewidth=1)

    ax2.set_title('(b) Gap Profile', fontsize=10, fontweight='bold', pad=15)

    # Título general
    fig.suptitle('Methodological Gaps in Active Learning Research for Engineering Education',
                fontsize=11, fontweight='bold', y=1.02)

    # Nota
    fig.text(0.5, -0.02,
            f'Note: Analysis based on N = {total} studies. Gaps identified through systematic coding of methodology fields.',
            ha='center', fontsize=7, style='italic', color=COLORS['gray'])

    plt.tight_layout()

    # Guardar
    fig.savefig(OUTPUT_DIR / 'Figure2_Methodological_Gaps.png', dpi=300,
               facecolor='white', edgecolor='none', bbox_inches='tight')
    fig.savefig(OUTPUT_DIR / 'Figure2_Methodological_Gaps.pdf',
               facecolor='white', edgecolor='none', bbox_inches='tight')
    fig.savefig(OUTPUT_DIR / 'Figure2_Methodological_Gaps.tiff', dpi=300,
               facecolor='white', edgecolor='none', bbox_inches='tight')
    plt.close()

    print("Figure 2: Methodological Gaps Analysis - SAVED")

# ==============================================================================
# FIGURE 3: ENGAGEMENT-PERFORMANCE OUTCOME MATRIX
# ==============================================================================

def create_figure3_outcomes_matrix(data):
    """
    Figure 3: Engagement and Performance Outcomes in Active Learning Studies
    Visualización de indicadores de engagement y performance con estructura clara.
    """
    engagement = data['engagement']
    performance = data['performance']
    total = data['total']

    # Preparar datos
    eng_labels = list(engagement.keys())
    eng_values = [engagement[k]['percentage'] for k in eng_labels]
    eng_counts = [engagement[k]['count'] for k in eng_labels]

    perf_labels = list(performance.keys())
    perf_values = [performance[k]['percentage'] for k in perf_labels]
    perf_counts = [performance[k]['count'] for k in perf_labels]

    # Crear figura
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))

    # === SUBPLOT 1: Engagement Indicators ===
    ax1 = axes[0]

    # Colores degradados para engagement
    eng_colors = ['#3498DB', '#5DADE2', '#85C1E9', '#AED6F1']

    # Barras horizontales
    y_pos = np.arange(len(eng_labels))
    bars1 = ax1.barh(y_pos, eng_values, height=0.6, color=eng_colors,
                    edgecolor='white', linewidth=1)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(eng_labels, fontsize=9)
    ax1.set_xlabel('Percentage of Studies (%)', fontsize=9)
    ax1.set_xlim(0, 85)

    # Etiquetas
    for i, (bar, pct, cnt) in enumerate(zip(bars1, eng_values, eng_counts)):
        ax1.text(pct + 1, i, f'{pct}% (n={cnt})', va='center', ha='left',
                fontsize=8, color=COLORS['dark'])

    ax1.set_title('(a) Engagement Indicators', fontsize=10, fontweight='bold', loc='left')
    ax1.xaxis.grid(True, linestyle='-', alpha=0.2)
    ax1.set_axisbelow(True)

    # Indicador de tipo
    ax1.text(0.02, 0.98, 'ENGAGEMENT', transform=ax1.transAxes, fontsize=8,
            fontweight='bold', color=COLORS['secondary'], va='top',
            bbox=dict(boxstyle='round,pad=0.3', facecolor=COLORS['light_gray'],
                     edgecolor=COLORS['secondary'], alpha=0.8))

    # === SUBPLOT 2: Performance Indicators ===
    ax2 = axes[1]

    # Colores degradados para performance
    perf_colors = ['#27AE60', '#52BE80', '#7DCEA0']

    y_pos2 = np.arange(len(perf_labels))
    bars2 = ax2.barh(y_pos2, perf_values, height=0.6, color=perf_colors,
                    edgecolor='white', linewidth=1)

    ax2.set_yticks(y_pos2)
    ax2.set_yticklabels(perf_labels, fontsize=9)
    ax2.set_xlabel('Percentage of Studies (%)', fontsize=9)
    ax2.set_xlim(0, 85)

    # Etiquetas
    for i, (bar, pct, cnt) in enumerate(zip(bars2, perf_values, perf_counts)):
        ax2.text(pct + 1, i, f'{pct}% (n={cnt})', va='center', ha='left',
                fontsize=8, color=COLORS['dark'])

    ax2.set_title('(b) Performance Indicators', fontsize=10, fontweight='bold', loc='left')
    ax2.xaxis.grid(True, linestyle='-', alpha=0.2)
    ax2.set_axisbelow(True)

    # Indicador de tipo
    ax2.text(0.02, 0.98, 'PERFORMANCE', transform=ax2.transAxes, fontsize=8,
            fontweight='bold', color=COLORS['success'], va='top',
            bbox=dict(boxstyle='round,pad=0.3', facecolor=COLORS['light_gray'],
                     edgecolor=COLORS['success'], alpha=0.8))

    # Título general
    fig.suptitle('Measured Outcomes in Active Learning Studies for Engineering Education',
                fontsize=11, fontweight='bold', y=1.02)

    # Texto explicativo
    fig.text(0.5, -0.04,
            f'Note: N = {total} studies. Indicators coded from main_findings and secondary_findings fields.\n'
            'Categories are not mutually exclusive; studies may report multiple outcome types.',
            ha='center', fontsize=7, style='italic', color=COLORS['gray'])

    # Insights box
    max_eng = max(eng_values)
    max_eng_label = eng_labels[eng_values.index(max_eng)].replace('\n', ' ')
    max_perf = max(perf_values)
    max_perf_label = perf_labels[perf_values.index(max_perf)].replace('\n', ' ')

    plt.tight_layout()

    # Guardar
    fig.savefig(OUTPUT_DIR / 'Figure3_Outcomes_Matrix.png', dpi=300,
               facecolor='white', edgecolor='none', bbox_inches='tight')
    fig.savefig(OUTPUT_DIR / 'Figure3_Outcomes_Matrix.pdf',
               facecolor='white', edgecolor='none', bbox_inches='tight')
    fig.savefig(OUTPUT_DIR / 'Figure3_Outcomes_Matrix.tiff', dpi=300,
               facecolor='white', edgecolor='none', bbox_inches='tight')
    plt.close()

    print("Figure 3: Engagement-Performance Outcomes Matrix - SAVED")

# ==============================================================================
# FUNCIÓN PRINCIPAL
# ==============================================================================

def main():
    """Genera las 3 figuras de alto impacto."""

    print("=" * 60)
    print("GENERATING HIGH-IMPACT FIGURES FOR OE4")
    print("=" * 60)
    print()

    # Cargar y procesar datos
    print("Loading and processing data...")
    data = load_and_process_data()
    print()

    # Generar figuras
    print("Generating figures...")
    print("-" * 40)

    create_figure1_technology_landscape(data)
    create_figure2_methodological_gaps(data)
    create_figure3_outcomes_matrix(data)

    print("-" * 40)
    print()
    print("=" * 60)
    print("ALL FIGURES GENERATED SUCCESSFULLY")
    print("=" * 60)
    print(f"\nOutput directory: {OUTPUT_DIR}")
    print("\nFiles generated:")
    print("  - Figure1_Technology_Landscape.png/pdf/tiff")
    print("  - Figure2_Methodological_Gaps.png/pdf/tiff")
    print("  - Figure3_Outcomes_Matrix.png/pdf/tiff")
    print()
    print("Figure specifications:")
    print("  - Resolution: 300 DPI")
    print("  - Formats: PNG, PDF, TIFF")
    print("  - Font: Times New Roman (serif)")
    print("  - Color scheme: Professional blue/green palette")
    print("=" * 60)

if __name__ == "__main__":
    main()
