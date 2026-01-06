# Resumen de Integración de Observaciones del Revisor

## Archivos Creados/Actualizados

### Secciones Principales del Artículo (v2)

| Archivo | Sección | Palabras Original | Palabras v2 | Cambio |
|---------|---------|-------------------|-------------|--------|
| `abstractv2.md` | Abstract | ~290 | ~340 | +50 |
| `introv2.md` | 1. Introduction | ~1,450 | ~1,720 | +270 |
| `methodologyv2.md` | 2. Methods | ~1,150 | ~1,650 | +500 |
| `discussionv2.md` | 4. Discussion | ~2,400 | ~2,850 | +450 |
| `conclusiones_condensadas.md` | 5. Conclusions | ~2,000 | ~895 | -1,105 |

### Nuevas Subsecciones de Resultados

| Archivo | Sección | Contenido |
|---------|---------|-----------|
| `seccion_3_1_3_modality_clarification.md` | 3.1.3 | Clarificación modalidad primaria vs. presencia |
| `seccion_3_1_4_network_analysis.md` | 3.1.4 | Análisis de red de co-ocurrencia temática |
| `seccion_3_4_2_temporal_analysis.md` | 3.4.2 | Análisis temporal de adopción tecnológica |
| `seccion_3_5_effect_size_analysis.md` | 3.5 | Análisis de tamaños de efecto |
| `seccion_calidad_metodologica.md` | (Figure 2) | Escala de calidad metodológica |

### Scripts de Figuras

| Archivo | Figura | Descripción |
|---------|--------|-------------|
| `figura_temporal_tecnologias.py` | Figure X | Distribución temporal y tecnología |
| `figura_calidad_metodologica.py` | Figure 2 | Calidad metodológica (4 paneles) |
| `figura_network_temas.py` | Figure 13 | Red de co-ocurrencia temática |

---

## Matriz de Integración: Observaciones × Secciones

| Observación | Abstract | Intro | Methods | Results | Discussion | Conclusions |
|-------------|:--------:|:-----:|:-------:|:-------:|:----------:|:-----------:|
| **Critical 1** (Effect Size) | ✓ | ✓ | ✓ | ✓ (3.5) | ✓ | ✓ |
| **Critical 3** (Modality Classification) | ✓ | ✓ | ✓ | ✓ (3.1.3) | ✓ | — |
| **MEJORA 1** (Temporal Stratification) | — | ✓ | ✓ | ✓ (3.4.2) | ✓ | — |
| **MEJORA 2** (Quality Scale) | ✓ | ✓ | ✓ | ✓ (Fig 2) | ✓ | ✓ |
| **REFINAMIENTO 2** (Network Analysis) | — | ✓ | ✓ | ✓ (3.1.4) | ✓ | — |

---

## Detalle por Observación

### Critical 1: Análisis de Tamaño de Efecto

**Problema identificado**: El benchmark meta-analítico de Hidayat (r=0.315) se reportaba sin contexto interpretativo.

**Solución implementada**:
- Conversión a Cohen's d ≈ 0.67 (efecto "mediano")
- Análisis descriptivo de 14 estudios con ES explícitos (M = 0.90)
- Discusión de sesgo de publicación y diseños within-subjects
- Evaluación de factibilidad de meta-análisis (heterogeneidad: 5.9 instrumentos/estudio)

**Ubicaciones**:
- Abstract: Mención del benchmark y conversión
- Introduction: Nuevo objetivo (5) sobre factibilidad de meta-análisis
- Methods: Criterios de evaluación de factibilidad meta-analítica
- Results: Nueva sección 3.5 con análisis completo
- Discussion: Interpretación expandida en 4.3

---

### Critical 3: Clasificación de Modalidades

**Problema identificado**: No se distinguía entre clasificación primaria y presencia total.

**Solución implementada**:
- Definición de estrategia dual de clasificación
- Modalidad primaria: asignación exclusiva (PjBL = 29.2%)
- Presencia de modalidad: todas las implementaciones (PjBL = 50.5%)

**Ubicaciones**:
- Abstract: Mención de distinción
- Introduction: Párrafo explicativo sobre implementaciones híbridas
- Methods (2.4): Descripción de estrategia de clasificación dual
- Results (3.1.3): Nueva subsección con tabla comparativa
- Discussion (4.2): Interpretación de implicaciones

