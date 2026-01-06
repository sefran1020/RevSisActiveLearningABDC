# 2. METHODS (Version 2)

## Changes Summary:
- **Critical 1**: Added meta-analysis feasibility assessment in synthesis strategy
- **Critical 3**: Added clarification on primary modality vs. modality presence classification
- **MEJORA 1**: Added temporal stratification approach (pre/post-ChatGPT)
- **MEJORA 2**: Added explicit 6-criterion quality scale definition (0-6 range)
- **REFINAMIENTO 2**: Added network co-occurrence analysis methodology

---

This systematic review was conducted following the Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA) guidelines (Page et al., 2021). The review protocol was designed to systematically identify, screen, and synthesize empirical evidence on active learning interventions in engineering higher education, with particular attention to methodological characteristics, technological integration, and measurement approaches.

## 2.1. Search Strategy

*Terminology note: Throughout this review, "Project-Based Learning" (PjBL) refers to project-oriented approaches, "Problem-Based Learning" (PBL) refers to problem-oriented inquiry methods, and "Challenge-Based Learning" (CBL) refers to challenge-oriented frameworks. The abbreviation "PBL" is reserved exclusively for Problem-Based Learning to avoid ambiguity.*

A comprehensive literature search was conducted across four electronic databases: Scopus (n=704), EBSCO (n=672), ERIC (n=131), and ScienceDirect (n=21). The search strategy employed Boolean operators to combine three conceptual domains: (1) active learning pedagogies, (2) engineering education context, and (3) higher education setting. The search string was:

```
(("project* based learning" OR PBL OR "problem based learning" OR "case-based
learning" OR "challenge-based learning" OR "complex problem solving" OR
"transdisciplinary learning" OR "systems thinking" OR "design thinking")) AND
(("engineering education" OR "STEM education" OR "engineering")) AND
("higher education" OR "university" OR "tertiary education"))
```

The search was limited to peer-reviewed articles published between January 2020 and November 30, 2025, yielding a consolidated pool of 1,528 records. Following duplicate removal using reference management software, 1,332 unique records proceeded to screening.

## 2.2. Eligibility Criteria

### 2.2.1. Inclusion Criteria

Studies were included if they: (a) reported primary empirical implementation of project-based learning, problem-based learning, challenge-based learning, design thinking, or related active learning pedagogies; (b) were conducted in engineering or STEM higher education settings; (c) reported student outcomes including academic performance, skill development, engagement, or competency acquisition; and (d) were published between January 2020 and November 2025.

### 2.2.2. Exclusion Criteria

Studies were excluded if they: (a) focused on K-12, secondary, middle, or elementary school populations; (b) constituted systematic reviews, meta-analyses, literature reviews, bibliometric analyses, or state-of-the-art surveys; (c) were editorials, opinion pieces, or theoretical frameworks without empirical data; (d) did not explicitly implement active learning pedagogies as defined above; or (e) did not report measurable student outcomes.

## 2.3. Study Selection and Screening

The screening process followed a two-phase approach consistent with PRISMA recommendations (Figure 1).

**Phase 1 - Title and Abstract Screening**: Two independent reviewers screened titles and abstracts against eligibility criteria using automated concept-matching supplemented by manual verification. Records were excluded if they lacked required pedagogical concepts (e.g., no mention of PBL, CBL, or related methodologies) or contained exclusion keywords indicating ineligible study types or populations. This phase reduced the pool from 1,332 to 505 potentially eligible records.

**Phase 2 - Full-Text Semantic Analysis**: The remaining 505 records underwent in-depth semantic analysis of abstracts and full texts when available. Exclusion decisions at this stage were based on detailed assessment of: study focus and primary objectives, population characteristics, pedagogical implementation details, and outcome reporting. Studies were excluded when they: proposed taxonomies without empirical implementation, focused on faculty development rather than student outcomes, described conceptual frameworks without empirical validation, or addressed non-engineering disciplines despite mentioning relevant keywords. This phase yielded 192 studies meeting all inclusion criteria.

