# Sistema de Consolidación de Ejemplos Few-Shot

## 🎯 Resumen Ejecutivo

Sistema generalizable que **elimina redundancia** en ejemplos few-shot para revisiones sistemáticas, optimizando el uso de tokens del LLM sin perder cobertura de patrones.

**Beneficios:**
- ✅ Reduce 12 ejemplos → 8 ejemplos (típicamente)
- ✅ Elimina redundancia automáticamente (similitud >85%)
- ✅ Mantiene diversidad de patrones (INCLUDE/EXCLUDE/borderline)
- ✅ Supervisión humana interactiva
- ✅ Ahorro de costos (menos tokens en cada screening)

---

## 🚀 Quick Start

### Instalación

```bash
cd G:\RevSisOrd\fase01aV2Test
pip install requests numpy python-dotenv
```

### Configurar API Key

Editar `.env`:
```bash
OPENROUTER_API_KEY=sk-or-v1-...
```

### Uso Básico (3 pasos)

```bash
# 1. Consolidar ejemplos (interactivo)
python consolidate_few_shot_examples.py --interactive

# 2. Generar criterios con ejemplos consolidados
python prompt_generator_criterios_v2.py --use-consolidated

# 3. Revisar resultado
# Ver: archivosIniciales/few_shot_examples_consolidated.txt
# Ver: configuracion/generated_screening_criteria.json
```

---

## 📊 Ejemplo de Resultado

### Antes de Consolidación

```
Archivo: few_shot_examples.txt
Total: 12 ejemplos

INCLUDE: 4 ejemplos
  - Example 1: Multi-frequency Yagi antenna
  - Example 2: X-band superstrate antenna    ← REDUNDANTE con 4
  - Example 3: Pixel patch array
  - Example 4: Dual S/X shared-aperture antenna

EXCLUDE: 6 ejemplos
  - Example 5: Deployable dipole array       ← REDUNDANTE con 9, 10
  - Example 6: 3D-printed antenna
  - Example 7: Review paper
  - Example 8: 5G/CubeSat review             ← REDUNDANTE con 7
  - Example 9: Stretchable reflectarray
  - Example 10: Miura-ori reflectarray       ← REDUNDANTE con 9

BORDERLINE: 2 ejemplos
  - Example 11: Rectenna energy harvesting
  - Example 12: Solar panel slots

PROBLEMAS DETECTADOS:
⚠️ 4 ejemplos de enfoque mecánico (Examples 5, 6, 9, 10)
⚠️ 2 ejemplos de review (Examples 7, 8)
⚠️ Falta diversidad en patrones de exclusión
```

### Después de Consolidación

```
Archivo: few_shot_examples_consolidated.txt
Total: 8 ejemplos (-33% reducción)

INCLUDE: 3 ejemplos
  ✓ Example 1: Multi-frequency Yagi antenna
  ✓ Example 3: Pixel patch array
  ✓ Example 4: Dual S/X shared-aperture antenna
  ✗ Example 2: ELIMINADO (redundante con 4)

EXCLUDE: 5 ejemplos
  ✓ Example 6: 3D-printed antenna (representa manufacturing focus)
  ✓ Example 7: Review paper (representa secondary studies)
  ✓ Example 9: Stretchable reflectarray (representa mechanical focus)
  ✓ Example 11: Rectenna energy harvesting (borderline)
  ✓ Example 12: Solar panel slots (borderline)
  ✗ Example 5: ELIMINADO (redundante con 9)
  ✗ Example 8: ELIMINADO (redundante con 7)
  ✗ Example 10: ELIMINADO (redundante con 9)

MEJORAS:
✅ Diversidad de patrones mantenida
✅ Balance INCLUDE/EXCLUDE: 3/5
✅ Casos borderline presentes: 2
✅ Sin pérdida de información crítica
```

---

## 📁 Archivos Generados

```
archivosIniciales/
  ├── few_shot_examples.txt              (original, 12 ejemplos)
  ├── few_shot_examples_consolidated.txt (consolidado, 8 ejemplos) ← NUEVO
  └── few_shot_examples_consolidated_report.json                   ← NUEVO

configuracion/
  └── generated_screening_criteria.json  (con 8 ejemplos consolidados)

# Archivos de referencia
last_generated_prompt.txt               (prompt enviado al LLM)
last_llm_response.txt                   (respuesta del LLM)
```

