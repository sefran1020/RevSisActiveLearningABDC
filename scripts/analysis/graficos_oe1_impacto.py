"""
Gráficos de Alto Impacto para OE1 - Revisión Sistemática
=========================================================
Genera visualizaciones individuales de calidad para publicación científica.
Estilo apropiado para revistas Q1/Q2 en educación e ingeniería.
"""

import csv
import re
import math
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

# Intentar importar librerías opcionales
try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False
    print("Seaborn no disponible, usando matplotlib puro")

try:
    import networkx as nx
    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False
    print("NetworkX no disponible, se omitirá gráfico de red")

try:
    import squarify
    HAS_SQUARIFY = True
except ImportError:
    HAS_SQUARIFY = False
    print("Squarify no disponible, se omitirá treemap")

# ============================================================================
# CONFIGURACIÓN
# ============================================================================
CSV_PATH = Path("datosOE1.csv")
OUTPUT_DIR = Path("output_oe1_graficos")

# Paleta de colores científica (colorblind-friendly)
COLORS = {
    'primary': '#2E86AB',      # Azul profesional
    'secondary': '#A23B72',    # Magenta
    'tertiary': '#F18F01',     # Naranja
    'quaternary': '#C73E1D',   # Rojo
    'quinary': '#3B1F2B',      # Púrpura oscuro
    'accent': '#44AF69',       # Verde
    'neutral': '#6C757D',      # Gris
    'light': '#E9ECEF',        # Gris claro
}

# Paleta extendida para múltiples categorías
PALETTE_EXTENDED = [
    '#2E86AB', '#A23B72', '#F18F01', '#44AF69', '#C73E1D',
    '#6A4C93', '#1982C4', '#8AC926', '#FF595E', '#FFCA3A',
    '#6C757D', '#495057', '#343A40', '#ADB5BD', '#DEE2E6'
]

# Configuración de estilo para publicación
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 10,
    'axes.titlesize': 12,
    'axes.labelsize': 11,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 14,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.8,
    'grid.alpha': 0.3,
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.1,
})

# ============================================================================
# CARGA DE DATOS (simplificada del script anterior)
# ============================================================================
MODALITY_CANONICAL = {
    r"project[- ]?based\s+learning.*": "Project-Based Learning",
    r"^pbl\b.*": "Project-Based Learning",
    r"problem[- ]?based\s+learning.*": "Problem-Based Learning",
    r"challenge[- ]?based\s+learning.*": "Challenge-Based Learning",
    r"^cbl\b.*": "Challenge-Based Learning",
    r"flipped\s+(class|classroom).*": "Flipped Classroom",
    r"case[- ]?(based|study).*": "Case-Based Learning",
    r"service[- ]?learning.*": "Service-Learning",
    r"design\s+thinking.*": "Design Thinking",
    r"^active\s+learning\b.*": "Active Learning",
    r"collaborative\s+learning.*": "Collaborative Learning",
    r"gamif(ication|icado).*": "Gamification",
    r"simulat(ion|or).*": "Simulation",
    r"web\s*quest.*": "WebQuest",
}

INSTRUMENT_CANONICAL = {
    r"^surveys?\b.*": "Survey",
    r"questionnaires?\b.*": "Questionnaire",
    r"likert[- ]?scale.*": "Likert Scale",
    r"pre[- ]?test.*": "Pre-test",
    r"post[- ]?test.*": "Post-test",
    r"^interviews?\b.*": "Interview",
    r"focus\s+groups?\b.*": "Focus Group",
    r"^observations?\b.*": "Observation",
    r"lms\s+(activity\s+)?logs?.*": "LMS Logs",
    r"learning\s+analytics.*": "Learning Analytics",
    r"^rubrics?\b.*": "Rubric",
    r"self[- ]?assessment.*": "Self-assessment",
    r"peer[- ]?assessment.*": "Peer Assessment",
    r"(project\s+)?reports?\b.*": "Project Report",
    r"presentations?\b.*": "Presentation",
}


def canonicalize(text: str, mapping: dict) -> str:
    text_lower = text.strip().lower()
    for pattern, canonical in mapping.items():
        if re.match(pattern, text_lower, re.IGNORECASE):
            return canonical
    return None  # Retornar None si no hay match


