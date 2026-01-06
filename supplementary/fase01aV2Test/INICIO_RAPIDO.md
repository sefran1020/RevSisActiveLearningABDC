# 🚀 Inicio Rápido: Sistema de Screening Automatizado

**Para usuarios que quieren empezar inmediatamente.**

⏱️ **Tiempo estimado**: 3-5 horas (primera vez)

---

## ✅ Pre-requisitos

```bash
# 1. Instalar Python 3.8+
python --version

# 2. Instalar dependencias
pip install pandas python-dotenv requests

# 3. Configurar API key
# Crear archivo .env en la raíz del proyecto con:
echo "OPENROUTER_API_KEY=tu_clave_aquí" > .env
# Obtener clave en: https://openrouter.ai/
```

---

## 📝 Paso 1: Preparar Archivos (2-3 horas)

### 1.1 Propuesta de Revisión
```bash
# Copiar plantilla
cp plantillas/TEMPLATE_propuestaRevision.txt archivosIniciales/propuestaRevision.txt

# Editar y completar:
# - Contexto de la revisión
# - Pregunta de investigación (PICO)
# - Cadena de búsqueda entre ```
notepad archivosIniciales/propuestaRevision.txt
```

**Ejemplo de cadena de búsqueda**:
```
TITLE-ABS-KEY (
    ("LMS" OR "Moodle" OR "Canvas")
    AND
    ("effectiveness" OR "academic achievement")
    AND
    ("higher education" OR "university")
    AND
    ("engineering" OR "computer science")
)
AND PUBYEAR > 2019
```

### 1.2 Ejemplos Few-Shot (1-2 horas) ⭐ **CRÍTICO**
```bash
# Copiar plantilla
cp plantillas/TEMPLATE_few_shot_examples.txt archivosIniciales/few_shot_examples.txt
```

**Instrucciones**:
1. Realice una búsqueda preliminar en Scopus (100-200 resultados)
2. Seleccione 8-12 artículos representativos
3. Clasifíquelos manualmente (INCLUDE/EXCLUDE)
4. Complete el archivo con formato:

```
EXAMPLE: 1
TITLE: Título completo del artículo
ABSTRACT: Abstract completo aquí (mínimo 150 palabras)...
DECISION: INCLUDE
SCORE: 0.90
JUSTIFICATION: Study clearly evaluates "impact of Moodle LMS" in "software engineering courses". Measures "student performance" with quantitative outcomes. Context matches our discipline requirement.
---
```

**⚠️ Regla de oro**: SIEMPRE cite frases específicas del abstract entre "comillas" en la justificación.

### 1.3 CSV de Artículos (30 min)
```bash
# Exportar desde Scopus/Web of Science/PubMed
# Formato: CSV con delimitador ;
# Columnas requeridas: Author, Year, Title, Abstract
# Guardar como: inFase1.csv
```

---

## ⚙️ Paso 2: Ejecutar Pipeline (30-60 min)

### 2.1 Parsear Cadena de Búsqueda
```bash
python search_query_parser.py --input archivosIniciales/propuestaRevision.txt --output configuracion/config_search_query.json
```

**Verificar**: Debe mostrar conceptos detectados (2-4 conceptos típicamente).

### 2.2 Generar Criterios con LLM
```bash
python prompt_generator_criterios_v2.py --search configuracion/config_search_query.json --few-shot archivosIniciales/few_shot_examples.txt --output configuracion/generated_screening_criteria.json
```

**Revisar criterios generados**: El script mostrará un resumen. Presione `S` para guardar.

### 2.3 Copiar Criterios al Archivo Principal
```bash
cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json
```

### 2.4 Ejecutar Screening Completo
```bash
python screener_v2.py --input inFase1.csv --output-fase1 outFase1.csv --output-fase2 outFase2.csv
```

**Tiempo**: ~1-2 min por cada 100 artículos en Fase 2.

---

## 📊 Paso 3: Revisar Resultados (30-60 min)

### Ver Resumen
```python
import pandas as pd

df = pd.read_csv('outFase2.csv', sep=';', encoding='utf-8-sig')

# Fase 1
print(f"Fase 1 incluidos: {(df['estado'] == 1).sum()}/{len(df)}")

