# Methodological Quality Assessment - MEJORA 2

## A. Quality Scale Definition (for Section 2.4 - Methodology)

### Insert in Section 2.4 (Quality Assessment):

**Methodological Quality Assessment Scale**

Methodological quality was assessed using a structured additive scale (range: 0-6) comprising six binary criteria reflecting key indicators of research rigor in educational intervention studies:

| Criterion | Score | Description |
|-----------|-------|-------------|
| Experimental design | +1 | Experimental or quasi-experimental design with controlled conditions |
| Sample size ≥100 | +1 | Participant sample of 100 or more students |
| Multi-institutional | +1 | Data collection across multiple universities or institutions |
| Longitudinal | +1 | Longitudinal design or repeated measures over time |
| Control group | +1 | Inclusion of control or comparison condition |
| Validated instruments | +1 | Use of psychometrically validated instruments with reported reliability |

This scale was adapted from established quality assessment frameworks in educational research (Hong et al., 2018; EPPI-Centre, 2007), with criteria selected for relevance to active learning intervention studies. Higher scores indicate greater methodological rigor, though the absence of specific criteria does not necessarily indicate poor quality, as some designs (e.g., exploratory qualitative studies) may intentionally prioritize other methodological considerations.

---

## B. Results Section Addition (Section 3.2 or new subsection)

### Methodological Quality Distribution

**Table X: Distribution of Methodological Quality Criteria (n=192)**

| Criterion | n | % |
|-----------|---|---|
| Experimental/quasi-experimental design | 87 | 45.1 |
| Sample size ≥100 | 67 | 34.7 |
| Multi-institutional | 0 | 0.0 |
| Longitudinal/repeated measures | 5 | 2.6 |
| Control/comparison group | 57 | 29.5 |
| Validated instruments | 10 | 5.2 |

Overall quality scores ranged from 0 to 4 (M = 1.17, SD = 1.12, Mdn = 1.0, IQR = 0-2). The distribution was right-skewed, with 38.3% of studies scoring 0 and only 1.0% achieving scores of 4 or higher. No studies achieved scores of 5 or 6.

**Quality Score Distribution:**
- Score 0: 74 studies (38.3%)
- Score 1: 43 studies (22.3%)
- Score 2: 47 studies (24.4%)
- Score 3: 27 studies (14.0%)
- Score 4: 2 studies (1.0%)
- Score 5-6: 0 studies (0.0%)

### Methodological Quality Across Modalities

**Table Y: Methodological Quality by Active Learning Modality**

| Modality | n | Mean | SD | Median | IQR |
|----------|---|------|-----|--------|-----|
| PjBL | 64 | 1.09 | 1.09 | 1.0 | 0.0-2.0 |
| CBL | 24 | 1.12 | 1.23 | 1.0 | 0.0-2.25 |
| PBL | 27 | 1.41 | 1.08 | 1.0 | 0.5-2.0 |
| Design Thinking | 6 | 1.33 | 0.82 | 1.5 | 1.0-2.0 |
| Flipped Classroom | 3 | 2.00 | 1.73 | 3.0 | 1.5-3.0 |
| Other | 69 | 1.12 | 1.13 | 1.0 | 0.0-2.0 |

A Kruskal-Wallis H-test comparing methodological quality across the three primary modalities (PjBL, CBL, PBL) revealed no statistically significant differences (H = 1.78, p = 0.412). While descriptive statistics suggested slightly higher mean quality for PBL studies (M = 1.41) compared to PjBL (M = 1.09) and CBL (M = 1.12), these differences did not reach statistical significance, and all three modalities exhibited identical median scores (Mdn = 1.0).

---

## C. Discussion Section Addition (Section 4.2)

### Insert in Section 4.2 (Methodological Considerations):

**Methodological Quality Patterns Across Modalities**

The absence of statistically significant differences in methodological quality across active learning modalities (Kruskal-Wallis H = 1.78, p = 0.412) suggests that methodological rigor—or its absence—is not systematically associated with particular pedagogical approaches. Rather, the generally low quality scores observed across all modalities (overall Mdn = 1.0 on a 0-6 scale) point to field-wide challenges in implementing rigorous evaluation designs for active learning interventions.

Several structural factors may explain this pattern:

1. **Contextual constraints**: Active learning implementations are typically embedded within existing curricula, limiting researchers' ability to randomize, include control groups, or extend study duration across multiple semesters.

2. **Resource limitations**: Multi-institutional designs and large sample sizes require coordination infrastructure and funding that may exceed resources available for pedagogical research.

3. **Disciplinary norms**: Engineering education research, as an emerging field, may still be developing norms around methodological expectations, with many practitioners lacking formal training in educational research methods.

4. **Publication incentives**: The emphasis on innovation and practical application in engineering education venues may not sufficiently reward methodological rigor.

The finding that only 2.6% of studies employed longitudinal designs and 0% utilized multi-institutional samples represents a critical gap. Active learning interventions are hypothesized to produce cumulative benefits over time (Prince, 2004), yet the absence of longitudinal tracking precludes evaluation of sustained impact on student development. Future research should prioritize:

- Consortium-based data collection to enable multi-institutional comparisons
- Longitudinal tracking through capstone courses or post-graduation surveys
- Investment in validated, cross-culturally comparable instruments
- Pre-registration of study protocols to reduce selective reporting

---

## D. Figure Enhancement

### Enhanced Figure 2 Components:

**Panel A**: Bar chart showing distribution of quality scores (0-6)
**Panel B**: Boxplot of quality scores by modality with statistical annotation
**Panel C**: Heatmap showing criterion prevalence by modality

See `figura_calidad_metodologica.py` for implementation.

---

## Summary for Reviewers

**Response to MEJORA 2:**

1. **Scale explicitly defined**: Six-criterion additive scale (0-6) with clear operationalization in Section 2.4

2. **Statistical test performed**: Kruskal-Wallis H = 1.78, p = 0.412
   - **Result**: No significant differences between modalities
   - All main modalities (PjBL, CBL, PBL) have Mdn = 1.0

3. **Discussion integration**: Field-wide quality challenges highlighted, with structural explanations and recommendations for future research

**Key finding (corrected)**: The original observation of CBL having higher quality (Mdn ~2.0) was not confirmed by systematic scoring. All modalities show similar quality profiles, suggesting methodological challenges are **field-wide** rather than modality-specific.
