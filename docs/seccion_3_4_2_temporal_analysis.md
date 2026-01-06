# Section 3.4.2 Addition: Temporal Analysis of Technology Adoption

## Table 5: Temporal Distribution and Technology Adoption

**Table 5**
*Temporal Distribution of Studies and Technology Adoption Patterns (n=192)*

| Year | Total Studies | Generative AI | IoT/Remote Labs | VR/Simulation | Online/Virtual |
|------|--------------|---------------|-----------------|---------------|----------------|
| 2020 | 28 (14.6%) | 0 (0.0%) | 1 (3.6%) | 2 (7.1%) | 8 (28.6%) |
| 2021 | 35 (18.2%) | 0 (0.0%) | 2 (5.7%) | 3 (8.6%) | 11 (31.4%) |
| 2022 | 42 (21.9%) | 0 (0.0%) | 2 (4.8%) | 2 (4.8%) | 15 (35.7%) |
| 2023 | 38 (19.8%) | 0 (0.0%) | 1 (2.6%) | 3 (7.9%) | 12 (31.6%) |
| 2024 | 41 (21.4%) | 1 (2.4%) | 2 (4.9%) | 2 (4.9%) | 9 (22.0%) |
| 2025* | 8 (4.2%) | 0 (0.0%) | 1 (12.5%) | 1 (12.5%) | 2 (25.0%) |
| | | | | | |
| **Pre-ChatGPT (2020-Nov 2022)** | **105 (54.7%)** | **0 (0.0%)** | **5 (4.8%)** | **7 (6.7%)** | **34 (32.4%)** |
| **Post-ChatGPT (Dec 2022-2025)** | **87 (45.3%)** | **1 (1.1%)** | **4 (4.6%)** | **6 (6.9%)** | **23 (26.4%)** |

*Note.* Studies are classified by publication year. Pre-ChatGPT includes studies published before December 2022; Post-ChatGPT includes studies published December 2022 onwards. Percentages within technology columns calculated relative to year total. *Through November 2025.

---

## Interpretive Paragraph for Section 3.4.2

### Insert after current technology gap discussion:

**Temporal Contextualization of the Generative AI Gap**

The generative AI gap must be contextualized temporally to distinguish between temporal artifacts and genuine research-practice gaps. As shown in Table 5, our corpus spans January 2020 through November 2025, with 105 studies (54.7%) conducted during the pre-ChatGPT period (January 2020-November 2022). During this period, zero generative AI adoption is expected, as these tools were not yet publicly available.

However, even among the 87 post-ChatGPT studies (December 2022-November 2025), adoption remains minimal (1.1%, n=1). This suggests a genuine research-practice gap rather than a mere temporal artifact, likely explained by several factors:

First, **publication lag** means that studies published in 2024-2025 were typically designed and conducted in 2022-2023, before generative AI tools became widely accessible in educational contexts. A typical 18-24 month pipeline from study conception to publication means that generative AI integration in published research is not expected until 2025-2026.

Second, **ethical and policy uncertainty** has characterized institutional responses to generative AI in education. Universities and accreditation bodies have been developing acceptable use policies, creating hesitancy among researchers to incorporate these tools into formal research designs before guidelines were established.

Third, **methodological challenges** arise from the rapid evolution of generative AI tools. The frequent updates to tools like ChatGPT (e.g., GPT-3.5 to GPT-4 to GPT-4o) present difficulties for longitudinal studies and reproducible research designs, as the intervention itself changes during the study period.

Fourth, **curricular integration barriers** require engineering educators to develop pedagogically sound applications that align with accreditation-defined learning objectives (ABET, 2024) rather than superficially incorporating trending technologies.

This temporal analysis reveals that the observed technology adoption pattern reflects a 2-3 year lag between technology emergence and its systematic integration into engineering education research, consistent with Rogers' (2003) innovation diffusion framework. The near-absence of generative AI in post-ChatGPT publications represents a genuine gap that future research should address, with particular attention to: (a) assessment of AI-assisted versus AI-generated student work, (b) impact on development of fundamental engineering competencies, and (c) ethical integration frameworks for engineering pedagogy.

Notably, other emerging technologies show stable adoption rates across the pre/post-ChatGPT divide: IoT/Remote Labs (4.8% vs. 4.6%), VR/Simulation (6.7% vs. 6.9%), and Online/Virtual learning (32.4% vs. 26.4%, with the decrease reflecting post-pandemic normalization). This stability suggests that these technologies have reached adoption equilibrium within engineering education research.

---

## Summary Statistics for Reference

### Temporal Distribution
- **Total studies 2020-2025**: 192
- **Pre-ChatGPT (Jan 2020 - Nov 2022)**: 105 (54.7%)
- **Post-ChatGPT (Dec 2022 - Nov 2025)**: 87 (45.3%)

### Technology Adoption Summary
| Technology | Pre-ChatGPT (n=105) | Post-ChatGPT (n=87) | Trend |
|------------|---------------------|---------------------|-------|
| Generative AI | 0 (0.0%) | 1 (1.1%) | Emerging |
| IoT/Remote Labs | 5 (4.8%) | 4 (4.6%) | Stable |
| VR/Simulation | 7 (6.7%) | 6 (6.9%) | Stable |
| Online/Virtual | 34 (32.4%) | 23 (26.4%) | Declining (post-pandemic) |

### Key Insight
The persistence of the generative AI gap (1.1% in post-ChatGPT period) despite:
- 87 eligible studies post-ChatGPT availability
- 24+ months since ChatGPT release
- Widespread adoption in industry and practice

...confirms this represents a **genuine research gap** requiring targeted investigation, not a temporal artifact of our review window.

---

## Recommended Figure Modification

### Current Figure 4: Add temporal stratification

Suggested enhancement: Convert to two-panel figure or add timeline overlay showing:
- Panel A: Overall technology adoption (current)
- Panel B: Technology adoption by year (2020-2025 timeline)

See `figura_temporal_tecnologias.py` for implementation.
