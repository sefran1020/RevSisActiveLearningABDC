# Revisión de Consistencia de Resultados

## INCONSISTENCIAS IDENTIFICADAS

### 1. CONFLICTO DE NUMERACIÓN DE TABLAS

**Problema**: Dos archivos diferentes asignan el mismo número de tabla a contenidos distintos.

| Número | En `seccion_3_1_3_modality_clarification.md` | En `seccion_3_5_effect_size_analysis.md` | En `seccion_3_4_2_temporal_analysis.md` |
|--------|---------------------------------------------|------------------------------------------|----------------------------------------|
| Table 4 | Modality Configuration Patterns | Methodological Characteristics | — |
| Table 5 | — | Reported Effect Sizes | Temporal Distribution |

**Solución propuesta** - Nueva numeración:

| Tabla | Contenido | Sección |
|-------|-----------|---------|
| Table 1 | Active learning modality frequency | 3.1.1 (existente) |
| Table 2 | Modality-instrument co-occurrences | 3.1.2 (existente) |
| Table 3 | Duration categories | 3.2 (existente) |
| **Table 4** | **Modality Configuration Patterns (Critical 3)** | **3.1.3 (NUEVO)** |
| **Table 5** | **Temporal Distribution and Technology (MEJORA 1)** | **3.4.2 (NUEVO)** |
| **Table 6** | **Methodological Characteristics for Meta-analysis** | **3.5.1 (NUEVO)** |
| **Table 7** | **Reported Effect Sizes by Modality** | **3.5.2 (NUEVO)** |

---

### 2. INCONSISTENCIA CRÍTICA EN DATOS DE MODALIDADES

**Problema**: Los números en `seccion_3_1_3_modality_clarification.md` NO coinciden con el artículo original.

#### Datos del artículo original (articuoloRevV1.pdf):

**Sección 3.1.1 (página 11-12) - Clasificación primaria:**
- PjBL: 56 estudios (29.2%)
- CBL: 21 estudios (10.9%)
- PBL: 20 estudios (10.4%)
- Design Thinking: 4 estudios (2.1%)

**Sección 3.4.1 (página 24) - Presencia total:**
- PjBL: 97 estudios (50.5%)
- PBL: 33 estudios (17.2%)
- CBL: 25 estudios (13.0%)

#### Datos INCORRECTOS en seccion_3_1_3_modality_clarification.md:
- Pure CBL: 28 (14.6%) ← **INCORRECTO** (debería ser 21, 10.9%)
- Pure PBL: 24 (12.5%) ← **INCORRECTO** (debería ser 20, 10.4%)
- Total CBL presence: 42 (21.9%) ← **INCORRECTO** (debería ser 25, 13.0%)
- Total PBL presence: 57 (29.7%) ← **INCORRECTO** (debería ser 33, 17.2%)

**Solución**: Corregir Table 4 con datos correctos del artículo.

---

### 3. TABLA 4 CORREGIDA

```
**Table 4**
*Distribution of Active Learning Modality Configurations (n=192)*

| Configuration | n | % |
|--------------|---|---|
| **Project-Based Learning (PjBL)** | | |
| Primary PjBL (sole/dominant modality) | 56 | 29.2 |
| Total PjBL presence (including hybrids) | 97 | 50.5 |
| Combined implementations | 41 | 21.4 |
| | | |
| **Challenge-Based Learning (CBL)** | | |
| Primary CBL (sole/dominant modality) | 21 | 10.9 |
| Total CBL presence (including hybrids) | 25 | 13.0 |
| Combined implementations | 4 | 2.1 |
| | | |
| **Problem-Based Learning (PBL)** | | |
| Primary PBL (sole/dominant modality) | 20 | 10.4 |
| Total PBL presence (including hybrids) | 33 | 17.2 |
| Combined implementations | 13 | 6.8 |
| | | |
| **Other Modalities (Primary)** | | |
| Design Thinking | 4 | 2.1 |
| Active Learning (generic) | 5 | 2.6 |
| Case-Based Learning | 3 | 1.6 |
| Service-Learning | 3 | 1.6 |
| Flipped Classroom | 3 | 1.6 |

*Note.* Primary classification assigns each study to a single dominant modality.
Presence counts include all studies featuring the modality (primary + combined).
Combined = Presence - Primary.
```

---

### 4. VERIFICACIÓN DE FIGURAS

**Figuras existentes en el artículo (confirmadas):**

| Figura | Título | Página PDF | Estado |
|--------|--------|------------|--------|
| Figure 1 | PRISMA Flow Diagram | 8 | ✓ OK |
| Figure 2 | Methodological Quality Assessment | 10 | ⚠️ ACTUALIZAR (MEJORA 2) |
| Figure 3 | Co-occurrence matrix modalities-instruments | 13 | ✓ OK |
| Figure 4 | Temporal trends in modality adoption | 15 | ✓ OK |
| Figure 5 | Proportional distribution of modalities | 16 | ✓ OK |
| Figure 6 | Sample Size Distribution | 20 | ✓ OK |
| Figure 7 | Geographic Distribution of Studies | 21 | ✓ OK |
| Figure 8 | Co-occurrence of Methodological Limitations | 22 | ✓ OK |
| Figure 9 | Educational Level Distribution by Region | 23 | ✓ OK |
| Figure 10 | Technology Integration in Active Learning | 25 | ✓ OK |
| Figure 11 | Measured Outcomes in Active Learning Studies | 29 | ✓ OK |
| Figure 12 | Methodological Gaps in Active Learning Research | 30 | ✓ OK |

**Figuras NUEVAS a agregar:**

