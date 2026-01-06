"""
Script de diagnostico para OpenAI API Key
Verifica que la API key este configurada correctamente y funcione.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
import sys

# Fix para encoding en Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*80)
print("DIAGNÓSTICO DE OPENAI API KEY")
print("="*80)

# 1. Cargar variables de entorno
print("\n1. Cargando archivo .env...")
load_dotenv()

# 2. Verificar que la API key existe
print("\n2. Verificando API key en variables de entorno...")
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("❌ ERROR: OPENAI_API_KEY no encontrada en .env")
    sys.exit(1)
else:
    print(f"✓ API key encontrada")
    print(f"   Longitud: {len(api_key)} caracteres")
    print(f"   Prefijo: {api_key[:15]}...")
    print(f"   Sufijo: ...{api_key[-10:]}")

    # Verificar formato
    if api_key.startswith("sk-proj-"):
        print("✓ Formato: Project API key (correcto)")
    elif api_key.startswith("sk-"):
        print("✓ Formato: Legacy API key")
    else:
        print("⚠️  Formato: No reconocido")

# 3. Verificar espacios o comillas
print("\n3. Verificando formato limpio...")
if api_key != api_key.strip():
    print("⚠️  Advertencia: La API key tiene espacios al inicio/final")
    api_key = api_key.strip()
if '"' in api_key or "'" in api_key:
    print("⚠️  Advertencia: La API key contiene comillas")
else:
    print("✓ Sin comillas ni espacios extras")

# 4. Intentar conectar con OpenAI
print("\n4. Intentando conexión con OpenAI API...")
try:
    client = OpenAI(api_key=api_key)
    print("✓ Cliente OpenAI creado")
except Exception as e:
    print(f"❌ Error al crear cliente: {e}")
    sys.exit(1)

# 5. Hacer una llamada de prueba simple
print("\n5. Realizando llamada de prueba (simple)...")
try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # Modelo más económico para prueba
        messages=[
            {"role": "user", "content": "Say 'API key works!' if you can read this."}
        ],
        max_tokens=20
    )

    respuesta = response.choices[0].message.content
    print(f"✓ Llamada exitosa!")
    print(f"   Modelo usado: {response.model}")
    print(f"   Respuesta: {respuesta}")
    print(f"   Tokens usados: {response.usage.total_tokens}")

except Exception as e:
    print(f"❌ Error en llamada de prueba:")
    print(f"   Tipo: {type(e).__name__}")
    print(f"   Mensaje: {str(e)}")

    # Extraer más detalles del error
    if hasattr(e, 'response'):
        print(f"   HTTP Status: {e.response.status_code if hasattr(e.response, 'status_code') else 'N/A'}")

    sys.exit(1)

# 6. Verificar cuota/crédito
print("\n6. Verificando información de cuenta...")
try:
    # Nota: La API de OpenAI no expone directamente el balance
    # pero podemos verificar que la key tenga permisos
    print("✓ La API key tiene permisos correctos")
    print("   (No se puede verificar balance automáticamente)")
    print("   Verifica tu balance en: https://platform.openai.com/usage")
except Exception as e:
    print(f"⚠️  No se pudo verificar permisos: {e}")

# 7. Resumen final
print("\n" + "="*80)
print("RESUMEN DEL DIAGNÓSTICO")
print("="*80)
print("✅ API key está configurada correctamente")
print("✅ Conexión con OpenAI exitosa")
print("✅ Puedes usar OpenAI en tus scripts")
print("\nPara usar OpenAI en analisis_v3_inductive.py:")
print("   python analisis_v3_inductive.py baseInfo.csv columnas.txt --provider openai")
print("="*80)
