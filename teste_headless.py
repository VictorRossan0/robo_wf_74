#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TESTE HEADLESS MODE - Robô WF 74
Executa um teste completo do sistema em modo headless para validação.
"""

import asyncio
import logging
import time
from datetime import datetime
import os
import sys

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import executar_playwright

def setup_test_logging():
    """Configura logging específico para teste headless"""
    log_filename = f"teste_headless_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return log_filename

def print_header():
    """Exibe cabeçalho do teste"""
    print("=" * 70)
    print("🧪 TESTE HEADLESS MODE - ROBÔ WF 74")
    print("=" * 70)
    print(f"📅 Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"🔧 Modo: HEADLESS (sem interface gráfica)")
    print(f"📊 Casos para teste: 5")
    print(f"⏱️  Tempo estimado: ~10-15 minutos")
    print("=" * 70)

def print_instructions():
    """Exibe instruções para o teste"""
    print("\n📋 INSTRUÇÕES PARA O TESTE:")
    print("1. ✅ Certifique-se que as variáveis do .env estão corretas")
    print("2. ✅ Verifique se há dados no banco MySQL")
    print("3. ✅ O teste executará em background (sem janela)")
    print("4. ✅ Monitore o progresso pelos logs abaixo")
    print("5. ✅ Ao final, verificar se os casos foram processados\n")

def monitor_progress():
    """Monitora progresso do teste"""
    print("🔄 INICIANDO TESTE HEADLESS...\n")
    start_time = time.time()
    
    print("[INFO] Sistema executando em background...")
    print("[INFO] Logs detalhados sendo salvos em:", log_filename)
    print("[INFO] Acompanhe o progresso abaixo:\n")
    
    return start_time

async def run_headless_test():
    """Executa o teste headless"""
    try:
        print("[TESTE] 🚀 Iniciando execução em modo headless...")
        logging.info("[TESTE] Teste headless iniciado")
        
        # Executa o sistema principal
        await executar_playwright()
        
        print("[TESTE] ✅ Execução headless concluída com sucesso!")
        logging.info("[TESTE] Teste headless concluído com sucesso")
        return True
        
    except Exception as e:
        print(f"[TESTE] ❌ Erro durante execução headless: {e}")
        logging.error(f"[TESTE] Erro durante teste headless: {e}")
        return False

def print_results(success, start_time, log_filename):
    """Exibe resultados do teste"""
    end_time = time.time()
    duration = end_time - start_time
    
    print("\n" + "=" * 70)
    print("📊 RESULTADOS DO TESTE HEADLESS")
    print("=" * 70)
    print(f"⏱️  Tempo total: {duration:.2f} segundos ({duration/60:.1f} minutos)")
    print(f"🎯 Status: {'✅ SUCESSO' if success else '❌ FALHA'}")
    print(f"📋 Log detalhado: {log_filename}")
    print(f"📁 Log principal: log.txt")
    
    if success:
        print("\n🎉 TESTE HEADLESS CONCLUÍDO COM SUCESSO!")
        print("✅ O sistema está funcionando corretamente em modo headless")
        print("✅ Você pode usar o modo headless em produção")
    else:
        print("\n⚠️  TESTE HEADLESS COM PROBLEMAS")
        print("❌ Verifique os logs para identificar problemas")
        print("❌ Teste primeiro em modo visual (HEADLESS=False)")
    
    print("=" * 70)

def main():
    """Função principal do teste"""
    global log_filename
    
    # Configurar logging
    log_filename = setup_test_logging()
    
    # Verificar se está configurado para headless
    from main import HEADLESS, MAX_CASOS
    if not HEADLESS:
        print("❌ ERRO: main.py não está configurado para HEADLESS=True")
        print("✅ Configure HEADLESS=True no main.py antes de executar este teste")
        return
    
    if MAX_CASOS > 10:
        print(f"⚠️  AVISO: MAX_CASOS={MAX_CASOS} pode ser muito para teste rápido")
        print("✅ Para testes rápidos, considere MAX_CASOS=5 temporariamente")
    
    # Exibir informações do teste
    print_header()
    print_instructions()
    
    # Aguardar confirmação
    input("🔄 Pressione ENTER para iniciar o teste headless...")
    
    # Monitorar progresso
    start_time = monitor_progress()
    
    # Executar teste
    try:
        success = asyncio.run(run_headless_test())
    except KeyboardInterrupt:
        print("\n[TESTE] ⏹️  Teste interrompido pelo usuário")
        success = False
    except Exception as e:
        print(f"\n[TESTE] ❌ Erro inesperado: {e}")
        success = False
    
    # Exibir resultados
    print_results(success, start_time, log_filename)

if __name__ == "__main__":
    main()
