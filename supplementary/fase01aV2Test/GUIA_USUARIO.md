# Guía del Usuario: Sistema de Screening Automatizado para Revisiones Sistemáticas

## 📋 Índice

1. [Introducción](#introducción)
2. [Requisitos Previos](#requisitos-previos)
3. [Flujo de Trabajo Completo](#flujo-de-trabajo-completo)
4. [Paso 1: Preparar Archivos de Entrada](#paso-1-preparar-archivos-de-entrada)
5. [Paso 2: Parsear Cadena de Búsqueda](#paso-2-parsear-cadena-de-búsqueda)
6. [Paso 3: Generar Criterios de Screening](#paso-3-generar-criterios-de-screening)
7. [Paso 4: Ejecutar Screening Automatizado](#paso-4-ejecutar-screening-automatizado)
8. [Interpretación de Resultados](#interpretación-de-resultados)
9. [Solución de Problemas](#solución-de-problemas)
10. [Buenas Prácticas](#buenas-prácticas)

---

## 🎯 Introducción

Este sistema automatiza el proceso de screening (cribado) de artículos en revisiones sistemáticas mediante:

- **Fase 1**: Screening terminológico basado en reglas (rápido, determinístico)
- **Fase 2**: Screening semántico asistido por LLM (inteligente, contextual)

### Ventajas del Sistema

✅ **Adaptable**: Se configura para cualquier revisión mediante archivos de entrada
✅ **Reproducible**: Criterios documentados y consistentes
✅ **Eficiente**: Procesa cientos de artículos en minutos
✅ **Anti-alucinación**: Usa few-shot learning para minimizar errores del LLM
✅ **Transparente**: Justificaciones claras para cada decisión

---

## 📦 Requisitos Previos

### Software Necesario

- Python 3.8 o superior
- Librerías Python (instalar con `pip install -r requirements.txt`):
  - pandas
  - python-dotenv
  - requests

### Cuentas API (para Fase 2)

Necesita al menos UNA de estas opciones:

1. **OpenRouter** (recomendado por costo-efectividad):
   - Crear cuenta en https://openrouter.ai
   - Obtener API key
   - Agregar a archivo `.env`: `OPENROUTER_API_KEY=tu_clave_aquí`

2. **DeepSeek** (alternativa):
   - Crear cuenta en https://platform.deepseek.com
   - Obtener API key
   - Agregar a archivo `.env`: `DEEPSEEK_API_KEY=tu_clave_aquí`

### Estructura de Archivos

```
RevSisOrd/fase01aV2/
├── archivosIniciales/          # Archivos de entrada del usuario
│   ├── propuestaRevision.txt   # Descripción de la revisión y cadena de búsqueda
│   ├── equipo.txt              # Información del equipo (opcional)
│   └── few_shot_examples.txt   # Ejemplos clasificados manualmente (CRÍTICO)
├── configuracion/              # Archivos de configuración generados
│   ├── config_search_query.json
│   ├── generated_screening_criteria.json
│   └── config_screening_criteria.json
├── plantillas/                 # Plantillas para el usuario
│   ├── TEMPLATE_propuestaRevision.txt
│   ├── TEMPLATE_equipo.txt
│   ├── TEMPLATE_few_shot_examples.txt
│   ├── TEMPLATE_inFase1.csv
│   └── INSTRUCCIONES_CSV.txt
├── inFase1.csv                # CSV con artículos a procesar (exportado de bases de datos)
├── outFase1.csv               # Resultados de Fase 1 (generado)
├── outFase2.csv               # Resultados de Fase 2 (generado)
├── search_query_parser.py     # Script 1: Parsea cadena de búsqueda
├── prompt_generator_criterios_v2.py  # Script 2: Genera criterios
├── screener_v2.py             # Script 3: Ejecuta screening
└── .env                       # Claves API (crear por usuario)
```

---

## 🔄 Flujo de Trabajo Completo

```mermaid
graph TD
    A[1. Preparar archivos iniciales] --> B[2. Parsear cadena de búsqueda]
    B --> C[3. Generar criterios con LLM]
    C --> D[4. Revisar criterios generados]
    D --> E{¿Criterios OK?}
    E -->|No| C
    E -->|Sí| F[5. Exportar CSV desde bases de datos]
    F --> G[6. Ejecutar Fase 1]
    G --> H[7. Ejecutar Fase 2]
    H --> I[8. Revisar resultados]
```

**Tiempo estimado**: 2-4 horas (primera vez), 30-60 min (revisiones posteriores)

---

## 📝 Paso 1: Preparar Archivos de Entrada

### 1.1 Archivo: `propuestaRevision.txt`

**Propósito**: Describe su revisión sistemática y contiene la cadena de búsqueda.

**Instrucciones**:
1. Copie la plantilla: `plantillas/TEMPLATE_propuestaRevision.txt`
2. Guárdela en: `archivosIniciales/propuestaRevision.txt`
3. Complete TODOS los campos marcados con `[COMPLETAR]`
4. Asegúrese de que su cadena de búsqueda esté entre ` ``` ` (bloques de código)

**Elementos críticos**:
- ✅ Cadena de búsqueda con operadores AND/OR
- ✅ Conceptos claramente separados (bloques AND)
- ✅ Restricciones temporales si aplica (PUBYEAR)
- ✅ Filtros de tipo de documento si aplica (DOCTYPE)

**Ejemplo de cadena de búsqueda bien estructurada**:
```
TITLE-ABS-KEY (
    ("Virtual Learning Environment" OR "LMS" OR "Moodle")
    AND
    ("effectiveness" OR "academic achievement" OR "student performance")
    AND
    ("higher education" OR "university")
    AND
    ("engineering" OR "computer science")
)
AND PUBYEAR > 2019
AND (LIMIT-TO (DOCTYPE, "ar") OR LIMIT-TO (DOCTYPE, "cp"))
```

### 1.2 Archivo: `equipo.txt` (Opcional)

**Propósito**: Documentar información del equipo de investigación.

**Instrucciones**:
1. Copie la plantilla: `plantillas/TEMPLATE_equipo.txt`
2. Guárdela en: `archivosIniciales/equipo.txt`
3. Complete con información de su proyecto

**Nota**: Este archivo es opcional pero recomendado para trazabilidad.

### 1.3 Archivo: `few_shot_examples.txt` (CRÍTICO)

**Propósito**: Ejemplos de abstracts clasificados manualmente para entrenar al LLM.

⚠️ **ESTE ES EL ARCHIVO MÁS IMPORTANTE** para minimizar alucinaciones.

**Instrucciones**:
1. Copie la plantilla: `plantillas/TEMPLATE_few_shot_examples.txt`
2. Guárdela en: `archivosIniciales/few_shot_examples.txt`
3. Complete con 8-12 ejemplos reales:
   - 3-5 ejemplos INCLUDE (artículos que claramente cumplen sus criterios)
   - 3-5 ejemplos EXCLUDE (diferentes tipos: disciplina incorrecta, reviews, sin efectividad)
   - 1-2 ejemplos BORDERLINE (casos difíciles, score 0.45-0.60)

**Formato obligatorio para cada ejemplo**:
```
EXAMPLE: [número]
TITLE: [título completo]
ABSTRACT: [abstract completo, mínimo 150 palabras]
DECISION: INCLUDE | EXCLUDE
SCORE: [0.0-1.0]
JUSTIFICATION: [explicación citando frases específicas del abstract entre "comillas"]
---
```

**Dónde obtener ejemplos**:
1. Realice una búsqueda preliminar en Scopus/WoS (100-200 resultados)
2. Seleccione manualmente 8-12 artículos representativos
3. Clasifíquelos según sus criterios
4. Copie títulos y abstracts completos
5. Escriba justificaciones citando frases específicas

**Reglas de oro**:
- ✅ Use abstracts REALES (no ficticios)
- ✅ Cite frases específicas del abstract en la justificación
- ✅ Sea consistente en su estilo de justificación
- ✅ Incluya casos borderline para identificar incertidumbre

---

## 🔍 Paso 2: Parsear Cadena de Búsqueda

**Objetivo**: Extraer automáticamente la estructura de conceptos de su cadena de búsqueda.

### Comando

```bash
python search_query_parser.py --input archivosIniciales/propuestaRevision.txt --output configuracion/config_search_query.json
```

### Parámetros

- `--input`: Ruta al archivo de propuesta (default: `archivosIniciales/propuestaRevision.txt`)
- `--output`: Archivo de salida (default: `configuracion/config_search_query.json`)
- `--name`: Nombre descriptivo de la revisión (opcional)

### Qué hace este script

1. Lee `propuestaRevision.txt`
2. Extrae la cadena de búsqueda (busca bloques entre ` ``` `)
3. Identifica bloques AND → conceptos obligatorios
4. Extrae keywords dentro de cada bloque (unidos por OR)
5. Detecta restricciones temporales (PUBYEAR)
6. Detecta filtros de documento (DOCTYPE)
7. Genera archivo JSON estructurado

### Verificación

Al ejecutar, debe ver:
```
[STEP 1] Extrayendo cadena de búsqueda...
[OK] Cadena extraída (XXX caracteres)

[STEP 2] Parseando estructura de conceptos...
[OK] Estructura parseada:
  - Conceptos detectados: 4
  - Total keywords: 25
  - Restricción temporal: {'min_year': 2020}

[INFO] Conceptos detectados:
  • Concept_1_Virtual_Learning: 5 keywords
    Ejemplos: Virtual Learning Environment, LMS, Moodle
  • Concept_2_effectiveness: 6 keywords
    Ejemplos: effectiveness, academic achievement, student performance
  ...

[SUCCESS] Configuración guardada exitosamente
```

### Solución de problemas

**Error: "No se encontró una cadena de búsqueda válida"**
- Solución: Asegúrese de que su cadena está entre ` ``` `
- Verifique que contiene operadores AND/OR

**Error: "Conceptos detectados: 0"**
- Solución: Verifique la sintaxis de su cadena
- Use paréntesis para agrupar conceptos unidos por AND

---

## 🤖 Paso 3: Generar Criterios de Screening

**Objetivo**: Usar un LLM para generar criterios detallados de inclusión/exclusión.

### Comando

```bash
python prompt_generator_criterios_v2.py --search configuracion/config_search_query.json --team archivosIniciales/equipo.txt --few-shot archivosIniciales/few_shot_examples.txt --output configuracion/generated_screening_criteria.json
```

### Parámetros

- `--search`: Configuración de búsqueda parseada (generada en Paso 2)
- `--team`: Información del equipo (opcional)
- `--few-shot`: Ejemplos few-shot (CRÍTICO)
- `--output`: Archivo de salida (default: `configuracion/generated_screening_criteria.json`)
- `--provider`: Proveedor LLM (`openrouter` o `deepseek`, default: auto-detect)
- `--no-review`: Saltar revisión interactiva (guardar directamente)

### Qué hace este script

1. Carga información del equipo
2. Carga configuración de búsqueda estructurada
3. Carga ejemplos few-shot
4. Construye prompt detallado para el LLM
5. Llama al LLM (OpenRouter o DeepSeek)
6. Extrae JSON con criterios de screening
7. Muestra resumen para revisión del usuario
8. Guarda archivo JSON final

### Revisión Interactiva

El script mostrará un resumen:
```
======================================================================
REVIEW GENERATED CRITERIA
======================================================================

Phase 1 - Conceptos detectados:
  • Concept_1_Virtual_Learning: 5 keywords
    Virtual Learning Environment, LMS, Moodle, Canvas, Blackboard
  • Concept_2_effectiveness: 6 keywords
    effectiveness, outcomes, efficacy, academic achievement, ...

Phase 1 - Exclusion Keywords:
  1. systematic review
  2. literature review
  3. meta-analysis
  ... and 10 more

Phase 2 System Role:
  You are an expert researcher in engineering education specializing...

Phase 2 Task Instruction:
  Analyze the following title and abstract to determine if the study...

Few-shot examples included: 10 examples

======================================================================
Do you want to (S)ave, (E)dit manually, or (C)ancel? [S/e/c]:
```

**Opciones**:
- `S` (Save): Guardar criterios generados
- `E` (Edit): Salir para editar manualmente el JSON
- `C` (Cancel): Cancelar sin guardar

### Archivos generados

- `configuracion/generated_screening_criteria.json`: Criterios generados
- `last_generated_prompt.txt`: Prompt enviado al LLM (para referencia)
- `last_llm_response.txt`: Respuesta completa del LLM (para debugging)

### Siguiente paso

**Copie los criterios generados al archivo principal**:
```bash
cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json
```

O edite manualmente `config_screening_criteria.json` si necesita ajustes.

### Solución de problemas

**Error: "API key not found"**
- Solución: Verifique su archivo `.env`
- Asegúrese de tener `OPENROUTER_API_KEY` o `DEEPSEEK_API_KEY`

**Error: "No JSON found in LLM response"**
- Solución: Revise `last_llm_response.txt`
- El LLM puede haber devuelto texto en lugar de JSON
- Intente con otro modelo usando `--provider deepseek`

---

## 🚀 Paso 4: Ejecutar Screening Automatizado

**Objetivo**: Procesar CSV de artículos en 2 fases.

### 4.1 Preparar CSV de Entrada

**Ver**: `plantillas/INSTRUCCIONES_CSV.txt` para guía detallada.

**Resumen rápido**:
1. Exporte resultados de Scopus/WoS/PubMed como CSV
2. Asegúrese de incluir: Title, Abstract, Author, Year
3. Use delimitador punto y coma (`;`)
4. Codificación UTF-8 con BOM
5. Guarde como `inFase1.csv` en la raíz del proyecto

**Verificar estructura**:
```python
import pandas as pd
df = pd.read_csv('inFase1.csv', sep=';', encoding='utf-8-sig')
print(df.columns)  # Debe incluir: Author, Year, Title, Abstract
print(len(df))     # Cantidad de artículos
```

### 4.2 Ejecutar Ambas Fases

**Comando básico**:
```bash
python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --output-fase2 outFase2.csv
```

**Comando con opciones avanzadas**:
```bash
# Usar DeepSeek en lugar de OpenRouter
python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --provider deepseek

# Usar modelo de razonamiento para casos inciertos (score 0.45-0.64)
python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --reasoning-mode uncertain

# Usar modelo de razonamiento para TODOS los artículos (más lento pero más preciso)
python screener_v2.py --input inFase1.csv --output-fase1 out1.csv --output-fase2 out2.csv --reasoning-mode always
```

### 4.3 Ejecutar Solo Fase 1

```bash
python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --skip-phase2
```

Útil para:
- Filtrado rápido inicial (sin costos de API)
- Verificar que los criterios terminológicos funcionan

### 4.4 Ejecutar Solo Fase 2

```bash
python screener_v2.py --skip-phase1 --output-fase1 outFase1.csv --output-fase2 outFase2.csv
```

Requiere que `outFase1.csv` ya exista. Útil para:
- Re-ejecutar Fase 2 con diferentes modelos
- Ajustar prompts sin repetir Fase 1

### Parámetros Completos

- `--input`: Archivo CSV de entrada (default: `inFase1.csv`)
- `--output-fase1`: Salida de Fase 1 (default: `outFase1.csv`)
- `--output-fase2`: Salida de Fase 2 (default: `outFase2.csv`)
- `--delimiter`: Delimitador CSV (default: `;`)
- `--skip-phase1`: Saltar Fase 1 (usar salida existente)
- `--skip-phase2`: Saltar Fase 2 (solo ejecutar Fase 1)
- `--provider`: Proveedor LLM (`openrouter` o `deepseek`)
- `--reasoning-mode`: Uso de modelos de razonamiento:
  - `none`: Nunca usar (default, rápido)
  - `uncertain`: Usar para casos inciertos (score 0.45-0.64)
  - `always`: Usar para todos los artículos (más costoso)
- `--config-path`: Ruta a carpeta de configuración (default: `configuracion`)

### Salida en Consola

```
======================================================================
SYSTEMATIC REVIEW SCREENING AUTOMATION v2.0
======================================================================
Start time: 2024-01-15 10:30:00
======================================================================

[INFO] Loading configurations...
[OK] Configurations loaded successfully

======================================================================
PHASE 1: RULE-BASED TERMINOLOGICAL SCREENING
======================================================================
[OK] Loaded 500 articles from inFase1.csv
[OK] Results saved to outFase1.csv

[SUMMARY] Phase 1 Results:
   [+] Included: 120 (24.0%)
   [-] Excluded: 380 (76.0%)
======================================================================

======================================================================
PHASE 2: LLM-ASSISTED SEMANTIC SCREENING
======================================================================
[INFO] Using provider: OPENROUTER
[INFO] Default model: qwen/qwen-2.5-72b-instruct
[INFO] Reasoning mode: none
[OK] Loaded 500 articles from outFase1.csv
[OK] Found 120 articles to review (estado=1)

[INFO] Processing articles with LLM...
   [1/120] Processing: Effectiveness of Moodle LMS in Software Engineering...
   [2/120] Processing: TPACK Integration in Online Computer Engineering...
   ...

[OK] Results saved to outFase2.csv

[SUMMARY] Phase 2 Results:
   • incluido: 45 (37.5%)
   • observación: 30 (25.0%)
   • revisión manual: 20 (16.7%)
   • excluido: 25 (20.8%)
   • Average score: 0.652

[INFO] Models used:
   • qwen/qwen-2.5-72b-instruct: 120 articles

======================================================================
[SUCCESS] SCREENING PROCESS COMPLETED
End time: 2024-01-15 10:45:00
======================================================================
```

---

## 📊 Interpretación de Resultados

### Archivo: `outFase1.csv`

**Columnas añadidas**:
- `estado`: 1 = incluido, 0 = excluido
- `justificacion`: Razón de inclusión/exclusión

**Ejemplo de justificaciones**:
```
INCLUDED: All concepts present (Concept_1_Virtual_Learning=YES, Concept_2_effectiveness=YES, ...). Keywords found: LMS, academic achievement, university, engineering

EXCLUDED: Missing required concepts: Concept_4_Discipline

EXCLUDED: Contains exclusion keywords: systematic review, meta-analysis
```

### Archivo: `outFase2.csv`

**Columnas añadidas** (solo para artículos con `estado=1`):
- `fase2_score`: Puntuación de relevancia (0.0-1.0)
- `fase2_clasificacion`: Clasificación final
  - `incluido`: Score > 0.85 (alta relevancia)
  - `observación`: Score 0.65-0.84 (relevancia moderada, verificar)
  - `revisión manual`: Score 0.45-0.64 (incierto, revisar manualmente)
  - `excluido`: Score < 0.45 (baja relevancia)
- `fase2_justificacion`: Justificación del LLM
- `fase2_model_used`: Modelo utilizado

### Flujo de Decisión

```
Artículo → Fase 1 → estado=0 → EXCLUIDO FINAL
                  ↓
                estado=1 → Fase 2 → incluido → INCLUIR EN REVISIÓN
                                  → observación → REVISAR POR HUMANO (probablemente incluir)
                                  → revisión manual → REVISAR POR HUMANO (incierto)
                                  → excluido → EXCLUIR FINAL
```

### Prioridades de Revisión Manual

1. **Alta prioridad**: `fase2_clasificacion = "revisión manual"`
   - Casos inciertos, requieren juicio experto
   - ~10-20% de artículos típicamente

2. **Media prioridad**: `fase2_clasificacion = "observación"`
   - Relevantes pero no claramente alineados
   - Verificar si cumplen criterios específicos
   - ~20-30% de artículos típicamente

3. **Baja prioridad**: `fase2_clasificacion = "incluido"` con `fase2_score < 0.90`
   - Verificación aleatoria (10-20% de esta categoría)
   - Para validar consistencia del LLM

### Análisis Estadístico

**Calcular métricas**:
```python
import pandas as pd

df = pd.read_csv('outFase2.csv', sep=';', encoding='utf-8-sig')

# Fase 1
total = len(df)
fase1_included = (df['estado'] == 1).sum()
fase1_excluded = (df['estado'] == 0).sum()

print(f"Fase 1: {fase1_included}/{total} incluidos ({fase1_included/total*100:.1f}%)")

# Fase 2
fase2_df = df[df['estado'] == 1]
clasificaciones = fase2_df['fase2_clasificacion'].value_counts()
print("\nFase 2:")
for clase, count in clasificaciones.items():
    print(f"  {clase}: {count} ({count/len(fase2_df)*100:.1f}%)")

# Artículos para revisión manual
revision_manual = df[df['fase2_clasificacion'].isin(['revisión manual', 'observación'])]
print(f"\nArtículos para revisión manual: {len(revision_manual)}")
```

---

## 🛠️ Solución de Problemas

### Problema: "FileNotFoundError: config_screening_criteria.json"

**Causa**: No ejecutó el Paso 3 o no copió los criterios generados.

**Solución**:
```bash
# Ejecutar generación de criterios
python prompt_generator_criterios_v2.py --search configuracion/config_search_query.json

# Copiar criterios generados
cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json
```

### Problema: "Missing required columns: {'Title', 'Abstract'}"

**Causa**: CSV no tiene las columnas requeridas.

**Solución**:
1. Abra `inFase1.csv` en Excel
2. Renombre columnas a: `Title`, `Abstract`, `Author`, `Year`
3. Guarde como CSV con delimitador `;`

### Problema: "API call failed: 401 Unauthorized"

**Causa**: API key inválida o no configurada.

**Solución**:
1. Verifique archivo `.env` en la raíz del proyecto
2. Asegúrese de que contiene:
   ```
   OPENROUTER_API_KEY=sk-or-v1-xxxxx
   ```
3. Verifique que la clave es válida en https://openrouter.ai/settings

### Problema: Fase 2 muy lenta

**Causa**: Procesamiento secuencial de muchos artículos.

**Opciones**:
1. **Reducir artículos**: Ajuste criterios de Fase 1 para ser más estrictos
2. **Usar modelo más rápido**: OpenRouter es más rápido que DeepSeek
3. **Procesar en lotes**: Divida `inFase1.csv` en archivos más pequeños
4. **Evitar reasoning models**: Use `--reasoning-mode none` (default)

### Problema: LLM clasifica mal los artículos

**Causa**: Few-shot examples insuficientes o inconsistentes.

**Solución**:
1. Revise `archivosIniciales/few_shot_examples.txt`
2. Asegúrese de tener al menos 8 ejemplos
3. Verifique que las justificaciones citan frases específicas del abstract
4. Incluya más ejemplos del tipo de error que observa
5. Re-genere criterios con `prompt_generator_criterios_v2.py`

### Problema: Muchos artículos en "revisión manual"

**Causa**: Criterios ambiguos o abstracts poco informativos.

**Solución**:
1. **Normal**: 10-20% de artículos en "revisión manual" es esperado
2. **Si >30%**: Revise y refine sus criterios de inclusión
3. **Si >50%**: Considere agregar más ejemplos few-shot con casos similares

### Problema: Diferencias entre encoding del CSV

**Causa**: Diferentes sistemas operativos usan diferentes encodings.

**Solución**:
```python
# Script para convertir encoding
import pandas as pd
df = pd.read_csv('inFase1.csv', sep=';', encoding='latin1')  # Pruebe diferentes encodings
df.to_csv('inFase1_utf8.csv', sep=';', index=False, encoding='utf-8-sig')
```

---

## ✅ Buenas Prácticas

### Antes de Comenzar

1. **Protocolo registrado**: Registre su protocolo en PROSPERO antes de screening
2. **Búsqueda piloto**: Ejecute búsqueda preliminar (100-200 artículos) para crear few-shot examples
3. **Consenso en criterios**: Asegure que el equipo está de acuerdo en los criterios antes de automatizar
4. **Backup de datos**: Mantenga copias de seguridad de todos los archivos

### Durante el Screening

1. **Validación por muestreo**: Revise manualmente el 10% de clasificaciones para validar
2. **Doble screening**: Para estudios críticos, use dos revisores independientes
3. **Documentación**: Documente todas las decisiones y ajustes de criterios
4. **Versionado**: Use nombres de archivo con fecha (ej: `outFase2_2024-01-15.csv`)

### Optimización de Costos

1. **Fase 1 primero**: Use Fase 1 para reducir volumen antes de Fase 2 (LLM)
2. **Modelos rápidos**: Use `qwen/qwen-2.5-72b-instruct` (OpenRouter) por defecto
3. **Reasoning selectivo**: Use `--reasoning-mode uncertain` solo si necesita máxima precisión
4. **Batch processing**: Procese en lotes de 500-1000 artículos

### Estimación de Costos (Fase 2)

**OpenRouter con Qwen 2.5 72B**:
- Costo: ~$0.0005 por artículo
- 1000 artículos: ~$0.50
- 5000 artículos: ~$2.50

**OpenRouter con DeepSeek R1 (reasoning)**:
- Costo: ~$0.002 por artículo
- 1000 artículos: ~$2.00
- Use solo para casos inciertos

### Reportando Resultados

En su artículo de revisión sistemática, reporte:

1. **Fase 1**:
   - Criterios terminológicos utilizados
   - Número de artículos incluidos/excluidos
   - Conceptos obligatorios verificados

2. **Fase 2**:
   - Modelo LLM utilizado (nombre, versión, proveedor)
   - Temperatura y configuración del modelo
   - Uso de few-shot learning (número de ejemplos)
   - Distribución de scores y clasificaciones
   - Porcentaje de artículos revisados manualmente

3. **Validación**:
   - Porcentaje de artículos validados manualmente
   - Concordancia entre clasificación automática y manual (kappa)
   - Casos discordantes resueltos

### Citando el Sistema

Si publica resultados usando este sistema, por favor cite:

```
[Autor]. (2024). Sistema de Screening Automatizado para Revisiones Sistemáticas
usando LLMs. Versión 2.0. GitHub: [URL del repositorio]
```

---

## 📚 Referencias y Recursos Adicionales

### Metodología de Revisiones Sistemáticas
- PRISMA Guidelines: http://www.prisma-statement.org/
- Cochrane Handbook: https://training.cochrane.org/handbook

### Herramientas Complementarias
- Zotero (gestor de referencias): https://www.zotero.org/
- CADIMA (gestión de screening): https://www.cadima.info/
- Rayyan (screening colaborativo): https://www.rayyan.ai/

### Modelos LLM
- OpenRouter (multi-modelo): https://openrouter.ai/
- DeepSeek (modelos de razonamiento): https://www.deepseek.com/

---

## 📞 Soporte

Para preguntas, problemas o sugerencias:

1. **Problemas técnicos**: Revise sección "Solución de Problemas" arriba
2. **Preguntas metodológicas**: Consulte con su metodólogo de revisiones sistemáticas
3. **Bugs del sistema**: Reporte en [repositorio GitHub o contacto]
4. **Mejoras**: Sugerencias de mejora son bienvenidas

---

**Versión**: 2.0
**Última actualización**: Enero 2024
**Licencia**: [Especificar licencia]

---

## 🎓 Glosario

- **Screening**: Proceso de evaluar artículos para inclusión/exclusión
- **Few-shot learning**: Técnica de ML donde el modelo aprende de pocos ejemplos
- **LLM**: Large Language Model (modelo de lenguaje grande)
- **PRISMA**: Preferred Reporting Items for Systematic Reviews and Meta-Analyses
- **PICO**: Population, Intervention, Comparison, Outcome (framework para preguntas de investigación)
- **Score**: Puntuación de relevancia 0.0-1.0 asignada por el LLM
- **Reasoning model**: Modelo LLM con capacidades de razonamiento explícito (ej: DeepSeek R1, OpenAI o1)
- **Fase 1**: Screening terminológico basado en reglas
- **Fase 2**: Screening semántico asistido por LLM
- **Alucinación**: Error donde el LLM genera información no presente en el input
