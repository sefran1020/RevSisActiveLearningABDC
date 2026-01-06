# Active Learning in Engineering Education (2020-2025)

## Evidence Patterns, Structural Constraints, and Emerging Technological Gaps

[![Systematic Review](https://img.shields.io/badge/Type-Systematic%20Review-blue)]()
[![PRISMA](https://img.shields.io/badge/Guidelines-PRISMA%202020-green)]()
[![Studies](https://img.shields.io/badge/Studies%20Analyzed-192-orange)]()
[![Period](https://img.shields.io/badge/Period-2020--2025-yellow)]()

---

## Description

This repository contains all data, analysis scripts, figures, and supplementary materials for a comprehensive systematic review examining active learning interventions in engineering higher education. The review synthesizes evidence from **192 peer-reviewed studies** published between January 2020 and November 2025, providing the most current characterization of the field's methodological patterns, effectiveness evidence, and structural limitations.

### Why This Review?

The accelerated transformation of the contemporary workplace—driven by the Fourth Industrial Revolution and demands for global sustainability—has generated an imperative need to reconfigure educational paradigms in engineering education. Active learning methodologies have emerged as promising pedagogical responses, yet the evidence base remains characterized by what we conceptualize as **"informed fragmentation"**: substantial empirical knowledge exists but remains dispersed across epistemological, methodological, instrumental, and institutional dimensions.

This systematic review addresses a critical gap by:
- Providing an updated field map (2020-2025) following PRISMA 2020 guidelines
- Quantifying the disconnect between methodological aspirations and actual research practices
- Identifying structural barriers preventing cumulative evidence development
- Contextualizing findings against eight prior systematic reviews covering ~735 studies (2000-2025)

---

## Research Context

### The Problem

Traditional teaching methods based on passive transmission of information have proven insufficient for developing higher-order thinking skills required by 21st-century engineering professionals. While meta-analytic evidence demonstrates that active learning increases student performance by 0.47 standard deviations and reduces failure odds by 1.5 times compared to traditional methodologies (Freeman et al., 2014), the field continues to struggle with:

1. **Measurement heterogeneity**: 116 distinct instruments across 192 studies (mean = 5.9 per study)
2. **Design limitations**: 82.3% single-institution designs, 0% multi-institutional collaboration
3. **Temporal constraints**: Only 2.1% implement multi-year longitudinal designs despite 77.6% recommending them
4. **Technology lag**: <1% generative AI integration even in post-ChatGPT publications

### Theoretical Framework

The review is grounded in:
- **Social Constructivism**: Active learning approaches share fundamental principles including student-centeredness, authentic problematic situations, collaborative work, and continuous reflection
- **Situated Learning Theory** (Lave & Wenger, 1991): Genuine competencies emerge when learning occurs in authentic practice contexts
- **Learning Transfer Models** (Perkins & Salomon, 1992): Distinguishing near transfer (similar contexts) from far transfer (different contexts)
- **TPACK Framework**: Technological Pedagogical Content Knowledge for analyzing technology integration

---

## Research Objectives

### General Objective
Systematically analyze empirical evidence on active learning interventions in engineering higher education published between January 2020 and November 2025, identifying methodological patterns, learning outcomes, and directions for future research.

### Specific Objectives

| Objective | Focus | Key Data Files |
|-----------|-------|----------------|
| **OE1** | Characterize thematic and methodological distribution by pedagogical modality, population context, and research design | `datosOE1.csv` |
| **OE2** | Identify predominant measurement instruments and analytical techniques | `datosOe2.csv` |
| **OE3** | Examine relationships between active learning modalities and student engagement, performance, and competency development | `datosOe3.csv` |
| **OE4** | Determine methodological and thematic gaps characterizing existing literature | `datosOE4.csv` |
| **OE5** | Assess meta-analysis feasibility and provide descriptive effect size analysis | `effect_sizes_extraidos.csv` |

---

## Methodology

### PRISMA 2020 Protocol

The review followed Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA) guidelines with a two-phase screening approach:

```
Phase 1: Title & Abstract Screening
├── Automated concept-matching
├── Manual verification by two reviewers
└── Exclusion: No pedagogical concepts OR exclusion keywords

Phase 2: Full-Text Semantic Analysis
├── Study focus and objectives assessment
├── Population characteristics verification
├── Pedagogical implementation specificity
└── Empirical outcome reporting confirmation
```

### Search Strategy

**Databases searched:** Scopus, EBSCO, ERIC, ScienceDirect

**Search string:**
```
(("project* based learning" OR PBL OR "problem based learning" OR
"case-based learning" OR "challenge-based learning" OR "complex problem solving" OR
"transdisciplinary learning" OR "systems thinking" OR "design thinking"))
AND (("engineering education" OR "STEM education" OR "engineering"))
AND ("higher education" OR "university" OR "tertiary education"))
```

**Temporal scope:** January 2020 – November 2025

### Selection Flow

| Stage | Records |
|-------|---------|
| Initial search | 1,528 |
| Scopus | 704 |
| EBSCO | 672 |
| ERIC | 131 |
| ScienceDirect | 21 |
| After duplicate removal | 1,332 |
| Phase 1 screening | 505 |
| Phase 2 assessment | 418 |
| **Final included** | **192** |

### Exclusion Criteria
- K-12, secondary, middle, or elementary school populations
- Systematic reviews, meta-analyses, bibliometric analyses
- Editorials, opinion pieces, theoretical frameworks without empirical data
- No explicit active learning pedagogy implementation
- No measurable student outcomes reported

### Methodological Quality Assessment

A structured 0-6 scale was applied:

| Criterion | Description |
|-----------|-------------|
| Q1 | Experimental/quasi-experimental design |
| Q2 | Sample size ≥100 |
| Q3 | Multi-institutional scope |
| Q4 | Longitudinal/repeated measures |
| Q5 | Control/comparison group |
| Q6 | Validated instruments |

---

## Key Findings

### 1. The Longitudinal Paradox

A fundamental disconnect between aspiration and practice:

| Metric | Percentage |
|--------|------------|
| Studies recommending longitudinal research | 77.6% |
| Studies implementing multi-year designs | 2.1% |
| **Aspiration-to-implementation ratio** | **37:1** |

### 2. Modality Distribution

**Terminology:**
- **PjBL** = Project-Based Learning (project-oriented approaches)
- **PBL** = Problem-Based Learning (problem-oriented inquiry methods)
- **CBL** = Challenge-Based Learning (challenge-oriented frameworks)

| Modality | Primary Classification | Presence (including hybrids) |
|----------|----------------------|------------------------------|
| Project-Based Learning | 29.2% (n=56) | 50.5% (n=97) |
| Challenge-Based Learning | 10.9% (n=21) | 13.0% (n=25) |
| Problem-Based Learning | 10.4% (n=20) | 17.2% (n=33) |
| Design Thinking | 2.1% (n=4) | — |
| Active Learning (generic) | 2.6% (n=5) | — |

**Notable finding:** CBL doubled its research presence over the past decade (from 5.1% to 10.9%), showing distinctive alignment with sustainability themes and SDGs.

### 3. Methodological Quality

| Statistic | Value |
|-----------|-------|
| Mean score | 1.17 (SD = 1.12) |
| Median score | 1.0 |
| Studies scoring 0 | 38.5% |
| Studies scoring ≤1 | 60.9% |
| Maximum score achieved | 4 (of 6) |

**Critical gaps:**
- Multi-institutional designs: **0%**
- Longitudinal tracking: **2.6%**
- Validated instruments: **5.2%**

No significant quality differences across modalities (Kruskal-Wallis H = 1.78, p = 0.412), indicating **field-wide structural constraints** rather than modality-specific limitations.

### 4. Effect Size Analysis

**Meta-analytic benchmark** (Hidayat et al., 2024): r = 0.315, d ≈ 0.67

| Modality | k | Mean d | SD | Range |
|----------|---|--------|-----|-------|
| Project-Based Learning | 5 | 1.00 | 0.51 | 0.43–1.85 |
| Challenge-Based Learning | 4 | 0.50 | 0.30 | 0.22–1.20 |
| Problem-Based Learning | 1 | 1.45 | — | — |
| Design Thinking | 2 | 1.16 | 0.42 | 0.86–1.45 |

**Caution:** Descriptive mean (d = 0.90) shows 34% inflation compared to rigorous meta-analytic benchmark, attributable to pre-post design inflation, perception-based measurement bias, and publication bias.

### 5. Technology Integration Gap

| Technology | Adoption Rate |
|------------|---------------|
| Project-Based Learning | 50.5% |
| Online/Virtual Learning | 29.7% |
| Simulation Software | 6.8% |
| IoT & Remote Labs | 4.7% |
| **Generative AI/LLM** | **<1%** |

Even among 87 post-ChatGPT studies (Dec 2022–Nov 2025), GenAI adoption remains at 1.1%.

### 6. Population & Context

| Characteristic | Percentage |
|----------------|------------|
| Undergraduate focus | 72.9% |
| Graduate focus | 5.7% |
| Semester-long interventions | 56.8% |
| Single-institution designs | 82.3% |

**Geographic distribution:** Europe (19.3%), Latin America (11.5%), Asia (10.9%), North America (3.6%)

---

## Repository Structure

```
paraRepositorio/
│
├── README.md                          # This documentation file
│
├── data/
│   ├── raw/                           # Original unprocessed data
│   │   ├── ABDCscopus.csv             # Scopus search export (n=704)
│   │   ├── ABDCEBSCO.csv              # EBSCO search export (n=672)
│   │   ├── ABDCERIC.csv               # ERIC search export (n=131)
│   │   ├── ABDCSD.csv                 # ScienceDirect export (n=21)
│   │   ├── CONSOLIDADO.xlsx           # Consolidated screening database
│   │   ├── pdfsIncluidos.xlsx         # Final included studies list
│   │   └── articulosIntro.xlsx        # Articles for introduction
│   │
│   └── processed/                     # Analysis-ready datasets
│       ├── datosOE1.csv               # Objective 1: Modality characterization
│       ├── datosOe2.csv               # Objective 2: Duration & instruments
│       ├── datosOe3.csv               # Objective 3: Outcomes analysis
│       ├── datosOE4.csv               # Objective 4: Gap identification
│       ├── effect_sizes_extraidos.csv # Extracted effect sizes (n=14 studies)
│       ├── quality_scores_by_study.csv# Methodological quality scores
│       ├── modality_configurations.csv# Modality combination patterns
│       ├── theme_cooccurrence.csv     # Network analysis data
│       ├── temporal_technology_distribution.csv
│       ├── registro_evidencia.csv     # Evidence registry
│       └── [additional processed files]
│
├── scripts/
│   ├── analysis/                      # Statistical analysis scripts (Python)
│   │   ├── analisis_calidad_metodologica.py   # Quality assessment
│   │   ├── analisis_effect_size.py            # Effect size extraction
│   │   ├── analisis_temporal_tecnologias.py   # Technology trends
│   │   ├── analisis_modalidades_configuracion.py
│   │   ├── analisis_cruzado_discusion.py      # Cross-tabulation
│   │   ├── analisis_oe1_trazable.py           # OE1 traceable analysis
│   │   ├── analisis_oe3.py                    # OE3 analysis
│   │   ├── analisis_oe4_trazable.py           # OE4 traceable analysis
│   │   └── extraccion_effect_sizes.py
│   │
│   └── figures/                       # Figure generation scripts (Python)
│       ├── figura_prisma.py           # PRISMA flow diagram
│       ├── figura_calidad_metodologica.py     # Quality assessment figure
│       ├── figura_effect_sizes.py     # Effect size forest plot
│       ├── figura_network_temas.py    # Thematic network visualization
│       ├── figura_modality_configurations.py
│       ├── figura_temporal_tecnologias.py
│       ├── figura_riesgo_sesgo.py     # Risk of bias figure
│       ├── figuras_discusion.py       # Discussion figures
│       └── figuras_oe2_optimizadas.py
│
├── figures/
│   ├── main/                          # Manuscript figures (PDF + PNG)
│   │   ├── figura_1_prisma.[pdf|png]           # Fig 1: PRISMA flow
│   │   ├── figure_quality_enhanced.[pdf|png]   # Fig 2: Quality assessment
│   │   ├── figure_modality_configurations.[pdf|png]
│   │   ├── figure_effect_sizes.[pdf|png]       # Effect size comparison
│   │   ├── figure_temporal_technology.[pdf|png]
│   │   └── figure_13_network_themes.[pdf|png]  # Thematic network
│   │
│   └── supplementary/                 # Additional figures
│       ├── Fig_Discusion_1_Paradoja_Longitudinal.png
│       ├── Fig_Discusion_2_Perfiles_Modalidad.png
│       ├── Fig_Discusion_3_Matriz_Brechas.png
│       ├── Fig_Discusion_4_Paradoja_Autoconciencia.png
│       └── Fig_Discusion_5_Risk_of_Bias.png
│
├── manuscript/
│   ├── sections/                      # Individual sections (Markdown)
│   │   ├── abstract_section.md
│   │   ├── introduction_section.md
│   │   ├── methods_section.md
│   │   ├── discussion_section.md
│   │   ├── conclusions_section.md
│   │   ├── limitations_section.md
│   │   ├── future_research_section.md
│   │   └── [version drafts: *v2.md]
│   │
│   └── final/                         # Final manuscript versions
│       ├── articuoloRevV3b.pdf        # Current version (V3b)
│       ├── articuoloRevV1.pdf         # Version 1
│       └── articulov3.docx            # Editable version
│
├── supplementary/                     # Supplementary materials
│   └── fase01aV2Test/                 # Initial phase testing materials
│
└── docs/                              # Process documentation
    ├── criteriosInclusionFase1.txt    # Phase 1 inclusion criteria
    ├── criteriosExclusionFase1.txt    # Phase 1 exclusion criteria
    ├── criteriosInclusionFase2.txt    # Phase 2 inclusion criteria
    ├── criteriosExclusionFase2.txt    # Phase 2 exclusion criteria
    ├── logicaRev.txt                  # Review logic documentation
    ├── extraccion.txt                 # Data extraction protocol
    ├── resultados_oe1_revista.md      # OE1 results narrative
    ├── resultados_oe2_revista.md      # OE2 results narrative
    └── [additional documentation]
```

---

## External Resources

### Full-Text Articles

Due to copyright restrictions, full-text PDF articles are hosted externally on Google Drive:

| Resource | Link | Contents |
|----------|------|----------|
| **Review Articles** | [Google Drive](https://drive.google.com/drive/folders/1w-U70BpNJwpTSpWMyLDzL6xvGZO_F0_K?usp=sharing) | 192 studies analyzed in systematic review |
| **Discussion Articles** | [Google Drive](https://drive.google.com/drive/folders/1WdB0Hj65uxtEI_RhhAWdcLQD9A1C5bTs?usp=sharing) | Prior systematic reviews used for comparison |

---

## Figures Description

### Main Figures

| Figure | Description | File |
|--------|-------------|------|
| **Figure 1** | PRISMA 2020 flow diagram showing study selection process | `figura_1_prisma.pdf` |
| **Figure 2** | Methodological quality assessment: (A) Score distribution, (B) Quality by modality, (C) Criterion prevalence, (D) Summary statistics | `figure_quality_enhanced.pdf` |
| **Figure 3** | Co-occurrence matrix between modalities and instruments | `figure_modality_configurations.pdf` |
| **Figure 4** | Network of active learning modality combinations | — |
| **Figure 5** | Temporal trends in modality adoption 2020-2025 | — |
| **Figure 6** | Treemap: Proportional distribution of modalities | — |
| **Figure 7** | Research theme co-occurrence network with temporal heatmap | `figure_13_network_themes.pdf` |
| **Figure 8** | Duration category distribution | — |
| **Figure 9** | Sample size distribution by educational level | — |
| **Figure 10** | Geographic distribution of studies | — |
| **Figure 11** | Co-occurrence of methodological limitations | — |
| **Figure 12** | Educational level distribution by region | — |
| **Figure 13** | Technology integration in active learning | `figure_temporal_technology.pdf` |
| **Figure 14** | Measured outcomes: engagement and performance indicators | — |
| **Figure 15** | Methodological gaps radar chart | — |
| **Figure 16** | Methodological quality assessment detailed | `figure_quality_enhanced.pdf` |
| **Figure 17** | Effect size comparison by study and modality | `figure_effect_sizes.pdf` |

---

## Reproducibility

### Requirements

```
Python >= 3.8
pandas >= 1.3.0
numpy >= 1.20.0
matplotlib >= 3.4.0
seaborn >= 0.11.0
networkx >= 2.6.0
scipy >= 1.7.0
```

### Running Analyses

```bash
# Navigate to scripts directory
cd scripts/analysis

# Run quality assessment analysis
python analisis_calidad_metodologica.py

# Generate figures
cd ../figures
python figura_prisma.py
python figura_effect_sizes.py
```

### Data Processing Pipeline

```
1. Raw database exports (data/raw/*.csv)
        ↓
2. Consolidation & deduplication (CONSOLIDADO.xlsx)
        ↓
3. Phase 1 screening (criterios*.txt)
        ↓
4. Phase 2 full-text analysis
        ↓
5. Data extraction (registro_evidencia.csv)
        ↓
6. Objective-specific datasets (datosOE*.csv)
        ↓
7. Analysis scripts (scripts/analysis/*.py)
        ↓
8. Figures (figures/main/*.pdf)
```

---

## Comparison with Prior Reviews

| Review | Period | n | Key Finding | Alignment |
|--------|--------|---|-------------|-----------|
| Chen et al. (2021) | 2000-2019 | 108 | Course-level dominance (67.6%) | Confirmed |
| Boelt et al. (2022) | 2003-2021 | 28 | 100% self-report reliance | Confirmed |
| Sukackė et al. (2022) | 2016-2020 | 177 | CBL at 5.1% (emerging) | CBL now 10.9% |
| Deng & Liu (2023) | 2000-2022 | 87 | PBL as primary vehicle | Confirmed |
| Hidayat et al. (2024) | 2003-2023 | 16 | r=0.315, d≈0.67 | Benchmark adopted |
| Megawati (2024) | 2016-2023 | 24 | Professional development critical | Confirmed |
| Sundman et al. (2025) | 2000-2023 | 83 | Affect-oriented gap | Confirmed |
| **Current review** | **2020-2025** | **192** | **Longitudinal paradox quantified** | — |

---

## Implications

### For Researchers
- Prioritize multi-institutional designs
- Implement structured longitudinal assessments
- Use standardized HOTS measures
- Report primary vs. secondary modality classifications transparently
- Expect moderate effects (d ≈ 0.67), not transformative outcomes

### For Practitioners
- Semester-long PjBL offers most evidence-aligned starting point
- Cultural moderators require local adaptation
- Facilitation skills remain central driver of success
- CBL offers strategic alignment with sustainability challenges

### For Institutional Leaders
- Invest in longitudinal tracking infrastructure
- Create multi-year research incentives
- Develop faculty facilitation training programs
- Address <1% AI adoption through strategic frameworks

---

## Citation

If you use this data, code, or findings, please cite:

```bibtex
@article{author2025activelearning,
  title={Active Learning in Engineering Education (2020-2025):
         Evidence Patterns, Structural Constraints, and Emerging Technological Gaps},
  author={Segura-Altamirano, S Francisco, Bertila Hernández Fernández},
  journal={[Journal]},
  year={2025},
  doi={[DOI]}
}
```

---

## License

This repository is provided for academic and research purposes.

- **Code:** MIT License
- **Data:** CC BY 4.0 (derived from published studies, subject to original copyrights)
- **Manuscript:** All rights reserved

---

## Contact

For questions about this repository or the systematic review:

- **Email:** [sseguraal@ucvvirtual.edu.pe]
- **Issues:** Please open an issue in this repository

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2025-01 | Initial repository organization |

---

*Last updated: January 2025*
