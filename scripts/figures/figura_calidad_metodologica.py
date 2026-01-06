"""
Figure: Methodological Quality Analysis
Enhanced visualization for MEJORA 2
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

# Load quality data
df = pd.read_csv('quality_scores_by_study.csv')

# Colors
colors = {
    'PjBL': '#2E86AB',
    'CBL': '#E63946',
    'PBL': '#2A9D8F',
    'Design Thinking': '#9B59B6',
    'Flipped': '#F18F01',
    'Other': '#6C757D'
}

# Create figure with 3 panels
fig = plt.figure(figsize=(16, 10))

# Panel A: Distribution of quality scores
ax1 = fig.add_subplot(2, 2, 1)

score_counts = df['quality_score'].value_counts().sort_index()
scores = list(range(7))
counts = [score_counts.get(s, 0) for s in scores]

bars = ax1.bar(scores, counts, color='#2E86AB', edgecolor='white', width=0.6)

# Add percentage labels
total = sum(counts)
for bar, count in zip(bars, counts):
    if count > 0:
        pct = count / total * 100
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                 f'{count}\n({pct:.1f}%)', ha='center', va='bottom', fontsize=9)

ax1.set_xlabel('Quality Score (0-6)', fontsize=11)
ax1.set_ylabel('Number of Studies', fontsize=11)
ax1.set_title('A. Distribution of Methodological Quality Scores', fontsize=12, fontweight='bold')
ax1.set_xticks(scores)
ax1.set_xlim(-0.5, 6.5)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# Add median line
median = df['quality_score'].median()
ax1.axvline(x=median, color='red', linestyle='--', linewidth=2, label=f'Median = {median:.1f}')
ax1.legend(loc='upper right')

# Panel B: Boxplot by modality
ax2 = fig.add_subplot(2, 2, 2)

modalities_order = ['PjBL', 'CBL', 'PBL', 'Design Thinking', 'Flipped', 'Other']
data_by_mod = [df[df['modality'] == mod]['quality_score'].values for mod in modalities_order]
n_by_mod = [len(d) for d in data_by_mod]

bp = ax2.boxplot(data_by_mod, patch_artist=True, widths=0.6)

# Color boxes
for patch, mod in zip(bp['boxes'], modalities_order):
    patch.set_facecolor(colors[mod])
    patch.set_alpha(0.7)

# Style elements
for element in ['whiskers', 'caps', 'medians']:
    plt.setp(bp[element], color='black', linewidth=1.5)
plt.setp(bp['fliers'], markerfacecolor='gray', marker='o', markersize=4)

# Labels with n
labels = [f'{mod}\n(n={n})' for mod, n in zip(modalities_order, n_by_mod)]
ax2.set_xticklabels(labels, fontsize=9)
ax2.set_ylabel('Quality Score (0-6)', fontsize=11)
ax2.set_title('B. Quality Scores by Modality\n(Kruskal-Wallis H = 1.78, p = 0.412, n.s.)', fontsize=12, fontweight='bold')
ax2.grid(axis='y', alpha=0.3, linestyle='--')
ax2.set_ylim(-0.5, 5)

# Add "n.s." annotation
ax2.annotate('No significant\ndifferences', xy=(2, 4), fontsize=10,
             ha='center', style='italic', color='gray',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.8))

# Panel C: Criterion prevalence heatmap
ax3 = fig.add_subplot(2, 2, 3)

criteria = ['Experimental\ndesign', 'Sample\n≥100', 'Multi-\ninstitutional',
            'Longitudinal', 'Control\ngroup', 'Validated\ninstruments']
criteria_cols = ['q1_experimental', 'q2_sample_100', 'q3_multi_inst',
                 'q4_longitudinal', 'q5_control', 'q6_validated']

# Calculate prevalence by modality
main_mods = ['PjBL', 'CBL', 'PBL']
heatmap_data = []
for mod in main_mods:
    mod_df = df[df['modality'] == mod]
    row = [mod_df[col].sum() / len(mod_df) * 100 for col in criteria_cols]
    heatmap_data.append(row)

heatmap_array = np.array(heatmap_data)

im = ax3.imshow(heatmap_array, cmap='YlOrRd', aspect='auto', vmin=0, vmax=60)

# Labels
ax3.set_xticks(range(len(criteria)))
ax3.set_xticklabels(criteria, fontsize=9)
ax3.set_yticks(range(len(main_mods)))
ax3.set_yticklabels(main_mods, fontsize=10)

# Add values
for i in range(len(main_mods)):
    for j in range(len(criteria)):
        val = heatmap_array[i, j]
        color = 'white' if val > 30 else 'black'
        ax3.text(j, i, f'{val:.0f}%', ha='center', va='center', fontsize=9, color=color)

ax3.set_title('C. Criterion Prevalence by Modality (%)', fontsize=12, fontweight='bold')
plt.colorbar(im, ax=ax3, label='Prevalence (%)', shrink=0.8)

# Panel D: Summary text
ax4 = fig.add_subplot(2, 2, 4)
ax4.axis('off')

summary_text = """
METHODOLOGICAL QUALITY SUMMARY

Overall Statistics (n=192):
• Mean score: 1.17 (SD = 1.12)
• Median score: 1.0
• Range: 0-4 (theoretical max: 6)
• 38.3% of studies scored 0

Key Gaps Identified:
• Multi-institutional studies: 0%
• Longitudinal designs: 2.6%
• Validated instruments: 5.2%

Statistical Analysis:
• Kruskal-Wallis H = 1.78, p = 0.412
• No significant differences across modalities
• Quality challenges are FIELD-WIDE

Implications:
Methodological limitations reflect structural
constraints common to educational research
rather than modality-specific issues. Future
research should prioritize:
1. Multi-institutional collaborations
2. Longitudinal tracking designs
3. Validated measurement instruments
"""

ax4.text(0.5, 0.5, summary_text, ha='center', va='center', fontsize=10,
         family='monospace', transform=ax4.transAxes,
         bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', alpha=0.9))
ax4.set_title('D. Summary and Implications', fontsize=12, fontweight='bold')

plt.tight_layout()

# Main title
fig.suptitle('Figure 2 (Enhanced): Methodological Quality Assessment',
             fontsize=14, fontweight='bold', y=1.02)

plt.savefig('figure_quality_enhanced.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('figure_quality_enhanced.pdf', bbox_inches='tight', facecolor='white')
print("Figure saved: figure_quality_enhanced.png/pdf")

# Print statistical summary
print("\n" + "="*70)
print("STATISTICAL SUMMARY")
print("="*70)
print(f"""
Kruskal-Wallis Test Results:
  H = 1.78
  p = 0.412
  Interpretation: NO significant differences between modalities

Quality by Modality:
  PjBL (n=64): Mdn = 1.0, IQR = 0.0-2.0
  CBL (n=24):  Mdn = 1.0, IQR = 0.0-2.25
  PBL (n=27):  Mdn = 1.0, IQR = 0.5-2.0

Key Finding:
The original observation of CBL having higher quality (Mdn ~2.0)
was NOT confirmed. All modalities show similar quality profiles,
indicating methodological challenges are FIELD-WIDE.
""")

plt.show()
