# Sistema de Screening Automatizado para Revisiones Sistemáticas v2.0

Sistema configurable y adaptable para automatizar el proceso de screening (cribado) de artículos en revisiones sistemáticas, utilizando reglas terminológicas y LLMs (Large Language Models) para minimizar alucinaciones y maximizar precisión.

---

## 🎯 Características Principales

- ✅ **Adaptable a cualquier revisión**: Se configura mediante archivos de entrada simples
- ✅ **Dos fases de screening**:
  - **Fase 1**: Screening terminológico basado en reglas (rápido, determinístico)
  - **Fase 2**: Screening semántico asistido por LLM (inteligente, contextual)
- ✅ **Anti-alucinación**: Usa few-shot learning para entrenar al LLM con ejemplos reales
- ✅ **Multi-proveedor**: Soporta OpenRouter y DeepSeek
- ✅ **Modelos de razonamiento**: Opción de usar modelos avanzados para casos difíciles
- ✅ **Reproducible**: Todos los criterios y decisiones documentados
- ✅ **Costo-efectivo**: ~$0.50 USD por 1000 artículos (Fase 2)

---

## 📋 Tabla de Contenidos

- [Instalación](#-instalación)
- [Inicio Rápido](#-inicio-rápido)
- [Documentación](#-documentación)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Flujo de Trabajo](#-flujo-de-trabajo)
- [Archivos de Entrada](#-archivos-de-entrada)
- [Ejemplos](#-ejemplos)
- [FAQ](#-faq)
- [Contribuciones](#-contribuciones)
- [Licencia](#-licencia)

---

## 🚀 Instalación

### Requisitos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Cuenta en OpenRouter o DeepSeek (para Fase 2)

### Paso 1: Clonar/Descargar el Proyecto

```bash
git clone [URL-del-repositorio]
cd fase01aV2
```

### Paso 2: Instalar Dependencias

```bash
pip install pandas python-dotenv requests
```

O usando requirements.txt (si existe):
```bash
pip install -r requirements.txt
```

### Paso 3: Configurar API Key

Crear archivo `.env` en la raíz del proyecto:

```bash
# OpenRouter (recomendado por costo-efectividad)
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxx

# O DeepSeek (alternativa)
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxx
```

**Obtener API keys**:
- OpenRouter: https://openrouter.ai/
- DeepSeek: https://platform.deepseek.com/

---

## ⚡ Inicio Rápido

**Para usuarios que quieren empezar inmediatamente**:

```bash
# 1. Copiar plantillas
cp plantillas/TEMPLATE_propuestaRevision.txt archivosIniciales/propuestaRevision.txt
cp plantillas/TEMPLATE_few_shot_examples.txt archivosIniciales/few_shot_examples.txt

# 2. Completar archivos (editar en su editor favorito)
# - propuestaRevision.txt: Su protocolo + cadena de búsqueda
# - few_shot_examples.txt: 8-12 ejemplos clasificados manualmente

# 3. Exportar CSV desde Scopus/WoS/PubMed
# - Guardar como: inFase1.csv
# - Columnas requeridas: Author, Year, Title, Abstract

# 4. Validar archivos
python validate_inputs.py

# 5. Ejecutar pipeline
python search_query_parser.py
python prompt_generator_criterios_v2.py
cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json
python screener_v2.py

# 6. Revisar resultados
# - outFase1.csv: Resultados Fase 1
# - outFase2.csv: Resultados Fase 2 (FINAL)
```

**Ver**: `INICIO_RAPIDO.md` para guía paso a paso detallada.

---

## 📚 Documentación

| Documento | Descripción | Para quién |
|-----------|-------------|------------|
| **`INICIO_RAPIDO.md`** | Guía de inicio rápido (3-5 horas) | 🆕 Nuevos usuarios |
| **`GUIA_USUARIO.md`** | Guía completa del usuario | 📖 Todos los usuarios |
| **`plantillas/README_PLANTILLAS.md`** | Guía de plantillas | 📝 Preparando archivos |
| **`plantillas/INSTRUCCIONES_CSV.txt`** | Cómo preparar CSV | 📊 Exportando datos |
| Este README | Visión general del proyecto | 👀 Vista general |

---

## 📁 Estructura del Proyecto

```
fase01aV2/
│
├── archivosIniciales/              # 📝 Archivos de entrada del usuario
│   ├── propuestaRevision.txt       # Protocolo + cadena de búsqueda
│   ├── equipo.txt                  # Info del equipo (opcional)
│   └── few_shot_examples.txt       # Ejemplos para entrenar LLM (CRÍTICO)
│
├── configuracion/                  # ⚙️ Archivos de configuración generados
│   ├── config_search_query.json
│   ├── generated_screening_criteria.json
│   └── config_screening_criteria.json
│
├── plantillas/                     # 📋 Plantillas para el usuario
│   ├── TEMPLATE_propuestaRevision.txt
│   ├── TEMPLATE_equipo.txt
│   ├── TEMPLATE_few_shot_examples.txt
│   ├── TEMPLATE_inFase1.csv
│   ├── INSTRUCCIONES_CSV.txt
│   └── README_PLANTILLAS.md
│
├── inFase1.csv                    # 📥 INPUT: CSV con artículos a procesar
├── outFase1.csv                   # 📤 OUTPUT: Resultados Fase 1
├── outFase2.csv                   # 📤 OUTPUT: Resultados Fase 2 (FINAL)
│
├── search_query_parser.py         # 🔧 Script 1: Parsear cadena de búsqueda
├── prompt_generator_criterios_v2.py  # 🤖 Script 2: Generar criterios con LLM
├── screener_v2.py                 # 🚀 Script 3: Ejecutar screening
├── validate_inputs.py             # ✅ Script de validación
│
├── .env                           # 🔑 API keys (crear por usuario)
├── GUIA_USUARIO.md                # 📖 Guía completa
├── INICIO_RAPIDO.md               # ⚡ Inicio rápido
└── README.md                      # 📄 Este archivo
```

---

## 🔄 Flujo de Trabajo

```mermaid
graph LR
    A[Preparar archivos] --> B[search_query_parser.py]
    B --> C[prompt_generator_criterios_v2.py]
    C --> D[screener_v2.py: Fase 1]
    D --> E[screener_v2.py: Fase 2]
    E --> F[Revisar resultados]
```

### 1. Preparación (2-3 horas)
- Completar `propuestaRevision.txt` con protocolo y cadena de búsqueda
- Completar `few_shot_examples.txt` con 8-12 ejemplos clasificados
- Exportar CSV desde bases de datos (Scopus/WoS/PubMed)

### 2. Parseo (1 min)
```bash
python search_query_parser.py --input archivosIniciales/propuestaRevision.txt
```
Extrae automáticamente conceptos de la cadena de búsqueda.

### 3. Generación de Criterios (2-5 min)
```bash
python prompt_generator_criterios_v2.py --search configuracion/config_search_query.json
```
LLM genera criterios detallados de inclusión/exclusión.

### 4. Screening (variable según cantidad de artículos)
```bash
python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --output-fase2 outFase2.csv
```
- **Fase 1**: Reglas terminológicas (instantáneo)
- **Fase 2**: Evaluación semántica con LLM (~1-2 min por 100 artículos)

### 5. Revisión Manual
Revisar artículos clasificados como "revisión manual" u "observación".

---

## 📝 Archivos de Entrada

### 1. `propuestaRevision.txt` (Obligatorio)

Describe su revisión sistemática y contiene la cadena de búsqueda.

**Elementos clave**:
- Contexto y motivación
- Pregunta PICO
- Objetivo
- **Cadena de búsqueda** entre ` ``` ` (crítico)
- Justificación de la cadena

**Plantilla**: `plantillas/TEMPLATE_propuestaRevision.txt`

### 2. `few_shot_examples.txt` (Crítico para Fase 2)

Ejemplos de abstracts clasificados manualmente para entrenar al LLM.

**Estructura requerida**:
```
EXAMPLE: 1
TITLE: [título completo]
ABSTRACT: [abstract completo]
DECISION: INCLUDE | EXCLUDE
SCORE: [0.0-1.0]
JUSTIFICATION: [debe citar "frases específicas" del abstract]
---
```

**Cantidad recomendada**: 8-12 ejemplos
- 3-5 INCLUDE
- 3-5 EXCLUDE (varios tipos)
- 1-2 BORDERLINE

**⚠️ ESTE ES EL ARCHIVO MÁS IMPORTANTE** para minimizar alucinaciones.

**Plantilla**: `plantillas/TEMPLATE_few_shot_examples.txt`

### 3. `inFase1.csv` (Obligatorio)

CSV con artículos exportados de bases de datos.

**Columnas requeridas**:
- `Author`: Autor(es)
- `Year`: Año de publicación
- `Title`: Título del artículo
- `Abstract`: Resumen del artículo

**Formato**:
- Delimitador: `;` (punto y coma)
- Codificación: UTF-8 con BOM
- Primera fila: nombres de columnas

**Instrucciones**: `plantillas/INSTRUCCIONES_CSV.txt`

### 4. `equipo.txt` (Opcional)

Información del equipo de investigación para documentación.

**Plantilla**: `plantillas/TEMPLATE_equipo.txt`

---

## 💡 Ejemplos

### Ejemplo de Cadena de Búsqueda (Scopus)

```
TITLE-ABS-KEY (
    ("Virtual Learning Environment" OR "Learning Management System" OR "LMS" OR "Moodle" OR "Canvas")
    AND
    ("effectiveness" OR "outcomes" OR "efficacy" OR "academic achievement" OR "student performance")
    AND
    ("higher education" OR "university" OR "undergraduate")
    AND
    ("engineering" OR "computer science" OR "STEM education")
)
AND PUBYEAR > 2019
AND (LIMIT-TO (DOCTYPE, "ar") OR LIMIT-TO (DOCTYPE, "cp"))
```

### Ejemplo de Few-Shot Example

```
EXAMPLE: 1
TITLE: Effectiveness of Moodle LMS in Software Engineering Education: A Controlled Study
ABSTRACT: This study evaluates the impact of Moodle Learning Management System on student performance in undergraduate software engineering courses. We conducted a controlled experiment with 120 students divided into two groups: one using Moodle-enhanced instruction and one with traditional face-to-face teaching. Results showed that students in the Moodle group achieved significantly higher scores in programming assignments (p<0.05) and demonstrated better engagement metrics. The study was conducted at the Computer Science Department of XYZ University during the 2021-2022 academic year.
DECISION: INCLUDE
SCORE: 0.95
JUSTIFICATION: Study clearly evaluates "impact of Moodle LMS on student performance" in "software engineering courses" at "undergraduate" level. Measures effectiveness through "significantly higher scores in programming assignments". Controlled experiment with quantitative outcomes. Context is explicitly engineering education (Computer Science Department).
---
```

### Ejemplo de Uso con Opciones Avanzadas

```bash
# Usar DeepSeek en lugar de OpenRouter
python screener_v2.py --provider deepseek

# Usar modelo de razonamiento para casos inciertos
python screener_v2.py --reasoning-mode uncertain

# Usar modelo de razonamiento para TODOS los artículos (más costoso)
python screener_v2.py --reasoning-mode always

# Procesar solo Fase 1 (sin costos de API)
python screener_v2.py --skip-phase2
```

---

## ❓ FAQ

### ¿Cuánto tiempo toma el proceso completo?

- **Primera vez**: 3-5 horas (incluyendo preparación de ejemplos)
- **Ejecución del screening**: 15-60 min dependiendo de cantidad de artículos
- **Revisiones posteriores**: 30-60 min

### ¿Cuánto cuesta procesar artículos?

**Fase 1**: Gratis (basado en reglas)

**Fase 2** (estimaciones con OpenRouter + Qwen 2.5 72B):
- 100 artículos: ~$0.05
- 1000 artículos: ~$0.50
- 5000 artículos: ~$2.50

Modelos de razonamiento son ~4x más caros pero más precisos.

### ¿Qué tan preciso es el sistema?

Depende de la calidad de los ejemplos few-shot. Con buenos ejemplos:
- Precisión típica: 85-95% vs clasificación manual
- Casos inciertos identificados correctamente (para revisión manual)

### ¿Puedo usar otros modelos LLM?

Actualmente soporta:
- OpenRouter: Acceso a múltiples modelos (Qwen, DeepSeek, Claude, etc.)
- DeepSeek: Modelos propios de DeepSeek

Puede modificar los scripts para agregar otros proveedores (OpenAI, Anthropic directo, etc.)

### ¿Funciona para revisiones en otros idiomas?

Sí, pero:
- Los ejemplos few-shot deben estar en el mismo idioma que sus artículos
- Los prompts generados por defecto están en inglés
- Puede modificar `prompt_generator_criterios_v2.py` para generar prompts en español

### ¿Necesito revisar todos los artículos manualmente?

No. El sistema clasifica artículos en 4 categorías:
- **Incluido** (>0.85): Incluir directamente (verificar aleatoriamente 10%)
- **Observación** (0.65-0.84): Revisar manualmente
- **Revisión manual** (0.45-0.64): Revisar manualmente (crítico)
- **Excluido** (<0.45): Excluir directamente

Típicamente solo necesita revisar 20-40% de artículos.

### ¿Qué hago si el LLM clasifica mal los artículos?

1. Revise sus ejemplos few-shot
2. Asegúrese de tener al menos 8 ejemplos de calidad
3. Verifique que las justificaciones citan frases específicas
4. Agregue más ejemplos del tipo de error observado
5. Re-genere criterios con `prompt_generator_criterios_v2.py`

---

## 🤝 Contribuciones

Contribuciones son bienvenidas:
- Reportar bugs
- Sugerir mejoras
- Agregar soporte para más bases de datos
- Agregar soporte para más proveedores LLM
- Mejorar documentación

---

## 📄 Licencia

[Especificar licencia - ej: MIT, GPL, etc.]

---

## 📧 Contacto

Para soporte o consultas:
- [Información de contacto]
- [Link a repositorio GitHub]
- [Link a issues/discusiones]

---

## 🙏 Agradecimientos

- Comunidad de revisiones sistemáticas
- Proveedores de APIs (OpenRouter, DeepSeek)
- [Otros agradecimientos]

---

## 📊 Citar Este Trabajo

Si usa este sistema en su investigación, por favor cite:

```bibtex
@software{screening_system_v2,
  author = {[Autor]},
  title = {Sistema de Screening Automatizado para Revisiones Sistemáticas v2.0},
  year = {2024},
  url = {[URL del repositorio]}
}
```

---

**Versión**: 2.0
**Última actualización**: Enero 2024

---

## 🗺️ Roadmap

Características planeadas:
- [ ] Interfaz web para facilitar configuración
- [ ] Soporte para más bases de datos (IEEE Xplore, ACM Digital Library)
- [ ] Exportación directa a formato PRISMA
- [ ] Dashboard de visualización de resultados
- [ ] Integración con gestores de referencias (Zotero, Mendeley)
- [ ] Soporte para screening colaborativo multi-usuario
- [ ] API REST para integración con otros sistemas

---

## 📈 Changelog

### v2.0 (Actual)
- ✨ Sistema completamente configurable mediante archivos de entrada
- ✨ Soporte para OpenRouter y DeepSeek
- ✨ Modelos de razonamiento para casos difíciles
- ✨ Few-shot learning para minimizar alucinaciones
- ✨ Validación automática de archivos de entrada
- ✨ Documentación completa con plantillas

### v1.0
- Primera versión con configuración hardcoded
- Solo soporte para DeepSeek
- Fase 1 y Fase 2 básicas

---

**¿Listo para comenzar?**

👉 Ver `INICIO_RAPIDO.md` para comenzar en 5 minutos
👉 Ver `GUIA_USUARIO.md` para documentación completa