| Figura | Título | Sección | Fuente |
|--------|--------|---------|--------|
| **Figure 13** | Research Theme Co-occurrence Network | 3.1.4 | REFINAMIENTO 2 |

**Figura 2 - Actualización requerida (MEJORA 2):**
- Agregar panel con escala 0-6 explicada
- Incluir resultado Kruskal-Wallis (H=1.78, p=0.412)
- Script: `figura_calidad_metodologica.py`

---

### 5. VERIFICACIÓN DE ESTADÍSTICAS CLAVE

| Estadística | Valor en PDF | Valor en secciones nuevas | Estado |
|-------------|--------------|---------------------------|--------|
| Total estudios | 192 | 192 | ✓ OK |
| PjBL primaria | 56 (29.2%) | 56 (29.2%) | ✓ OK |
| PjBL presencia | 97 (50.5%) | 97 (50.5%) | ✓ OK |
| CBL primaria | 21 (10.9%) | 21 (10.9%) | ✓ CORREGIDO |
| CBL presencia | 25 (13.0%) | 25 (13.0%) | ✓ CORREGIDO |
| PBL primaria | 20 (10.4%) | 20 (10.4%) | ✓ CORREGIDO |
| PBL presencia | 33 (17.2%) | 33 (17.2%) | ✓ CORREGIDO |
| Instrumentos/estudio | 5.9 | 5.9 | ✓ OK |
| Estudios con ES explícito | No reportado | 14 (7.3%) | ✓ NUEVO |
| Benchmark Hidayat | r=0.315 | r=0.315, d≈0.67 | ✓ OK |
| Calidad mediana | No explícito | 1.0 | ✓ NUEVO |
| Kruskal-Wallis | No reportado | H=1.78, p=0.412 | ✓ NUEVO |

---

### 6. ESTRUCTURA DE SECCIONES PROPUESTA

**Sección 3. RESULTS (estructura actualizada)**

```
3. RESULTS

3.1. Characterization of Active Learning Modalities
    3.1.1. Modality Frequency (Table 1) [existente]
    3.1.2. Measurement Instruments (Figure 3) [existente]
    3.1.3. Modality Classification Clarification (Table 4) [NUEVO - Critical 3]
    3.1.4. Modality Combinations [existente, renumerado]
    3.1.5. Temporal Trends (Figure 4, 5) [existente, renumerado]
    3.1.6. Network Analysis of Research Themes (Figure 13) [NUEVO - REFINAMIENTO 2]

3.2. Categorization by Duration (Table 3) [existente]

3.3. Population Contexts (Figures 6-9) [existente]

3.4. Technological Tools and Analytical Techniques
    3.4.1. Technological Integration Patterns (Figure 10) [existente]
    3.4.2. Temporal Analysis of Technology Adoption (Table 5) [EXPANDIDO - MEJORA 1]
    3.4.3. The Generative AI Gap [existente, integrado con 3.4.2]
    3.4.4. Analytical Techniques [existente]
    3.4.5. Measured Outcomes (Figure 11) [existente]
    3.4.6. Methodological Gap Analysis (Figure 12) [existente]

3.5. Effect Size Analysis (Tables 6-7) [NUEVO - Critical 1]
    3.5.1. Meta-Analysis Feasibility Assessment
    3.5.2. Descriptive Effect Size Analysis
    3.5.3. Comparison with Meta-Analytic Benchmarks
```

---

## ACCIONES REQUERIDAS

### Alta Prioridad (Inconsistencias de datos):

1. ☑ **CORREGIDO** `seccion_3_1_3_modality_clarification.md` con datos correctos del PDF
   - CBL: 21 (10.9%) primaria, 25 (13.0%) presencia
   - PBL: 20 (10.4%) primaria, 33 (17.2%) presencia
   - Tabla de resumen actualizada con porcentajes correctos

2. ☑ **VERIFICADO** que todos los archivos v2 usen datos correctos
   - abstractv2.md: ✓ OK
   - methodologyv2.md: ✓ OK
   - discussionv2.md: ✓ OK

3. ☑ **RENUMERADO** tablas en todas las secciones nuevas
   - seccion_3_1_3: Table 4 (Modality Configuration) ✓
   - seccion_3_4_2: Table 5 (Temporal Distribution) ✓
   - seccion_3_5: Table 6 (Methodological Characteristics) ✓
   - seccion_3_5: Table 7 (Reported Effect Sizes) ✓

### Media Prioridad (Estructura):

4. ☐ **ACTUALIZAR** Figure 2 con script `figura_calidad_metodologica.py`
5. ☐ **INTEGRAR** Figure 13 (network analysis)
6. ☐ **REORGANIZAR** subsecciones de Results según estructura propuesta

### Baja Prioridad (Refinamiento):

7. ☐ **REVISAR** redacción para coherencia entre secciones
8. ☐ **VERIFICAR** referencias cruzadas entre tablas y figuras

---

## ESTADO DE CORRECCIONES (Actualizado)

| Archivo | Estado | Cambios Aplicados |
|---------|--------|-------------------|
| `seccion_3_1_3_modality_clarification.md` | ✅ CORREGIDO | Datos CBL/PBL actualizados, tabla resumen corregida |
| `seccion_3_5_effect_size_analysis.md` | ✅ RENUMERADO | Table 4→6, Table 5→7 |
| `seccion_3_4_2_temporal_analysis.md` | ✅ OK | Table 5 sin conflicto |
| `abstractv2.md` | ✅ VERIFICADO | Datos consistentes con PDF |
| `methodologyv2.md` | ✅ VERIFICADO | Datos consistentes con PDF |
| `discussionv2.md` | ✅ VERIFICADO | Datos consistentes con PDF |