# Fase 2
fase2 = df[df['estado'] == 1]
print("\nFase 2 clasificaciones:")
print(fase2['fase2_clasificacion'].value_counts())
```

### Revisar Manualmente
```python
# Artículos para revisión manual
revision = df[df['fase2_clasificacion'].isin(['revisión manual', 'observación'])]
print(f"\nRevisar manualmente: {len(revision)} artículos")

# Exportar solo estos
revision.to_csv('para_revision_manual.csv', sep=';', index=False, encoding='utf-8-sig')
```

---

## 🎯 Clasificaciones de Fase 2

| Clasificación | Score | Significado | Acción |
|--------------|-------|-------------|--------|
| `incluido` | >0.85 | Alta relevancia | ✅ Incluir en revisión |
| `observación` | 0.65-0.84 | Relevancia moderada | 🔍 Revisar manualmente |
| `revisión manual` | 0.45-0.64 | Incierto | ⚠️ Revisar manualmente (crítico) |
| `excluido` | <0.45 | Baja relevancia | ❌ Excluir |

---

## 💡 Consejos Rápidos

### Para Mejores Resultados:
1. **Ejemplos few-shot de calidad** > Cantidad de ejemplos
2. Cite frases específicas en justificaciones
3. Incluya ejemplos de TODOS los tipos de exclusión
4. Use abstracts REALES, no ficticios

### Optimización de Costos:
- Use OpenRouter (default) - más barato
- Evite `--reasoning-mode always` a menos que necesite máxima precisión
- Ajuste Fase 1 para reducir artículos antes de Fase 2

### Si algo falla:
```bash
# Ver prompt generado
cat last_generated_prompt.txt

# Ver respuesta completa del LLM
cat last_llm_response.txt

# Verificar API key
echo $OPENROUTER_API_KEY  # Linux/Mac
echo %OPENROUTER_API_KEY%  # Windows
```

---

## 📁 Estructura de Archivos Resultante

```
fase01aV2/
├── archivosIniciales/
│   ├── propuestaRevision.txt    ✅ COMPLETADO
│   ├── equipo.txt               ⭕ Opcional
│   └── few_shot_examples.txt    ✅ COMPLETADO (CRÍTICO)
├── configuracion/
│   ├── config_search_query.json         ✅ Generado automáticamente
│   ├── generated_screening_criteria.json ✅ Generado por LLM
│   └── config_screening_criteria.json   ✅ Copiado manualmente
├── inFase1.csv                 ✅ Exportado de bases de datos
├── outFase1.csv                ✅ Resultado Fase 1
├── outFase2.csv                ✅ Resultado Fase 2 (FINAL)
├── .env                        ✅ API keys
└── ...
```

---

## 🆘 Problemas Comunes

### "API key not found"
```bash
# Verificar archivo .env existe
ls -la .env

# Contenido correcto:
OPENROUTER_API_KEY=sk-or-v1-XXXXXXX
```

### "Missing required columns"
```python
# Verificar columnas del CSV
import pandas as pd
df = pd.read_csv('inFase1.csv', sep=';', encoding='utf-8-sig')
print(df.columns)
# Debe incluir: Author, Year, Title, Abstract
```

### LLM clasifica mal
- Revise ejemplos few-shot
- Asegúrese de tener 8+ ejemplos
- Verifique que las justificaciones citan frases específicas
- Re-genere criterios con más ejemplos

---

## 📚 Siguiente Paso

**Guía completa**: Ver `GUIA_USUARIO.md` para documentación detallada.

---

## 📊 Checklist Completo

- [ ] Python 3.8+ instalado
- [ ] Dependencias instaladas (`pip install pandas python-dotenv requests`)
- [ ] API key configurada en `.env`
- [ ] `propuestaRevision.txt` completado con cadena de búsqueda
- [ ] `few_shot_examples.txt` completado con 8-12 ejemplos
- [ ] `inFase1.csv` exportado con Title + Abstract
- [ ] Ejecutado `search_query_parser.py`
- [ ] Ejecutado `prompt_generator_criterios_v2.py`
- [ ] Copiado `generated_screening_criteria.json` → `config_screening_criteria.json`
- [ ] Ejecutado `screener_v2.py`
- [ ] Revisado resultados en `outFase2.csv`

---

**¿Completó todos los pasos?**

🎉 **¡Felicitaciones!** Su screening automatizado está completo.

**Siguiente**: Revise manualmente artículos con clasificación "revisión manual" u "observación".