---

### MEJORA 1: Estratificación Temporal (Pre/Post-ChatGPT)

**Problema identificado**: Gap de IA generativa (<1%) sin análisis temporal.

**Solución implementada**:
- Definición de eras: Pre-ChatGPT (Ene 2020 - Nov 2022), Post-ChatGPT (Dic 2022 - Nov 2025)
- Análisis de distribución: 54.7% vs 45.3%
- Confirmación: gap genuino (1.1% en era post-GPT)
- Explicación de factores: publication lag, incertidumbre metodológica, ambigüedad ética

**Ubicaciones**:
- Introduction: Mención de estratificación temporal
- Methods (2.5): Descripción de metodología de estratificación
- Results (3.4.2): Tabla 5 y análisis completo
- Discussion (4.5): Interpretación expandida

---

### MEJORA 2: Escala de Calidad Metodológica

**Problema identificado**: Boxplots sin explicar escala ni diferencias entre modalidades.

**Solución implementada**:
- Escala aditiva de 6 criterios (0-6):
  1. Diseño experimental/cuasi-experimental
  2. Muestra ≥100
  3. Multi-institucional
  4. Longitudinal
  5. Grupo control
  6. Instrumentos validados
- Prueba Kruskal-Wallis: H = 1.78, p = 0.412 (NO significativo)
- Conclusión: desafíos de calidad son FIELD-WIDE

**Ubicaciones**:
- Abstract: Mención de hallazgo
- Introduction: Descripción de escala
- Methods (2.4): Tabla de criterios completa
- Results: Figura 2 mejorada
- Discussion (4.4): Interpretación
- Conclusions: Mención en hallazgos principales

---

### REFINAMIENTO 2: Análisis de Red de Co-ocurrencia

**Problema identificado**: Se necesitaba visualización de evolución temática.

**Solución implementada**:
- Red de 26 nodos temáticos, 199 edges
- 5 clusters identificados:
  1. Core Pedagogies (PjBL, PBL, CBL)
  2. COVID/Online Era
  3. Sustainability/SDGs
  4. Assessment/Outcomes
  5. Technology
- Análisis temporal: decline COVID, emerge Sustainability

**Ubicaciones**:
- Introduction: Referencia a alineación CBL-SDG
- Methods (2.5): Descripción de metodología de análisis de red
- Results (3.1.4): Nueva subsección con Figura 13
- Discussion (4.2): Interpretación de patrones temáticos

---

## Estadísticas Clave Actualizadas

| Métrica | Valor | Fuente |
|---------|-------|--------|
| Estudios incluidos | 192 | Corpus principal |
| Reviews comparados | 8 | Triangulación |
| Total estudios triangulación | ~735 | 2000-2025 |
| PjBL (primaria) | 29.2% | Critical 3 |
| PjBL (presencia) | 50.5% | Critical 3 |
| CBL (primaria) | 10.9% | — |
| Benchmark efecto (Hidayat) | r=0.315, d≈0.67 | Critical 1 |
| Efecto descriptivo (14 estudios) | d=0.90 | Critical 1 |
| Instrumentos por estudio | 5.9 | Critical 1 |
| Calidad mediana | 1.0 (0-6) | MEJORA 2 |
| Kruskal-Wallis H | 1.78 (p=0.412) | MEJORA 2 |
| Era Pre-ChatGPT | 54.7% | MEJORA 1 |
| Era Post-ChatGPT | 45.3% | MEJORA 1 |
| GenAI en Post-ChatGPT | 1.1% | MEJORA 1 |
| Clusters temáticos | 5 | REFINAMIENTO 2 |

---

## Próximos Pasos Sugeridos

1. **Verificar consistencia de figuras**: Asegurar que Figure 2, Figure 13 y nuevas figuras estén actualizadas
2. **Integrar subsecciones de Results**: Incorporar 3.1.3, 3.1.4, 3.4.2, 3.5 al documento principal
3. **Actualizar referencias**: Agregar Cohen (1988) si se usa la conversión d
4. **Revisar numeración de figuras**: Verificar secuencia tras agregar Figure 13
5. **Generar versión consolidada del artículo**: Combinar todos los v2 en documento final
