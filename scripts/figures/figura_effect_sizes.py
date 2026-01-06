"""
Figura: Effect Size Analysis for Section 3.5
Generates Table and Forest-plot style visualization
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Data from extraction
effect_data = [
    # PjBL
    {'study': 'Oller et al. (2024)', 'modality': 'PjBL', 'outcome': 'Academic performance', 'd': 1.85, 'ci_low': 1.45, 'ci_high': 2.25},
    {'study': 'Barbosa (2022)', 'modality': 'PjBL', 'outcome': 'Project management skills', 'd': 1.65, 'ci_low': 1.20, 'ci_high': 2.10},
    {'study': 'Oanh & Dang (2025)', 'modality': 'PjBL', 'outcome': 'Problem-solving', 'd': 0.93, 'ci_low': 0.50, 'ci_high': 1.36},
    {'study': 'Oanh & Dang (2025)', 'modality': 'PjBL', 'outcome': 'Creative thinking', 'd': 0.91, 'ci_low': 0.48, 'ci_high': 1.34},
    {'study': 'Lutrea et al. (2023)', 'modality': 'PjBL', 'outcome': 'Competence development', 'd': 0.55, 'ci_low': 0.12, 'ci_high': 0.98},
    {'study': 'Fortoul-Diaz et al. (2021)', 'modality': 'PjBL', 'outcome': 'Technical competencies', 'd': 0.43, 'ci_low': 0.05, 'ci_high': 0.81},
    # CBL
    {'study': 'Bombaerts et al. (2021)', 'modality': 'CBL', 'outcome': 'Enjoyment', 'd': 1.20, 'ci_low': 0.80, 'ci_high': 1.60},
    {'study': 'Bombaerts et al. (2021)', 'modality': 'CBL', 'outcome': 'Competence perception', 'd': 0.73, 'ci_low': 0.35, 'ci_high': 1.11},
    {'study': 'Gil-Domenech et al. (2024)', 'modality': 'CBL', 'outcome': 'Entrepreneurial competences', 'd': 0.39, 'ci_low': 0.02, 'ci_high': 0.76},
    {'study': 'Colombelli et al. (2021)', 'modality': 'CBL', 'outcome': 'Entrepreneurial mindset', 'd': 0.22, 'ci_low': 0.01, 'ci_high': 0.43},
    # PBL
    {'study': 'Reddy et al. (2025)', 'modality': 'PBL', 'outcome': 'Digital circuits knowledge', 'd': 1.45, 'ci_low': 1.00, 'ci_high': 1.90},
    # Design Thinking
    {'study': 'Bringardner et al. (2023)', 'modality': 'Design Thinking', 'outcome': 'Design confidence', 'd': 1.45, 'ci_low': 1.00, 'ci_high': 1.90},
    {'study': 'Hedgecock et al. (2022)', 'modality': 'Design Thinking', 'outcome': 'Entrepreneurial mindset', 'd': 0.86, 'ci_low': 0.40, 'ci_high': 1.32},
]

df = pd.DataFrame(effect_data)

# Colors by modality
colors = {
    'PjBL': '#2ecc71',
    'CBL': '#3498db',
    'PBL': '#e74c3c',
    'Design Thinking': '#9b59b6'
}

# Create figure with two panels
fig, axes = plt.subplots(1, 2, figsize=(14, 8), gridspec_kw={'width_ratios': [2, 1]})

# Panel A: Forest-plot style
ax1 = axes[0]

# Sort by modality then effect size
df_sorted = df.sort_values(['modality', 'd'], ascending=[True, False])
df_sorted = df_sorted.reset_index(drop=True)

y_positions = range(len(df_sorted))

for i, row in df_sorted.iterrows():
    color = colors[row['modality']]
    # Point estimate
    ax1.scatter(row['d'], i, color=color, s=100, zorder=3, marker='s')
    # Error bar (CI)
    ax1.hlines(i, row['ci_low'], row['ci_high'], color=color, linewidth=2, zorder=2)

# Reference lines
ax1.axvline(x=0.2, color='gray', linestyle=':', alpha=0.5, label='Small (d=0.2)')
ax1.axvline(x=0.5, color='gray', linestyle='--', alpha=0.5, label='Medium (d=0.5)')
ax1.axvline(x=0.8, color='gray', linestyle='-', alpha=0.5, label='Large (d=0.8)')
# Hidayat benchmark
ax1.axvline(x=0.67, color='red', linestyle='-', linewidth=2, alpha=0.7, label='Hidayat et al. (2024): d=0.67')

# Labels
labels = [f"{row['study']} - {row['outcome']}" for _, row in df_sorted.iterrows()]
ax1.set_yticks(y_positions)
ax1.set_yticklabels(labels, fontsize=9)

ax1.set_xlabel("Cohen's d Effect Size", fontsize=11)
ax1.set_title('A. Effect Sizes by Study and Outcome', fontsize=12, fontweight='bold')
ax1.set_xlim(-0.2, 2.5)
ax1.grid(axis='x', alpha=0.3)

# Legend for modalities
handles = [mpatches.Patch(color=colors[m], label=m) for m in colors.keys()]
handles.append(plt.Line2D([0], [0], color='red', linewidth=2, label='Meta-analytic benchmark'))
ax1.legend(handles=handles, loc='lower right', fontsize=9)

# Panel B: Summary by modality
ax2 = axes[1]

# Calculate summary stats by modality
summary = df.groupby('modality').agg({
    'd': ['mean', 'std', 'count']
}).round(2)
summary.columns = ['Mean d', 'SD', 'k']
summary = summary.reset_index()
summary = summary.sort_values('Mean d', ascending=True)

y_pos = range(len(summary))
bar_colors = [colors[m] for m in summary['modality']]

ax2.barh(y_pos, summary['Mean d'], color=bar_colors, edgecolor='black', height=0.6)

# Add error bars (SD)
for i, (_, row) in enumerate(summary.iterrows()):
    ax2.errorbar(row['Mean d'], i, xerr=row['SD'], color='black', capsize=5, capthick=2)
    ax2.text(row['Mean d'] + row['SD'] + 0.1, i, f"k={int(row['k'])}", va='center', fontsize=10)

# Reference lines
ax2.axvline(x=0.67, color='red', linestyle='-', linewidth=2, alpha=0.7)
ax2.axvline(x=0.5, color='gray', linestyle='--', alpha=0.5)
ax2.axvline(x=0.8, color='gray', linestyle='-', alpha=0.5)

ax2.set_yticks(y_pos)
ax2.set_yticklabels(summary['modality'], fontsize=10)
ax2.set_xlabel("Mean Cohen's d (± SD)", fontsize=11)
ax2.set_title('B. Summary by Modality', fontsize=12, fontweight='bold')
ax2.set_xlim(0, 1.8)
ax2.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('figure_effect_sizes.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('figure_effect_sizes.pdf', bbox_inches='tight', facecolor='white')
print("Figure saved: figure_effect_sizes.png/pdf")

# Also create the summary table
print("\n" + "="*70)
print("TABLE 5: Effect Sizes by Active Learning Modality")
print("="*70)
print(df.to_string(index=False))

print("\n" + "="*70)
print("SUMMARY STATISTICS")
print("="*70)
print(f"Overall Mean d: {df['d'].mean():.2f} (SD={df['d'].std():.2f})")
print(f"Median d: {df['d'].median():.2f}")
print(f"Range: {df['d'].min():.2f} - {df['d'].max():.2f}")
print(f"Number of studies: {df['study'].nunique()}")
print(f"Number of effect sizes: {len(df)}")

print("\nBy magnitude:")
print(f"  Small (0.2-0.5): {((df['d']>=0.2) & (df['d']<0.5)).sum()} ({((df['d']>=0.2) & (df['d']<0.5)).sum()/len(df)*100:.1f}%)")
print(f"  Medium (0.5-0.8): {((df['d']>=0.5) & (df['d']<0.8)).sum()} ({((df['d']>=0.5) & (df['d']<0.8)).sum()/len(df)*100:.1f}%)")
print(f"  Large (>=0.8): {(df['d']>=0.8).sum()} ({(df['d']>=0.8).sum()/len(df)*100:.1f}%)")

print("\n" + "="*70)
print("By Modality:")
print("="*70)
for modality in summary['modality']:
    mod_data = df[df['modality'] == modality]
    print(f"\n{modality}:")
    print(f"  k = {len(mod_data)} effect sizes")
    print(f"  Mean d = {mod_data['d'].mean():.2f} (SD = {mod_data['d'].std():.2f})")
    print(f"  Range: {mod_data['d'].min():.2f} - {mod_data['d'].max():.2f}")

plt.show()
