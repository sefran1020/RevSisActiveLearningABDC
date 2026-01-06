"""
Network Graph de Combinaciones de Modalidades - OE1
====================================================
Genera gráfico de red de co-ocurrencias de modalidades de aprendizaje activo.
"""

import csv
from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

# Configuración
CSV_COMBOS = Path("output_oe1_narrativo/verificacion_combinaciones.csv")
CSV_MODS = Path("output_oe1_narrativo/verificacion_modalidades.csv")
OUTPUT_DIR = Path("output_oe1_graficos")

# Colores
COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'tertiary': '#F18F01',
    'accent': '#44AF69',
    'neutral': '#6C757D',
}

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 9,
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
})


def load_data():
    """Carga datos de combinaciones y frecuencias."""
    combos = []
    with open(CSV_COMBOS, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            combos.append({
                'a': row['modalidad_a'].strip(),
                'b': row['modalidad_b'].strip(),
                'freq': int(row['frecuencia'])
            })

    mod_freq = {}
    with open(CSV_MODS, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mod_freq[row['modalidad'].strip()] = int(row['frecuencia'])

    return combos, mod_freq


def normalize_name(name):
    """Normaliza nombres para visualización."""
    # Capitalizar
    name = name.title()
    # Abreviar nombres largos
    if len(name) > 25:
        words = name.split()
        if len(words) > 3:
            name = ' '.join(words[:3]) + '...'
    return name


def create_network_graph():
    """Crea el gráfico de red."""
    combos, mod_freq = load_data()

    # Crear grafo
    G = nx.Graph()

    # Obtener modalidades principales (top 15 por frecuencia)
    top_mods = sorted(mod_freq.items(), key=lambda x: x[1], reverse=True)[:15]
    top_mod_names = set(m for m, _ in top_mods)

    # Agregar nodos
    for mod, freq in top_mods:
        G.add_node(mod, size=freq)

    # Agregar aristas (todas las combinaciones que involucren modalidades principales)
    for combo in combos:
        a, b, freq = combo['a'], combo['b'], combo['freq']
        # Si al menos una está en top, agregar la otra también
        if a in top_mod_names or b in top_mod_names:
            if a not in G:
                G.add_node(a, size=mod_freq.get(a, 1))
            if b not in G:
                G.add_node(b, size=mod_freq.get(b, 1))
            G.add_edge(a, b, weight=freq)

    if len(G.edges()) == 0:
        print("No hay aristas para graficar")
        return

    print(f"Nodos: {len(G.nodes())}, Aristas: {len(G.edges())}")

    # Crear figura
    fig, ax = plt.subplots(figsize=(14, 11))

    # Layout - Kamada-Kawai para mejor distribución
    pos = nx.kamada_kawai_layout(G)

    # Tamaño de nodos proporcional a frecuencia
    node_sizes = [G.nodes[node].get('size', 1) * 80 for node in G.nodes()]

    # Colores de nodos según grado de conexión
    degrees = dict(G.degree())
    node_colors = [degrees[node] for node in G.nodes()]

    # Ancho de aristas proporcional a co-ocurrencia
    edge_weights = [G[u][v]['weight'] * 2 for u, v in G.edges()]

    # Dibujar aristas
    nx.draw_networkx_edges(G, pos, width=edge_weights, alpha=0.5,
                          edge_color=COLORS['neutral'], ax=ax)

    # Dibujar nodos
    nodes = nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                                   node_color=node_colors, cmap='Blues',
                                   alpha=0.85, ax=ax,
                                   edgecolors='white', linewidths=2)

    # Etiquetas con nombres normalizados
    labels = {}
    for node in G.nodes():
        name = normalize_name(node)
        # Dividir en líneas si es largo
        if len(name) > 15:
            words = name.split()
            mid = len(words) // 2
            name = ' '.join(words[:mid]) + '\n' + ' '.join(words[mid:])
        labels[node] = name

    nx.draw_networkx_labels(G, pos, labels, font_size=7, font_weight='bold', ax=ax)

    # Anotaciones de peso en aristas (solo para peso > 1)
    for (u, v) in G.edges():
        weight = G[u][v]['weight']
        if weight > 1:
            mid_x = (pos[u][0] + pos[v][0]) / 2
            mid_y = (pos[u][1] + pos[v][1]) / 2
            ax.annotate(str(weight), (mid_x, mid_y), fontsize=9,
                       ha='center', va='center', color=COLORS['tertiary'],
                       fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.2', facecolor='white',
                                edgecolor='none', alpha=0.8))

    # Título
    ax.set_title('Network of Active Learning Modality Combinations\n'
                 '(Node size = frequency | Edge width = co-occurrence count)',
                 fontweight='bold', fontsize=12, pad=20)

    ax.axis('off')

    # Colorbar
    sm = plt.cm.ScalarMappable(cmap='Blues',
                               norm=plt.Normalize(vmin=min(node_colors),
                                                  vmax=max(node_colors)))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, shrink=0.5, pad=0.02)
    cbar.set_label('Connection Degree', fontsize=10)

    plt.tight_layout()

    # Guardar
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_DIR / 'fig3_network_combinations.svg', format='svg')
    fig.savefig(OUTPUT_DIR / 'fig3_network_combinations.pdf', format='pdf')
    fig.savefig(OUTPUT_DIR / 'fig3_network_combinations.png', format='png', dpi=300)
    plt.close(fig)

    print(f"[OK] Network graph guardado en {OUTPUT_DIR}")


if __name__ == "__main__":
    print("Generando Network Graph de Combinaciones...")
    create_network_graph()