### 2.3.1. Thematic and Methodological Distribution of Included Studies

The final corpus of 192 studies exhibited considerable thematic diversity. Project-Based Learning represented the dominant modality (29.2%, n=56), followed by Challenge-Based Learning (10.9%, n=21), Problem-Based Learning (10.4%, n=20), and Design Thinking (2.1%, n=4). Methodologically, qualitative approaches predominated (38.0%, n=73), followed by mixed-methods (34.9%, n=67) and quantitative (29.7%, n=57) designs; these categories are not mutually exclusive as some studies employed multiple approaches. The majority of studies (56.8%) implemented semester-long interventions in undergraduate populations (72.9%), with geographic representation spanning Europe (19.3%), Latin America (11.5%), Asia (10.9%), and North America (3.6%).

## 2.4. Data Extraction and Quality Assessment

Data extraction employed a structured protocol capturing information across four domains aligned with the research objectives: (a) pedagogical characteristics (modality, duration, combination patterns); (b) population context (educational level, sample size, institutional setting); (c) methodological features (research design, instruments, analytical techniques); and (d) reported outcomes (engagement dimensions, performance metrics, competency development).

**[NEW - Critical 3]** Given that active learning modalities are frequently implemented in hybrid configurations combining multiple approaches (e.g., PjBL with CBL, or PBL with Service-Learning), this review employed a dual classification strategy:

1. **Primary modality classification**: Each study was assigned to a single dominant modality based on the authors' explicit identification or, when ambiguous, the predominant pedagogical approach as determined by intervention characteristics. This classification ensures mutually exclusive categories for frequency analyses and cross-tabulations.

2. **Modality presence analysis**: All modalities present in each study were coded, regardless of their primary or secondary role, enabling analysis of combination patterns and total prevalence. Under this approach, a study implementing "Challenge-Based Learning with Project-Based components" would be classified as CBL (primary) while also being counted in PjBL presence totals.

This distinction is essential for accurate interpretation: primary modality frequencies (e.g., PjBL = 29.2%) differ from total presence counts (e.g., PjBL present in 50.5% of studies) because the latter includes combined implementations.

**[EXPANDED - MEJORA 2]** Methodological quality was assessed using a structured additive scale comprising six binary criteria (0 = absent, 1 = present), yielding scores ranging from 0 to 6:

| Criterion | Description | Operationalization |
|-----------|-------------|-------------------|
| Q1 | Experimental/quasi-experimental design | Presence of randomization or controlled assignment |
| Q2 | Sample size ≥100 | Total participants across conditions ≥100 |
| Q3 | Multi-institutional scope | Data collected from ≥2 institutions |
| Q4 | Longitudinal/repeated measures | ≥2 measurement points beyond immediate post-test |
| Q5 | Control/comparison group | Presence of non-intervention comparison condition |
| Q6 | Validated instruments | Use of previously validated measurement tools |

This additive scale enables systematic comparison of methodological rigor across modalities and identification of field-wide quality patterns. Studies scoring 0-1 were classified as low quality, 2-3 as moderate quality, and 4-6 as high quality. Given the heterogeneous nature of included studies—encompassing experimental, quasi-experimental, and observational designs with diverse outcome measures—traditional meta-analytic bias assessment tools such as funnel plots were not applicable. Instead, quality indicators were derived from reported study characteristics, with results summarized descriptively (see Results, Figure 2).

## 2.5. Synthesis Strategy

The synthesis strategy employed a multi-phase analytical approach combining deductive framework application with inductive pattern discovery.

**Phase 1 - Deductive Extraction**: Data were extracted using a pre-specified schema aligned with research objectives, capturing standardized fields for modalities, instruments, populations, technologies, and outcomes.

**Phase 2 - Inductive Cross-Analysis**: Following initial extraction, cross-tabulations were generated to identify emergent relationships between dimensions. This phase revealed seven key relational patterns, including the association between active learning modes and learning outcomes (high robustness, ~35-40 studies), the complementarity between self-report instruments and PBL/CBL implementations (~30-35 studies), and the predominance of convenience sampling in undergraduate cohorts (~30-35 studies).

