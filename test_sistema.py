#!/usr/bin/env python3
"""
🧪 Script de prueba para verificar que el sistema está configurado correctamente
Verifica: Ollama, YOLOv8, Firebase, y endpoints
"""

import sys
import os
from pathlib import Path

# Agregar backend al path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

def test_ollama():
    """Verifica que Ollama está disponible"""
    print("\n🧠 Probando OLLAMA...")
    try:
        from sistema_experto.conversacional import conversador
        
        respuesta = conversador.generar_respuesta("Hola, ¿estás funcionando?")
        
        if respuesta.get('exito'):
            print(f"   ✓ Ollama respondió: {respuesta['respuesta'][:50]}...")
            return True
        else:
            print(f"   ✗ Error Ollama: {respuesta.get('respuesta')}")
            return False
    except Exception as e:
        print(f"   ✗ Error importando Ollama: {e}")
        return False

def test_yolo():
    """Verifica que YOLOv8 está disponible"""
    print("\n👁️ Probando YOLOv8...")
    try:
        from sistema_experto.vision import analizador_visual
        
        if analizador_visual.cargado:
            print(f"   ✓ YOLOv8 cargado: {analizador_visual.modelo}")
            return True
        else:
            print("   ✗ YOLOv8 no está cargado")
            return False
    except Exception as e:
        print(f"   ✗ Error importando YOLOv8: {e}")
        return False

def test_firebase():
    """Verifica conexión a Firebase"""
    print("\n🔥 Probando Firebase...")
    try:
        from firebase_config import USE_FIREBASE, FIREBASE_CONFIG
        
        if USE_FIREBASE:
            from firebase_db import firebase_db
            
            if firebase_db._initialized:
                print("   ✓ Firebase inicializado correctamente")
                return True
            else:
                print("   ◆ Firebase NO inicializado (fallback a SQLite)")
                return False
        else:
            print("   ◆ Firebase deshabilitado en .env - usando SQLite")
            return True
    except Exception as e:
        print(f"   ✗ Error Firebase: {e}")
        return False

def test_motor_experto():
    """Verifica el motor experto"""
    print("\n⚙️ Probando Motor Experto...")
    try:
        from sistema_experto.motor import procesar_consulta
        
        resultado = procesar_consulta("La planta está débil con manchas negras")
        
        if resultado.get('exito'):
            sintomas = resultado.get('sintomas_detectados', [])
            diagnosticos = resultado.get('diagnosticos', [])
            print(f"   ✓ Motor experto funcionando")
            print(f"     - Síntomas detectados: {len(sintomas)}")
            print(f"     - Diagnósticos: {len(diagnosticos)}")
            if diagnosticos:
                print(f"       → {diagnosticos[0].get('nombre')}")
            return True
        else:
            print("   ✗ Motor experto error")
            return False
    except Exception as e:
        print(f"   ✗ Error motor experto: {e}")
        return False

def test_flask_app():
    """Verifica que la app Flask está bien configurada"""
    print("\n🌐 Probando Configuración Flask...")
    try:
        os.chdir(os.path.join(os.path.dirname(__file__), 'backend'))
        from app import app
        
        print("   ✓ Flask app cargada correctamente")
        
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code in [200, 302]:  # 302 para redirect a login
                print("   ✓ Servidor responde correctamente")
                return True
            else:
                print(f"   ✗ Error HTTP: {response.status_code}")
                return False
    except Exception as e:
        print(f"   ✗ Error Flask: {e}")
        return False

def test_env_vars():
    """Verifica variables de entorno"""
    print("\n📋 Verificando Variables de Entorno...")
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(__file__), 'backend', '.env'))
        
        vars_obligatorias = [
            'OLLAMA_URL',
            'OLLAMA_MODEL',
            'JWT_SECRET_KEY'
        ]
        
        vars_firebase = [
            'FIREBASE_PROJECT_ID',
            'FIREBASE_DATABASE_URL',
            'FIREBASE_API_KEY'
        ]
        
        print("   Obligatorias:")
        for var in vars_obligatorias:
            valor = os.getenv(var)
            if valor:
                print(f"     ✓ {var} configurada")
            else:
                print(f"     ✗ {var} NO configurada")
        
        print("\n   Firebase (opcional si usas SQL):")
        firebase_ok = 0
        for var in vars_firebase:
            valor = os.getenv(var)
            if valor:
                print(f"     ✓ {var} configurada")
                firebase_ok += 1
            else:
                print(f"     ◆ {var} vacía")
        
        return firebase_ok >= 2 or firebase_ok == 0  # OK si todas o ninguna
    except Exception as e:
        print(f"   ✗ Error .env: {e}")
        return False

def main():
    """Ejecuta todos los tests"""
    print("=" * 60)
    print("🧪 SISTEMA EXPERTO DE PLAGAS - VERIFICACIÓN DE INSTALACIÓN")
    print("=" * 60)
    
    tests = [
        ("Variables de entorno", test_env_vars),
        ("Motor experto", test_motor_experto),
        ("YOLOv8 (Visión)", test_yolo),
        ("Ollama (Conversación)", test_ollama),
        ("Firebase", test_firebase),
        ("Flask App", test_flask_app),
    ]
    
    resultados = {}
    for nombre, test_func in tests:
        try:
            resultados[nombre] = test_func()
        except Exception as e:
            print(f"Error en {nombre}: {e}")
            resultados[nombre] = False
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN")
    print("=" * 60)
    
    total = len(resultados)
    exitosos = sum(1 for v in resultados.values() if v)
    
    for nombre, resultado in resultados.items():
        status = "✓" if resultado else "✗"
        print(f"{status} {nombre}")
    
    print("-" * 60)
    print(f"Resultado: {exitosos}/{total} componentes OK")
    
    if exitosos == total:
        print("\n✅ ¡TODO ESTÁ CONFIGURADO! Ejecuta: python backend/app.py")
        return 0
    elif exitosos >= 4:
        print("\n⚠️ Faltan algunos componentes opcionales. Puedes ejecutar así:")
        print("   python backend/app.py")
        return 0
    else:
        print("\n❌ Hay problemas. Revisa la GUIA_INSTALACION.md")
        return 1

if __name__ == '__main__':
    sys.exit(main())