def extract_year(text: str) -> int:
    match = re.search(r'(\d{4})', text)
    return int(match.group(1)) if match else 0


def load_data() -> Tuple[List[dict], Counter, Counter, Counter, defaultdict, defaultdict]:
    """Carga datos y calcula estadísticas."""
    articles = []
    modality_freq = Counter()
    instrument_freq = Counter()
    modality_combos = Counter()
    mod_by_year = defaultdict(Counter)
    mod_inst_matrix = defaultdict(Counter)

    with open(CSV_PATH, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")

        for row in reader:
            # Author-Year
            author_year = ""
            for k in row.keys():
                if k and "author" in k.lower() and "year" in k.lower():
                    author_year = str(row.get(k, "")).strip()
                    break

            if not author_year:
                continue

            year = extract_year(author_year)

            # Modalidades
            raw_mod = row.get("esp.domain_specific_concepts.main_technology_or_intervention", "")
            raw_mod = re.sub(r"\(p\.?\s*\d+[^)]*\)", "", raw_mod)
            modalities = []
            for part in raw_mod.split(";"):
                part = part.strip().lower()
                if part and "not mentioned" not in part:
                    canonical = canonicalize(part, MODALITY_CANONICAL)
                    if canonical and canonical not in modalities:
                        modalities.append(canonical)

            # Instrumentos
            raw_inst = row.get("gen.detailed_methodology.data_collection_instruments", "")
            raw_inst = re.sub(r"\(p\.?\s*\d+[^)]*\)", "", raw_inst)
            instruments = []
            for part in raw_inst.split(";"):
                part = part.strip().lower()
                if part and "not mentioned" not in part:
                    canonical = canonicalize(part, INSTRUMENT_CANONICAL)
                    if canonical and canonical not in instruments:
                        instruments.append(canonical)

            # Conteos
            for mod in modalities:
                modality_freq[mod] += 1
                mod_by_year[year][mod] += 1
                for inst in instruments:
                    mod_inst_matrix[mod][inst] += 1

            for inst in instruments:
                instrument_freq[inst] += 1

            if len(modalities) >= 2:
                for a, b in combinations(sorted(modalities), 2):
                    modality_combos[(a, b)] += 1

            articles.append({
                'year': year,
                'modalities': modalities,
                'instruments': instruments
            })

    return articles, modality_freq, instrument_freq, modality_combos, mod_by_year, mod_inst_matrix


# ============================================================================
# GRÁFICO 1: LOLLIPOP CHART DE MODALIDADES
# ============================================================================
def create_lollipop_modalities(modality_freq: Counter, n_total: int, output_dir: Path):
    """Crea gráfico lollipop de frecuencia de modalidades."""

    top_mods = modality_freq.most_common(12)
    if not top_mods:
        return

    labels = [m for m, _ in top_mods]
    values = [c for _, c in top_mods]
    percentages = [c / n_total * 100 for c in values]

    fig, ax = plt.subplots(figsize=(8, 6))

    y_pos = np.arange(len(labels))

    # Líneas horizontales
    ax.hlines(y=y_pos, xmin=0, xmax=percentages, color=COLORS['primary'],
              alpha=0.7, linewidth=2)

    # Puntos
    ax.scatter(percentages, y_pos, color=COLORS['primary'], s=100, zorder=3)

    # Etiquetas de porcentaje
    for i, (pct, val) in enumerate(zip(percentages, values)):
        ax.annotate(f'{pct:.1f}% (n={val})',
                   xy=(pct + 0.8, i),
                   va='center', ha='left',
                   fontsize=9, color=COLORS['neutral'])

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.set_xlabel('Percentage of Studies (%)')
    ax.set_title('Frequency of Active Learning Modalities\n(n = ' + str(n_total) + ' studies)',
                 fontweight='bold', pad=15)

    ax.set_xlim(0, max(percentages) * 1.3)
    ax.invert_yaxis()

    # Grid sutil
    ax.xaxis.grid(True, linestyle='--', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    # Guardar en múltiples formatos
    fig.savefig(output_dir / 'fig1_modalities_lollipop.svg', format='svg')
    fig.savefig(output_dir / 'fig1_modalities_lollipop.pdf', format='pdf')
    fig.savefig(output_dir / 'fig1_modalities_lollipop.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 1: Lollipop chart de modalidades")


# ============================================================================
# GRÁFICO 2: HEATMAP MODALIDAD × INSTRUMENTO
# ============================================================================
def create_heatmap_mod_inst(mod_inst_matrix: defaultdict, modality_freq: Counter,
                            instrument_freq: Counter, output_dir: Path):
    """Crea heatmap de co-ocurrencia modalidad-instrumento."""

    top_mods = [m for m, _ in modality_freq.most_common(8)]
    top_insts = [i for i, _ in instrument_freq.most_common(10)]

    if not top_mods or not top_insts:
        return

    # Crear matriz
    matrix = np.zeros((len(top_mods), len(top_insts)))
    for i, mod in enumerate(top_mods):
        for j, inst in enumerate(top_insts):
            matrix[i, j] = mod_inst_matrix[mod].get(inst, 0)

    fig, ax = plt.subplots(figsize=(10, 6))

    # Colormap personalizado
    cmap = LinearSegmentedColormap.from_list('custom',
        ['#FFFFFF', '#E3F2FD', '#90CAF9', '#42A5F5', '#1976D2', '#0D47A1'])

    im = ax.imshow(matrix, cmap=cmap, aspect='auto')

    # Colorbar
    cbar = ax.figure.colorbar(im, ax=ax, shrink=0.8)
    cbar.ax.set_ylabel('Co-occurrence Count', rotation=-90, va="bottom", fontsize=10)

    # Etiquetas
    ax.set_xticks(np.arange(len(top_insts)))
    ax.set_yticks(np.arange(len(top_mods)))
    ax.set_xticklabels(top_insts, rotation=45, ha='right')
    ax.set_yticklabels(top_mods)

    # Anotaciones en celdas
    for i in range(len(top_mods)):
        for j in range(len(top_insts)):
            val = int(matrix[i, j])
            if val > 0:
                text_color = 'white' if val > matrix.max() * 0.6 else 'black'
                ax.text(j, i, str(val), ha='center', va='center',
                       color=text_color, fontsize=8, fontweight='bold')

    ax.set_title('Co-occurrence Matrix: Learning Modalities × Data Collection Instruments',
                 fontweight='bold', pad=15)
    ax.set_xlabel('Data Collection Instruments')
    ax.set_ylabel('Active Learning Modalities')

    plt.tight_layout()

    fig.savefig(output_dir / 'fig2_heatmap_mod_inst.svg', format='svg')
    fig.savefig(output_dir / 'fig2_heatmap_mod_inst.pdf', format='pdf')
    fig.savefig(output_dir / 'fig2_heatmap_mod_inst.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 2: Heatmap modalidad x instrumento")


# ============================================================================
# GRÁFICO 3: NETWORK DE COMBINACIONES
# ============================================================================
def create_network_combinations(modality_combos: Counter, modality_freq: Counter,
                                output_dir: Path):
    """Crea gráfico de red de combinaciones de modalidades."""

    if not HAS_NETWORKX:
        print("  [--] NetworkX no disponible, omitiendo gráfico de red")
        return

    if not modality_combos:
        return

    # Crear grafo
    G = nx.Graph()

    # Agregar nodos (modalidades principales)
    top_mods = [m for m, _ in modality_freq.most_common(10)]
    for mod in top_mods:
        G.add_node(mod, size=modality_freq[mod])

    # Agregar aristas (combinaciones)
    for (a, b), count in modality_combos.most_common(20):
        if a in top_mods and b in top_mods and count >= 1:
            G.add_edge(a, b, weight=count)

    if len(G.edges()) == 0:
        print("  [--] No hay combinaciones suficientes para el network graph")
        return

    fig, ax = plt.subplots(figsize=(10, 8))

    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

    # Tamaño de nodos proporcional a frecuencia
    node_sizes = [G.nodes[node]['size'] * 50 for node in G.nodes()]

    # Ancho de aristas proporcional a co-ocurrencia
    edge_weights = [G[u][v]['weight'] * 1.5 for u, v in G.edges()]

    # Dibujar aristas
    nx.draw_networkx_edges(G, pos, width=edge_weights, alpha=0.5,
                          edge_color=COLORS['neutral'], ax=ax)

    # Dibujar nodos
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                          node_color=COLORS['primary'], alpha=0.8, ax=ax)

    # Etiquetas
    labels = {node: node.replace(' ', '\n') for node in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold', ax=ax)

    # Leyenda de aristas
    for (u, v) in G.edges():
        weight = G[u][v]['weight']
        mid_x = (pos[u][0] + pos[v][0]) / 2
        mid_y = (pos[u][1] + pos[v][1]) / 2
        ax.annotate(str(weight), (mid_x, mid_y), fontsize=7,
                   ha='center', va='center', color=COLORS['tertiary'],
                   fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='white',
                            edgecolor='none', alpha=0.7))

    ax.set_title('Network of Modality Combinations\n(Node size = frequency, Edge width = co-occurrence)',
                 fontweight='bold', pad=15)
    ax.axis('off')

    plt.tight_layout()

    fig.savefig(output_dir / 'fig3_network_combinations.svg', format='svg')
    fig.savefig(output_dir / 'fig3_network_combinations.pdf', format='pdf')
    fig.savefig(output_dir / 'fig3_network_combinations.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 3: Network de combinaciones")


# ============================================================================
# GRÁFICO 4: TENDENCIA TEMPORAL
# ============================================================================
def create_temporal_trend(mod_by_year: defaultdict, modality_freq: Counter,
                         output_dir: Path):
    """Crea gráfico de tendencia temporal de modalidades principales."""

    # Obtener años válidos
    years = sorted([y for y in mod_by_year.keys() if 2020 <= y <= 2025])
    if len(years) < 2:
        print("  [--] Datos temporales insuficientes")
        return

    top_mods = [m for m, _ in modality_freq.most_common(5)]

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, mod in enumerate(top_mods):
        counts = [mod_by_year[y].get(mod, 0) for y in years]
        ax.plot(years, counts, marker='o', linewidth=2, markersize=8,
               label=mod, color=PALETTE_EXTENDED[i])

        # Anotar último valor
        if counts[-1] > 0:
            ax.annotate(f'{counts[-1]}',
                       xy=(years[-1], counts[-1]),
                       xytext=(5, 0), textcoords='offset points',
                       fontsize=8, va='center')

    ax.set_xlabel('Publication Year')
    ax.set_ylabel('Number of Studies')
    ax.set_title('Temporal Trends in Active Learning Modalities (2020-2025)',
                 fontweight='bold', pad=15)

    ax.set_xticks(years)
    ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=False)

    ax.yaxis.grid(True, linestyle='--', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    fig.savefig(output_dir / 'fig4_temporal_trend.svg', format='svg')
    fig.savefig(output_dir / 'fig4_temporal_trend.pdf', format='pdf')
    fig.savefig(output_dir / 'fig4_temporal_trend.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 4: Tendencia temporal")


# ============================================================================
# GRÁFICO 5: TREEMAP DE MODALIDADES
# ============================================================================
def create_treemap_modalities(modality_freq: Counter, output_dir: Path):
    """Crea treemap de distribución de modalidades."""

    if not HAS_SQUARIFY:
        print("  [--] Squarify no disponible, omitiendo treemap")
        return

    top_mods = modality_freq.most_common(12)
    if not top_mods:
        return

    labels = [f"{m}\n(n={c})" for m, c in top_mods]
    sizes = [c for _, c in top_mods]

    fig, ax = plt.subplots(figsize=(10, 7))

    colors = PALETTE_EXTENDED[:len(sizes)]

    squarify.plot(sizes=sizes, label=labels, color=colors, alpha=0.8, ax=ax,
                  text_kwargs={'fontsize': 9, 'fontweight': 'bold'})

    ax.set_title('Distribution of Active Learning Modalities\n(Area proportional to frequency)',
                 fontweight='bold', pad=15)
    ax.axis('off')

    plt.tight_layout()

    fig.savefig(output_dir / 'fig5_treemap_modalities.svg', format='svg')
    fig.savefig(output_dir / 'fig5_treemap_modalities.pdf', format='pdf')
    fig.savefig(output_dir / 'fig5_treemap_modalities.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 5: Treemap de modalidades")


# ============================================================================
# GRÁFICO 6: BARRAS APILADAS - INSTRUMENTOS POR MODALIDAD
# ============================================================================
def create_stacked_instruments(mod_inst_matrix: defaultdict, modality_freq: Counter,
                               instrument_freq: Counter, output_dir: Path):
    """Crea gráfico de barras apiladas: instrumentos por modalidad."""

    top_mods = [m for m, _ in modality_freq.most_common(6)]

    # Categorizar instrumentos
    categories = {
        'Self-report': ['Survey', 'Questionnaire', 'Likert Scale', 'Self-assessment'],
        'Performance': ['Pre-test', 'Post-test', 'Rubric'],
        'Process Data': ['LMS Logs', 'Learning Analytics'],
        'Qualitative': ['Interview', 'Focus Group', 'Observation'],
        'Artifacts': ['Project Report', 'Presentation', 'Peer Assessment']
    }

    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(top_mods))
    width = 0.6

    bottom = np.zeros(len(top_mods))

    cat_colors = [COLORS['primary'], COLORS['tertiary'], COLORS['accent'],
                  COLORS['secondary'], COLORS['neutral']]

    for idx, (cat_name, instruments) in enumerate(categories.items()):
        values = []
        for mod in top_mods:
            total = sum(mod_inst_matrix[mod].get(inst, 0) for inst in instruments)
            values.append(total)

        ax.bar(x, values, width, label=cat_name, bottom=bottom,
              color=cat_colors[idx], alpha=0.85)
        bottom += np.array(values)

    ax.set_ylabel('Number of Instrument Instances')
    ax.set_xlabel('Active Learning Modality')
    ax.set_title('Distribution of Instrument Categories by Modality',
                 fontweight='bold', pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels([m.replace(' ', '\n') for m in top_mods], fontsize=9)

    ax.legend(loc='upper right', frameon=True, title='Instrument Category')

    ax.yaxis.grid(True, linestyle='--', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    fig.savefig(output_dir / 'fig6_stacked_instruments.svg', format='svg')
    fig.savefig(output_dir / 'fig6_stacked_instruments.pdf', format='pdf')
    fig.savefig(output_dir / 'fig6_stacked_instruments.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 6: Barras apiladas de instrumentos")


# ============================================================================
# GRÁFICO 7: RADAR/SPIDER CHART - PERFIL DE MODALIDADES
# ============================================================================
def create_radar_profile(mod_inst_matrix: defaultdict, modality_freq: Counter,
                        instrument_freq: Counter, output_dir: Path):
    """Crea radar chart comparando perfil de instrumentos entre modalidades."""

    top_mods = [m for m, _ in modality_freq.most_common(4)]
    top_insts = [i for i, _ in instrument_freq.most_common(8)]

    if len(top_mods) < 2:
        return

    # Normalizar datos
    data = {}
    for mod in top_mods:
        total = sum(mod_inst_matrix[mod].values()) or 1
        data[mod] = [mod_inst_matrix[mod].get(inst, 0) / total * 100 for inst in top_insts]

    # Configuración del radar
    angles = np.linspace(0, 2 * np.pi, len(top_insts), endpoint=False).tolist()
    angles += angles[:1]  # Cerrar el polígono

    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))

    for idx, (mod, values) in enumerate(data.items()):
        values_closed = values + values[:1]
        ax.plot(angles, values_closed, 'o-', linewidth=2,
               label=mod, color=PALETTE_EXTENDED[idx])
        ax.fill(angles, values_closed, alpha=0.15, color=PALETTE_EXTENDED[idx])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([i.replace(' ', '\n') for i in top_insts], size=8)

    ax.set_title('Instrument Usage Profile by Modality\n(Percentage of total instruments)',
                 fontweight='bold', pad=20, size=12)

    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0), frameon=True)

    plt.tight_layout()

    fig.savefig(output_dir / 'fig7_radar_profile.svg', format='svg')
    fig.savefig(output_dir / 'fig7_radar_profile.pdf', format='pdf')
    fig.savefig(output_dir / 'fig7_radar_profile.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 7: Radar chart de perfiles")


# ============================================================================
# GRÁFICO 8: BUBBLE CHART - MODALIDAD vs INSTRUMENTOS vs FRECUENCIA
# ============================================================================
def create_bubble_chart(modality_freq: Counter, instrument_freq: Counter,
                       mod_inst_matrix: defaultdict, output_dir: Path):
    """Crea bubble chart multidimensional."""

    top_mods = [m for m, _ in modality_freq.most_common(8)]

    fig, ax = plt.subplots(figsize=(10, 7))

    x_vals = []
    y_vals = []
    sizes = []
    labels = []

    for mod in top_mods:
        freq = modality_freq[mod]
        n_instruments = len([i for i, c in mod_inst_matrix[mod].items() if c > 0])
        total_inst_uses = sum(mod_inst_matrix[mod].values())

        x_vals.append(freq)
        y_vals.append(n_instruments)
        sizes.append(total_inst_uses * 15)  # Escalar para visualización
        labels.append(mod)

    scatter = ax.scatter(x_vals, y_vals, s=sizes, c=range(len(top_mods)),
                        cmap='viridis', alpha=0.7, edgecolors='white', linewidth=2)

    # Etiquetas
    for i, label in enumerate(labels):
        ax.annotate(label.replace(' ', '\n'),
                   (x_vals[i], y_vals[i]),
                   xytext=(10, 5), textcoords='offset points',
                   fontsize=8, ha='left')

    ax.set_xlabel('Study Frequency (n)')
    ax.set_ylabel('Number of Distinct Instruments Used')
    ax.set_title('Modality Landscape: Frequency × Instrument Diversity\n(Bubble size = total instrument instances)',
                 fontweight='bold', pad=15)

    ax.xaxis.grid(True, linestyle='--', alpha=0.3)
    ax.yaxis.grid(True, linestyle='--', alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    fig.savefig(output_dir / 'fig8_bubble_landscape.svg', format='svg')
    fig.savefig(output_dir / 'fig8_bubble_landscape.pdf', format='pdf')
    fig.savefig(output_dir / 'fig8_bubble_landscape.png', format='png', dpi=300)
    plt.close(fig)

    print("  [OK] Figura 8: Bubble chart de landscape")


# ============================================================================
# MAIN
# ============================================================================
def main():
    print("=" * 70)
    print("GENERACIÓN DE GRÁFICOS DE ALTO IMPACTO - OE1")
    print("=" * 70)

    if not CSV_PATH.exists():
        print(f"Error: No se encontró {CSV_PATH}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n[1/2] Cargando datos...")
    articles, modality_freq, instrument_freq, modality_combos, mod_by_year, mod_inst_matrix = load_data()
    n_total = len(articles)
    print(f"      Artículos: {n_total}")
    print(f"      Modalidades únicas: {len(modality_freq)}")
    print(f"      Instrumentos únicos: {len(instrument_freq)}")

    print("\n[2/2] Generando gráficos...")

    # Generar todos los gráficos
    create_lollipop_modalities(modality_freq, n_total, OUTPUT_DIR)
    create_heatmap_mod_inst(mod_inst_matrix, modality_freq, instrument_freq, OUTPUT_DIR)
    create_network_combinations(modality_combos, modality_freq, OUTPUT_DIR)
    create_temporal_trend(mod_by_year, modality_freq, OUTPUT_DIR)
    create_treemap_modalities(modality_freq, OUTPUT_DIR)
    create_stacked_instruments(mod_inst_matrix, modality_freq, instrument_freq, OUTPUT_DIR)
    create_radar_profile(mod_inst_matrix, modality_freq, instrument_freq, OUTPUT_DIR)
    create_bubble_chart(modality_freq, instrument_freq, mod_inst_matrix, OUTPUT_DIR)

    print("\n" + "=" * 70)
    print("GRÁFICOS GENERADOS EN:", OUTPUT_DIR.absolute())
    print("=" * 70)
    print("\nFormatos disponibles: SVG (vectorial), PDF, PNG (300 DPI)")
    print("\nRecomendación para revistas:")
    print("  - Figuras principales: SVG o PDF")
    print("  - Material suplementario: PNG")
    print("=" * 70)


if __name__ == "__main__":
    main()
