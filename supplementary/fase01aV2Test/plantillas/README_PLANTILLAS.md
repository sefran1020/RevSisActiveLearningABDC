# 📋 Plantillas para Sistema de Screening Automatizado

Esta carpeta contiene plantillas que debe completar para configurar el sistema de screening para su revisión sistemática específica.

## 📁 Archivos en esta Carpeta

### 1. `TEMPLATE_propuestaRevision.txt`
**Propósito**: Describe su revisión sistemática y contiene la cadena de búsqueda.

**Cómo usar**:
1. Copie este archivo a: `../archivosIniciales/propuestaRevision.txt`
2. Complete todos los campos marcados con `[COMPLETAR]`
3. Asegúrese de incluir su cadena de búsqueda entre ` ``` `

**Crítico para**: Parsear estructura de conceptos (Paso 2)

---

### 2. `TEMPLATE_equipo.txt`
**Propósito**: Información del equipo de investigación.

**Cómo usar**:
1. Copie este archivo a: `../archivosIniciales/equipo.txt`
2. Complete con información de su proyecto y equipo
3. Este archivo es **opcional** pero recomendado para documentación

**Crítico para**: Documentación y trazabilidad

---

### 3. `TEMPLATE_few_shot_examples.txt` ⭐ **MÁS IMPORTANTE**
**Propósito**: Ejemplos de abstracts clasificados manualmente para entrenar al LLM.

**Cómo usar**:
1. Copie este archivo a: `../archivosIniciales/few_shot_examples.txt`
2. Complete con 8-12 ejemplos reales de su dominio:
   - 3-5 ejemplos INCLUDE (claros)
   - 3-5 ejemplos EXCLUDE (varios tipos)
   - 1-2 ejemplos BORDERLINE (casos difíciles)
3. **DEBE citar frases específicas del abstract en cada justificación**

**Crítico para**: Minimizar alucinaciones del LLM en Fase 2

**⚠️ ESTE ES EL ARCHIVO MÁS IMPORTANTE** para obtener buenos resultados.

---

### 4. `TEMPLATE_inFase1.csv`
**Propósito**: Ejemplo de formato CSV para artículos a procesar.

**Cómo usar**:
1. Este es solo un ejemplo de estructura
2. Su archivo real debe exportarse desde Scopus/WoS/PubMed
3. Ver `INSTRUCCIONES_CSV.txt` para detalles completos

**Columnas requeridas**: Author, Year, Title, Abstract

---

### 5. `INSTRUCCIONES_CSV.txt`
**Propósito**: Guía detallada para preparar el archivo CSV de entrada.

**Cómo usar**:
1. Lea este archivo antes de exportar desde bases de datos
2. Siga las instrucciones para formato correcto
3. Verifique la estructura antes de procesar

---

## 🚀 Flujo Rápido de Uso

```bash
# 1. Copiar plantillas a carpeta de trabajo
cp plantillas/TEMPLATE_propuestaRevision.txt archivosIniciales/propuestaRevision.txt
cp plantillas/TEMPLATE_equipo.txt archivosIniciales/equipo.txt
cp plantillas/TEMPLATE_few_shot_examples.txt archivosIniciales/few_shot_examples.txt

# 2. Completar los archivos (edite en su editor favorito)
# - archivosIniciales/propuestaRevision.txt → Complete todos los [COMPLETAR]
# - archivosIniciales/equipo.txt → Complete información del equipo
# - archivosIniciales/few_shot_examples.txt → Complete 8-12 ejemplos reales

# 3. Exportar CSV desde base de datos
# - Exporte de Scopus/WoS con Title + Abstract
# - Guarde como inFase1.csv en la raíz del proyecto

# 4. Ejecutar pipeline
python search_query_parser.py
python prompt_generator_criterios_v2.py
cp configuracion/generated_screening_criteria.json configuracion/config_screening_criteria.json
python screener_v2.py
```

## ⚠️ Campos Obligatorios vs Opcionales

### Obligatorios (el sistema no funcionará sin estos):
- ✅ `propuestaRevision.txt` con cadena de búsqueda
- ✅ `few_shot_examples.txt` con al menos 6-8 ejemplos
- ✅ `inFase1.csv` con columnas Title y Abstract

### Opcionales (recomendados):
- ⭕ `equipo.txt` (solo para documentación)

## 📊 Estimación de Tiempo

- **Completar propuestaRevision.txt**: 30-60 min
- **Completar equipo.txt**: 10-15 min
- **Completar few_shot_examples.txt**: 2-3 horas ⭐
  - Búsqueda preliminar: 30 min
  - Selección de ejemplos: 30 min
  - Clasificación manual: 60-90 min
  - Escribir justificaciones: 30-60 min
- **Preparar CSV**: 15-30 min

**Total**: ~3-5 horas la primera vez

## 💡 Consejos

1. **propuestaRevision.txt**:
   - Use su protocolo de revisión sistemática como base
   - La cadena de búsqueda debe ser la MISMA que usará en las bases de datos
   - Verifique sintaxis de operadores AND/OR

2. **few_shot_examples.txt**:
   - Use abstracts REALES de su búsqueda preliminar
   - Sea consistente en su estilo de justificación
   - Cite frases exactas del abstract entre "comillas"
   - Incluya ejemplos de TODOS los tipos de exclusión relevantes

3. **CSV**:
   - Elimine duplicados ANTES de procesar
   - Verifique que todos los abstracts son completos
   - Use codificación UTF-8

## 🆘 Ayuda

- **Guía completa**: Ver `../GUIA_USUARIO.md`
- **Problemas con CSV**: Ver `INSTRUCCIONES_CSV.txt`
- **Ejemplos reales**: Ver `../archivosIniciales/` (carpeta con ejemplos ya completados)

## 📝 Checklist de Completitud

Antes de ejecutar el pipeline, verifique:

- [ ] Copié las plantillas a `archivosIniciales/`
- [ ] Completé todos los campos `[COMPLETAR]` en propuestaRevision.txt
- [ ] Mi cadena de búsqueda está entre ` ``` `
- [ ] Completé al menos 8 ejemplos en few_shot_examples.txt
- [ ] Cada ejemplo tiene TITLE, ABSTRACT, DECISION, SCORE, JUSTIFICATION
- [ ] Las justificaciones citan frases específicas entre "comillas"
- [ ] Tengo mi archivo inFase1.csv con columnas Title y Abstract
- [ ] El CSV usa delimitador `;` y codificación UTF-8
- [ ] Eliminé duplicados del CSV
- [ ] Configuré mi API key en archivo `.env`

Si marcó todos los ítems, está listo para ejecutar el sistema.

---

**¿Siguientes pasos?**

Ver: `../GUIA_USUARIO.md` para instrucciones paso a paso del pipeline completo.
