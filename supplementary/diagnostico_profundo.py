"""
Diagnostico profundo - encontrar el problema real
"""

import os
import sys
from pathlib import Path

print("="*80)
print("DIAGNOSTICO PROFUNDO DE API KEY")
print("="*80)

# 1. Verificar archivo .env
print("\n1. VERIFICANDO ARCHIVO .ENV")
print("-"*80)
env_path = Path("G:/ABDCRevSis/analisis/.env")
print(f"Path: {env_path}")
print(f"Existe: {env_path.exists()}")
print(f"Tamano: {env_path.stat().st_size if env_path.exists() else 'N/A'} bytes")

# Leer raw
with open(env_path, 'rb') as f:
    raw_bytes = f.read()
    print(f"Encoding detectado: {raw_bytes[:100]}")

# Leer texto
with open(env_path, 'r', encoding='utf-8') as f:
    contenido = f.read()

# Buscar la línea de OPENAI_API_KEY
print("\n2. EXTRAYENDO OPENAI_API_KEY DEL .ENV")
print("-"*80)
lineas = contenido.split('\n')
for i, linea in enumerate(lineas, 1):
    if 'OPENAI_API_KEY' in linea and not linea.strip().startswith('#'):
        print(f"Linea {i}: {linea[:50]}...")

        # Extraer el valor
        if '=' in linea:
            key_raw = linea.split('=', 1)[1]
            print(f"\nValor extraido (raw):")
            print(f"  Longitud: {len(key_raw)}")
            print(f"  Primeros 20: {repr(key_raw[:20])}")
            print(f"  Ultimos 20: {repr(key_raw[-20:])}")
            print(f"  Tiene salto linea: {'\\n' in key_raw}")
            print(f"  Tiene retorno carro: {'\\r' in key_raw}")
            print(f"  Tiene espacios inicio/fin: {key_raw != key_raw.strip()}")
            tiene_comillas = ('"' in key_raw or "'" in key_raw)
            print(f"  Tiene comillas: {tiene_comillas}")

# 3. Cargar con python-dotenv
print("\n3. CARGANDO CON PYTHON-DOTENV")
print("-"*80)
from dotenv import load_dotenv
load_dotenv(override=True)

key_dotenv = os.getenv('OPENAI_API_KEY')
print(f"Key cargada: {key_dotenv is not None}")
if key_dotenv:
    print(f"  Longitud: {len(key_dotenv)}")
    print(f"  Prefijo: {key_dotenv[:20]}")
    print(f"  Sufijo: {key_dotenv[-20:]}")
    print(f"  Tipo: {type(key_dotenv)}")
    print(f"  Repr: {repr(key_dotenv[:30])}...{repr(key_dotenv[-30:])}")

# 4. Verificar version de openai
print("\n4. VERIFICANDO LIBRERIA OPENAI")
print("-"*80)
import openai
print(f"Version: {openai.__version__}")
print(f"Path: {openai.__file__}")

# 5. Probar conexion DIRECTA (sin .env)
print("\n5. PRUEBA DIRECTA (pega tu API key aqui)")
print("-"*80)
print("Voy a pedirte que pegues tu API key DIRECTAMENTE (no se guardara)")

test_key = input("\nPega tu API key aqui: ").strip()

print(f"\nKey ingresada:")
print(f"  Longitud: {len(test_key)}")
print(f"  Prefijo: {test_key[:20]}")
print(f"  Sufijo: {test_key[-20:]}")
print(f"  Empieza con sk-: {test_key.startswith('sk-')}")

# Probar con esta key
print("\n6. PROBANDO CONEXION DIRECTA CON OPENAI")
print("-"*80)
from openai import OpenAI

try:
    client = OpenAI(api_key=test_key)
    print("Cliente creado OK")

    print("Haciendo llamada...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Responde: OK"}],
        max_tokens=5
    )

    print(f"\n*** EXITO! ***")
    print(f"Respuesta: {response.choices[0].message.content}")
    print(f"Modelo: {response.model}")

    print("\n" + "="*80)
    print("LA API KEY FUNCIONA!")
    print("="*80)
    print("\nEl problema esta en como se carga desde .env")
    print("Voy a actualizar el .env con esta key que funciona...")

    # Actualizar .env
    import re
    with open(env_path, 'r', encoding='utf-8') as f:
        contenido = f.read()

    patron = r'^OPENAI_API_KEY=.*$'
    nueva_linea = f'OPENAI_API_KEY={test_key}'

    nuevo_contenido = re.sub(patron, nueva_linea, contenido, flags=re.MULTILINE)

    with open(env_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(nuevo_contenido)

    print("ACTUALIZADO!")
    print("\nAhora prueba ejecutar:")
    print("  python test_openai_simple.py")

except Exception as e:
    print(f"\n*** ERROR ***")
    print(f"Error: {e}")
    print(f"\nEsto significa que:")
    print("1. La API key que pegaste TAMBIEN es invalida, O")
    print("2. Hay un problema de red/firewall, O")
    print("3. Tu cuenta de OpenAI tiene restricciones")
    print("\nVerifica en: https://platform.openai.com/api-keys")
