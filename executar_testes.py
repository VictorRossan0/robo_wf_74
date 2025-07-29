#!/usr/bin/env python
"""
Script para executar testes do projeto robo_wf_74 com Playwright
"""
import subprocess
import sys
import os


def executar_testes():
    """Executa os testes do projeto"""
    print("🧪 Executando testes do projeto robo_wf_74")
    print("=" * 50)
    
    # Garantir que estamos no diretório correto
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Comandos de teste
    comandos = [
        {
            "nome": "Testes de Smoke - Conversão Selenium->Playwright",
            "comando": [
                sys.executable, "-m", "pytest", 
                "tests/test_conversao_smoke.py", 
                "-v", 
                "--tb=short",
                "--asyncio-mode=auto",
                "-m", "selenium_converted"
            ]
        },
        {
            "nome": "Testes Unitários",
            "comando": [
                sys.executable, "-m", "pytest",
                "tests/test_utilidades_playwright.py",
                "-v",
                "--tb=short",
                "--asyncio-mode=auto", 
                "-m", "unit"
            ]
        },
        {
            "nome": "Testes Playwright (com navegador)",
            "comando": [
                sys.executable, "-m", "pytest",
                "tests/test_utilidades_playwright.py",
                "-v",
                "--tb=short",
                "--asyncio-mode=auto",
                "-m", "playwright"
            ]
        },
        {
            "nome": "Todos os testes básicos",
            "comando": [
                sys.executable, "-m", "pytest",
                "tests/",
                "-v",
                "--asyncio-mode=auto"
            ]
        }
    ]
    
    # Criar diretório de relatórios se não existir
    os.makedirs("reports", exist_ok=True)
    
    resultados = []
    
    for i, teste in enumerate(comandos, 1):
        print(f"\n{i}. {teste['nome']}")
        print("-" * len(f"{i}. {teste['nome']}"))
        
        try:
            resultado = subprocess.run(
                teste['comando'],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutos timeout
            )
            
            if resultado.returncode == 0:
                print("[SUCESSO] PASSOU")
                resultados.append((teste['nome'], "PASSOU"))
            else:
                print("[ERRO] FALHOU")
                print("STDOUT:", resultado.stdout[-500:])  # Últimas 500 chars
                print("STDERR:", resultado.stderr[-500:])  # Últimas 500 chars
                resultados.append((teste['nome'], "FALHOU"))
                
        except subprocess.TimeoutExpired:
            print("[TIMEOUT] TIMEOUT")
            resultados.append((teste['nome'], "TIMEOUT"))
        except Exception as e:
            print(f"💥 ERRO: {e}")
            resultados.append((teste['nome'], f"ERRO: {e}"))
    
    # Resumo
    print("\n" + "=" * 50)
    print("[RELATORIO] RESUMO DOS TESTES")
    print("=" * 50)
    
    for nome, status in resultados:
        emoji = "[SUCESSO]" if status == "PASSOU" else "[ERRO]"
        print(f"{emoji} {nome}: {status}")
    
    # Estatísticas
    passou = sum(1 for _, status in resultados if status == "PASSOU")
    total = len(resultados)
    print(f"\n[CRESCIMENTO] {passou}/{total} conjuntos de testes passaram")
    
    if passou == total:
        print("[CELEBRACAO] Todos os testes passaram!")
        return 0
    else:
        print("[AVISO] Alguns testes falharam. Verifique os logs acima.")
        return 1


if __name__ == "__main__":
    sys.exit(executar_testes())