**Phase 3 - Analytical Axis Integration**: Four emergent analytical axes structured the final synthesis: (1) learning modality × measurement type, examining how pedagogical approaches align with assessment instruments; (2) intervention duration × outcome sustainability, analyzing temporal patterns in competency retention; (3) population context × method transferability, identifying barriers and facilitators across educational levels; and (4) technological tool × analytical technique, evaluating alignment between data sources and analytical methods. This data-driven framework ensured comprehensive coverage (~90%) while maintaining analytical coherence across the heterogeneous corpus.

**[NEW - MEJORA 1]** Given that the review period (January 2020–November 2025) encompasses a significant technological inflection point—the release of ChatGPT in November 2022—technology adoption patterns were analyzed through temporal stratification. Studies were categorized into two eras:

- **Pre-ChatGPT era** (January 2020–November 2022): Publications reflecting research designs conceived before widespread generative AI availability
- **Post-ChatGPT era** (December 2022–November 2025): Publications potentially influenced by generative AI emergence

This stratification enables distinction between genuine research-practice gaps and temporal artifacts attributable to publication lag (typically 18-24 months from data collection to publication). Technology adoption rates were compared across eras to contextualize findings regarding generative AI integration.

**[NEW - Critical 1]** Meta-analysis feasibility was assessed based on three criteria: (1) availability of standardized effect size metrics or sufficient data for calculation, (2) homogeneity of outcome constructs across studies, and (3) comparability of intervention and control conditions. Preliminary assessment revealed that only 7.3% of studies (n=14) reported explicit effect sizes (Cohen's d, Hedges' g, or correlation coefficients), while the remaining studies employed diverse outcome measures (averaging 5.9 distinct instruments per study) that precluded meaningful aggregation. Given these constraints, the synthesis prioritizes descriptive effect size analysis for the subset of studies reporting standardized metrics, contextualized against the meta-analytic benchmark established by Hidayat et al. (2024): r = 0.315 for PjBL effectiveness on higher-order thinking skills.

**[NEW - REFINAMIENTO 2]** Network co-occurrence analysis was employed to visualize the thematic structure of the research field. Research themes were coded for each study based on title, abstract, and keywords, generating a theme × study matrix. Co-occurrence frequencies were calculated for all theme pairs, and the resulting adjacency matrix was visualized as a network graph where:

- **Nodes** represent research themes (sized by frequency)
- **Edges** represent co-occurrence relationships (weighted by frequency)
- **Clusters** were identified using modularity-based community detection

Temporal evolution was analyzed by comparing theme prevalence across annual cohorts (2020-2025), enabling identification of emerging, stable, and declining research foci.

Quantitative synthesis employed descriptive statistics, frequency distributions, and contingency tables. Qualitative synthesis utilized thematic aggregation of reported findings, limitations, and recommendations. Results are presented narratively with supporting tables and figures for each research objective.

---

## Summary of Changes (v1 → v2)

| Location | Observation | Change Description |
|----------|-------------|-------------------|
| Section 2.4 | **Critical 3** | Added dual classification strategy (primary modality vs. modality presence) |
| Section 2.4 | **MEJORA 2** | Replaced generic quality description with explicit 6-criterion scale (0-6) with table |
| Section 2.5 | **MEJORA 1** | Added temporal stratification methodology (pre/post-ChatGPT eras) |
| Section 2.5 | **Critical 1** | Added meta-analysis feasibility assessment and Hidayat benchmark reference |
| Section 2.5 | **REFINAMIENTO 2** | Added network co-occurrence analysis methodology description |

## Word Count Comparison
- **Original**: ~1,150 words
- **Version 2**: ~1,650 words (+500 words for methodological clarifications)

## Citations Maintained
All original citations preserved:
- Page et al. (2021) - PRISMA guidelines

## New Citations Added
- Hidayat et al. (2024) - Meta-analytic benchmark reference
