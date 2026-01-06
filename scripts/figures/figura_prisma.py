import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(12, 14))
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# Colors
box_id = '#E3F2FD'      # Light blue - Identification
box_screen = '#FFF3E0'  # Light orange - Screening
box_elig = '#E8F5E9'    # Light green - Eligibility
box_incl = '#F3E5F5'    # Light purple - Included
box_excl = '#FFEBEE'    # Light red - Excluded
border_color = '#37474F'

def draw_box(x, y, w, h, text, color, fontsize=9, bold=False):
    rect = mpatches.FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.5",
                                    facecolor=color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    weight = 'bold' if bold else 'normal'
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=fontsize,
            fontweight=weight, wrap=True)

def draw_arrow(x1, y1, x2, y2, color='#37474F'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=1.5))

# Phase labels on left side
ax.text(2, 88, 'IDENTIFICATION', fontsize=11, fontweight='bold', rotation=90, va='center', color='#1565C0')
ax.text(2, 62, 'SCREENING', fontsize=11, fontweight='bold', rotation=90, va='center', color='#E65100')
ax.text(2, 35, 'ELIGIBILITY', fontsize=11, fontweight='bold', rotation=90, va='center', color='#2E7D32')
ax.text(2, 12, 'INCLUDED', fontsize=11, fontweight='bold', rotation=90, va='center', color='#6A1B9A')

# === IDENTIFICATION ===
# Database boxes
draw_box(8, 88, 18, 8, 'Scopus\n(n=704)', box_id, fontsize=9)
draw_box(28, 88, 18, 8, 'EBSCO\n(n=672)', box_id, fontsize=9)
draw_box(48, 88, 18, 8, 'ERIC\n(n=131)', box_id, fontsize=9)
draw_box(68, 88, 18, 8, 'ScienceDirect\n(n=21)', box_id, fontsize=9)

# Arrows from databases to consolidated
draw_arrow(17, 88, 42, 82)
draw_arrow(37, 88, 42, 82)
draw_arrow(57, 88, 48, 82)
draw_arrow(77, 88, 48, 82)

# Consolidated records
draw_box(30, 74, 30, 8, 'Records identified\n(n=1,528)', box_id, fontsize=10, bold=True)

# Arrow to duplicates
draw_arrow(45, 74, 45, 70)

# Duplicates removed (to the right)
draw_box(65, 68, 25, 6, 'Duplicates removed\n(n=196)', box_excl, fontsize=9)
draw_arrow(60, 70, 65, 71)

# Records after duplicates
draw_box(30, 60, 30, 8, 'Records after duplicates\n(n=1,332)', box_screen, fontsize=10, bold=True)
draw_arrow(45, 68, 45, 68)

# === SCREENING - Phase 1 ===
draw_arrow(45, 60, 45, 56)

draw_box(30, 48, 30, 8, 'Phase 1: Title & Abstract\nScreening\n(n=1,332)', box_screen, fontsize=9)

# Excluded Phase 1
draw_box(65, 48, 28, 8, 'Records excluded\n(n=827)\n- No AL pedagogy keywords\n- Ineligible study type', box_excl, fontsize=8)
draw_arrow(60, 52, 65, 52)

# === ELIGIBILITY - Phase 2 ===
draw_arrow(45, 48, 45, 44)

draw_box(30, 34, 30, 10, 'Phase 2: Full-text\nSemantic Analysis\n(n=505)', box_elig, fontsize=9)

# Excluded Phase 2
draw_box(65, 32, 28, 12, 'Records excluded\n(n=313)\n- Taxonomy without data\n- Faculty development focus\n- Framework without validation\n- Non-engineering discipline', box_excl, fontsize=8)
draw_arrow(60, 39, 65, 39)

# === INCLUDED ===
draw_arrow(45, 34, 45, 28)

draw_box(25, 16, 40, 12, 'Studies included in\nsystematic review\n(n=192)', box_incl, fontsize=11, bold=True)

# Distribution breakdown
draw_box(25, 4, 40, 10, 'Distribution:\nPBL (31.2%) | Problem-BL (16.1%)\nCBL (10.9%) | Design Thinking (3.1%)\nOther modalities (38.7%)', box_incl, fontsize=8)
draw_arrow(45, 16, 45, 14)

# Title
ax.text(50, 98, 'Figure 1. PRISMA Flow Diagram', fontsize=14, fontweight='bold',
        ha='center', va='center')
ax.text(50, 95.5, 'Study Selection Process (January 2020 - November 2025)', fontsize=10,
        ha='center', va='center', style='italic')

plt.tight_layout()
plt.savefig('G:/ABDCRevSis/desarrolloNov25/analisisCruzado/figura_1_prisma.png',
            dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
plt.savefig('G:/ABDCRevSis/desarrolloNov25/analisisCruzado/figura_1_prisma.pdf',
            bbox_inches='tight', facecolor='white', edgecolor='none')
print("PRISMA diagram saved: figura_1_prisma.png and figura_1_prisma.pdf")
plt.show()
