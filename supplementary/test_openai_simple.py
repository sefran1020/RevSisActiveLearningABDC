"""
Test simple de OpenAI API - Formato correcto 2024
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# Cargar .env
load_dotenv()

print("="*60)
print("TEST OPENAI API - FORMATO CORRECTO")
print("="*60)

# Obtener API key
api_key = os.getenv("OPENAI_API_KEY")
print(f"\n1. API Key: {api_key[:20]}...{api_key[-10:]}")
print(f"   Longitud: {len(api_key)} caracteres")

# Crear cliente
print("\n2. Creando cliente OpenAI...")
client = OpenAI(api_key=api_key)
print("   Cliente creado OK")

# OPCIÓN 1: API Chat Completions (FORMATO ESTÁNDAR)
print("\n3. Probando Chat Completions API (formato estándar)...")
try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # Modelo real y económico
        messages=[
            {"role": "user", "content": "Di solo: FUNCIONA"}
        ],
        max_tokens=10
    )

    resultado = response.choices[0].message.content
    print(f"   ✓ ÉXITO!")
    print(f"   Respuesta: {resultado}")
    print(f"   Modelo: {response.model}")
    print(f"   Tokens: {response.usage.total_tokens}")

except Exception as e:
    print(f"   ✗ ERROR: {e}")
    print(f"\n   Detalles del error:")
    print(f"   - Tipo: {type(e).__name__}")
    if hasattr(e, 'response'):
        print(f"   - Status: {getattr(e.response, 'status_code', 'N/A')}")

    # Intentar obtener más info
    print(f"\n   Posibles causas:")
    print(f"   1. API key inválida o revocada")
    print(f"   2. Sin crédito en la cuenta")
    print(f"   3. Restricciones de permisos")
    print(f"\n   Verifica en: https://platform.openai.com/api-keys")
    print(f"   Balance: https://platform.openai.com/usage")

print("\n" + "="*60)
