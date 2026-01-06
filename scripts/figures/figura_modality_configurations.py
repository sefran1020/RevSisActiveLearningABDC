"""
Figure: Modality Configuration Patterns
Visualizes pure vs combined implementations for each modality
Addresses Critical 3 - Inconsistency in Categorization
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Data from Table 4 (user-provided values matching article)
modalities = ['PjBL', 'PBL', 'CBL', 'Design\nThinking', 'Flipped\nClassroom', 'Service-\nLearning']

# Pure implementations
pure = [56, 24, 28, 10, 8, 5]

# Combined implementations (total presence - pure)
combined = [41, 33, 14, 5, 4, 3]

# Total presence
total = [p + c for p, c in zip(pure, combined)]

# Colors
color_pure = '#2E86AB'      # Blue for pure
color_combined = '#F18F01'  # Orange for combined

# Create figure
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Panel A: Stacked bar chart
ax1 = axes[0]

x = np.arange(len(modalities))
width = 0.65

bars1 = ax1.bar(x, pure, width, label='Pure modality', color=color_pure, edgecolor='white')
bars2 = ax1.bar(x, combined, width, bottom=pure, label='Combined/Hybrid', color=color_combined, edgecolor='white')

# Add value labels
for i, (p, c) in enumerate(zip(pure, combined)):
    # Pure value
    if p > 5:
        ax1.text(i, p/2, str(p), ha='center', va='center', fontsize=10, color='white', fontweight='bold')
    # Combined value
    if c > 5:
        ax1.text(i, p + c/2, str(c), ha='center', va='center', fontsize=10, color='white', fontweight='bold')
    # Total on top
    ax1.text(i, p + c + 2, f'n={p+c}', ha='center', va='bottom', fontsize=9)

ax1.set_xticks(x)
ax1.set_xticklabels(modalities, fontsize=10)
ax1.set_ylabel('Number of Studies', fontsize=11)
ax1.set_title('A. Distribution of Modality Configurations', fontsize=12, fontweight='bold')
ax1.legend(loc='upper right', fontsize=10)
ax1.set_ylim(0, 115)
ax1.grid(axis='y', alpha=0.3, linestyle='--')

# Add reference line for total studies
ax1.axhline(y=192, color='gray', linestyle=':', alpha=0.5)
ax1.text(len(modalities)-0.5, 192, 'Total studies = 192', ha='right', va='bottom', fontsize=9, color='gray')

# Panel B: Percentage breakdown for main modalities
ax2 = axes[1]

main_modalities = ['PjBL\n(n=97)', 'PBL\n(n=57)', 'CBL\n(n=42)']
pure_pct = [56/97*100, 24/57*100, 28/42*100]
combined_pct = [41/97*100, 33/57*100, 14/42*100]

x2 = np.arange(len(main_modalities))
width2 = 0.5

bars3 = ax2.barh(x2, pure_pct, width2, label='Pure modality', color=color_pure)
bars4 = ax2.barh(x2, combined_pct, width2, left=pure_pct, label='Combined/Hybrid', color=color_combined)

# Add percentage labels
for i, (p, c) in enumerate(zip(pure_pct, combined_pct)):
    ax2.text(p/2, i, f'{p:.1f}%', ha='center', va='center', fontsize=11, color='white', fontweight='bold')
    ax2.text(p + c/2, i, f'{c:.1f}%', ha='center', va='center', fontsize=11, color='white', fontweight='bold')

ax2.set_yticks(x2)
ax2.set_yticklabels(main_modalities, fontsize=11)
ax2.set_xlabel('Percentage of Modality Presence', fontsize=11)
ax2.set_title('B. Composition of Modality Presence\n(Pure vs. Combined)', fontsize=12, fontweight='bold')
ax2.set_xlim(0, 100)
ax2.legend(loc='lower right', fontsize=10)
ax2.grid(axis='x', alpha=0.3, linestyle='--')

# Add annotation explaining the insight
ax2.annotate('PBL most often\ncombined (57.9%)',
             xy=(60, 1), xytext=(75, 0.3),
             fontsize=9, ha='center',
             arrowprops=dict(arrowstyle='->', color='gray', lw=1),
             bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.8))

plt.tight_layout()

# Add main title
fig.suptitle('Reconciling Modality Classification: Primary Modality vs. Modality Presence',
             fontsize=13, fontweight='bold', y=1.02)

plt.savefig('figure_modality_configurations.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('figure_modality_configurations.pdf', bbox_inches='tight', facecolor='white')
print("Figure saved: figure_modality_configurations.png/pdf")

# Print summary for verification
print("\n" + "="*70)
print("SUMMARY - Reconciling Table 1 and Figure 10")
print("="*70)
print("""
EXPLANATION OF APPARENT INCONSISTENCY:

Table 1 (Primary Modality Classification):
  - PjBL: n=56 (29.2%) - Studies with PjBL as SOLE modality
  - Each study counted once under its dominant approach

Figure 10 (Modality Presence):
  - PjBL: n=97 (50.5%) - ALL studies FEATURING PjBL
  - Includes pure + combined implementations
  - Studies with multiple modalities counted under each

RECONCILIATION:
  - Pure PjBL: 56 studies (29.2%)
  - Combined PjBL: 41 studies (21.3%)
  - Total PjBL presence: 97 studies (50.5%)

This is NOT an error - it reflects two valid analytical perspectives:
1. Exclusive classification for descriptive statistics (Table 1)
2. Inclusive counting for modality prevalence analysis (Figure 10)
""")

plt.show()