---

## 🔍 Reporte de Consolidación

El archivo `few_shot_examples_consolidated_report.json` contiene:

```json
{
  "timestamp": "2025-11-12T...",
  "original_count": 12,
  "consolidated_count": 8,
  "removed_count": 4,
  "removed_ids": ["2", "5", "8", "10"],

  "clusters": [
    {
      "pattern": "mechanical_focus",
      "avg_similarity": 0.89,
      "examples": ["5", "9", "10"],
      "kept": ["9"],
      "removed": ["5", "10"]
    }
  ],

  "coverage": {
    "by_decision": {"INCLUDE": 3, "EXCLUDE": 5},
    "by_pattern": {
      "mechanical_focus": 1,
      "secondary_study": 1,
      "manufacturing_focus": 1,
      "application_mismatch": 1,
      "integration_focus": 1
    }
  },

  "gaps": []
}
```

---

## 💡 Opciones Avanzadas

### Consolidación con umbral personalizado

```bash
# Más agresivo (consolida más)
python consolidate_few_shot_examples.py \
  --similarity-threshold 0.80 \
  --target-size 6

# Menos agresivo (conserva más)
python consolidate_few_shot_examples.py \
  --similarity-threshold 0.90 \
  --target-size 10
```

### Generar criterios sin consolidación

```bash
# Usar TODOS los 12 ejemplos originales
python prompt_generator_criterios_v2.py --use-all-examples

# Limitar a 5 ejemplos
python prompt_generator_criterios_v2.py --max-examples 5
```

### Workflow automático completo

```bash
# Sin supervisión humana (no recomendado para primera vez)
python consolidate_few_shot_examples.py --auto && \
python prompt_generator_criterios_v2.py --use-consolidated --no-review
```

---

## 📖 Documentación Completa

Ver: [docs/FEW_SHOT_CONSOLIDATION_GUIDE.md](docs/FEW_SHOT_CONSOLIDATION_GUIDE.md)

Incluye:
- Arquitectura del sistema
- Parámetros detallados
- Casos de uso
- Troubleshooting
- Recomendaciones

---

## ⚠️ Importante

1. **Siempre usar `--interactive`** la primera vez para supervisar consolidaciones
2. **Revisar gaps reportados** y agregar ejemplos faltantes si es necesario
3. **Mantener backup** del archivo original antes de consolidar
4. **Verificar balance** INCLUDE/EXCLUDE (mínimo 3 de cada tipo)

---

## 🔗 Flujo Completo de Trabajo

```mermaid
graph LR
    A[few_shot_examples.txt<br/>12 ejemplos] --> B[consolidate_few_shot_examples.py<br/>--interactive]
    B --> C{Revisar clusters<br/>y consolidaciones}
    C -->|Aprobar| D[few_shot_examples_consolidated.txt<br/>8 ejemplos]
    C -->|Rechazar| A
    D --> E[prompt_generator_criterios_v2.py<br/>--use-consolidated]
    E --> F[config_screening_criteria.json<br/>con 8 ejemplos]
    F --> G[screener_v2.py<br/>Screening fase 2]
```

---

## 🎓 Ventajas del Sistema

| Antes | Después |
|-------|---------|
| 12 ejemplos manuales | 8 ejemplos optimizados |
| Redundancia no detectada | Clusters identificados automáticamente |
| Sin análisis de similitud | Embeddings semánticos (1536-dim) |
| Truncamiento de contenido | Contenido completo preservado |
| Ejemplos fijos | Supervisión humana en consolidación |
| Sin reporte de gaps | Identificación automática de patrones faltantes |

---

## 📧 Soporte

Para más información, ver la documentación completa en:
- `docs/FEW_SHOT_CONSOLIDATION_GUIDE.md`
- `docs/SCREENING_GUIDE.md`

---

**Versión:** 1.0
**Fecha:** 2025-11-12
**Autor:** Sistema de Consolidación Generalizable para Revisiones Sistemáticas
