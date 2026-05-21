import os
# Definir variáveis de ambiente antes de qualquer import que carregue Keras/TensorFlow
# Evita logs informativos do TensorFlow e desativa oneDNN opcionalmente
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')  # 0=ALL, 1=INFO, 2=WARNING, 3=ERROR
os.environ.setdefault('TF_ENABLE_ONEDNN_OPTS', '0')  # desativa otimizações oneDNN (se necessário)
import asyncio
import logging
import Config.config  # Importa configuração de logging UTF-8
from Config.timeouts_otimizados import *  # Usar timeouts otimizados
from Execucao.limpeza import limpar_diretorio, limpar_todos_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from Execucao.services.tratar_alerta import resetar_sistema_alertas
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load environment variables from the .env file (if present)
load_dotenv()

# Configurações - Modo Headless ATIVADO para Teste em Background
HEADLESS = True  # ATIVADO: Execução sem interface gráfica (funciona mesmo com tela bloqueada)
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080
# CONFIGURAÇÃO DE CASOS PARA PRODUÇÃO:
# 3 casos = ~1-2 minutos (teste rápido)
# 5 casos = ~3-4 minutos (teste headless recomendado)
# 10 casos = ~5-8 minutos (teste mais abrangente)
# 50 casos = ~25 minutos (produção)
MAX_CASOS = 500   # PRODUÇÃO: Processamento otimizado com 500 casos por execução

async def executar_playwright():
    browser = None
    try:
        # Reset do sistema de alertas para nova execução
        resetar_sistema_alertas()
        
        async with async_playwright() as p:
            # Configurações OTIMIZADAS para modo headless
            browser_args = [
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-extensions',
                '--disable-infobars',
                '--disable-software-rasterizer',
                '--mute-audio',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding',
                '--disable-web-security',  # Para sistemas internos
                '--disable-features=VizDisplayCompositor',  # Estabilidade headless
                '--disable-ipc-flooding-protection',  # Performance
                '--disable-blink-features=AutomationControlled',  # Anti-detecção
                '--no-first-run',  # Primeira execução
                '--no-default-browser-check',  # Performance
                f'--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}'
            ] if HEADLESS else []

            browser = await p.chromium.launch(
                headless=HEADLESS,
                # channel="msedge",  # Temporariamente usando Chromium para teste headless
                args=browser_args,
                slow_mo=100 if HEADLESS else 0  # Pequeno delay entre ações em headless
            )
            context = await browser.new_context(
                viewport={'width': WINDOW_WIDTH, 'height': WINDOW_HEIGHT},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                ignore_https_errors=True,  # Para sistemas internos
                java_script_enabled=True
            )
            page = await context.new_page()
            
            # Configurar handler de diálogos ANTES de qualquer operação
            from Execucao.services.tratar_alerta import tratar_alerta
            await tratar_alerta(page)
            
            limpar_todos_pycache()
            limpar_diretorio('Images')

            if HEADLESS:
                print("[HEADLESS] ⚡ MODO HEADLESS ATIVO - Acompanhe pelo log.txt")
                print("[HEADLESS] 📊 Processando", MAX_CASOS, "casos em background...")
                logging.info("[HEADLESS] Modo headless ativado - execução em background iniciada")
            
            print("[LOGIN] Iniciando processo de login...")
            logging.info("[HEADLESS] Executando em modo headless - login iniciado")
            login_ok = await preencher_captcha_e_enviar(
                page, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF')
            )

            if login_ok:
                if HEADLESS:
                    print("[HEADLESS] ✅ Login bem-sucedido em modo headless!")
                    print("[HEADLESS] 🔄 Iniciando processamento dos casos...")
                print("[SUCESSO] Login realizado com sucesso! Iniciando consulta...")
                logging.info("[HEADLESS] Login bem-sucedido - iniciando consulta")
                await fazer_consulta(page)
                
                if HEADLESS:
                    print("[HEADLESS] ✅ Processamento concluído!")
                    print("[HEADLESS] 📋 Verifique o arquivo log.txt para detalhes completos")
            else:
                print("[ERRO] ❌ Login falhou em modo headless")
                logging.error("[ERRO] Login falhou. Encerrando execução.")
                logging.error("[HEADLESS] Falha no login em modo headless")
                
    except Exception as e:
        error_message = str(e)
        
        # Verifica se é erro de CAPTCHA
        if "CAPTCHA_ERROR" in error_message or "CAPTCHA_EXTRACTION_ERROR" in error_message:
            logging.error("[CRITICO] ERRO CRÍTICO DE CAPTCHA DETECTADO!")
            logging.error("[FINALIZANDO] EXECUÇÃO FINALIZADA DEVIDO A ERRO DE CAPTCHA")
            print("[ERRO] EXECUÇÃO INTERROMPIDA: Erro no CAPTCHA")
            
            # Fecha o navegador se ainda estiver aberto
            if browser:
                await browser.close()
                
            # Força encerramento
            import sys
            sys.exit(1)
            
        else:
            logging.exception(f"[ERRO] Erro inesperado durante execução: {e}")
            print(f"[ERRO] Erro inesperado durante execução: {e}")
            raise  # Re-lança outros erros
            
    finally:
        # Garante que o navegador seja fechado
        if browser:
            try:
                await browser.close()
            except:
                pass

def main():
    logging.info("[INICIO] Iniciando o robô de workflow 74.")
    
    if HEADLESS:
        print("=" * 60)
        print("🤖 ROBÔ WF 74 - MODO HEADLESS ATIVO")
        print("=" * 60)
        print(f"📊 Casos a processar: {MAX_CASOS}")
        print(f"📁 Log detalhado: log.txt")
        print(f"⏱️  Tempo estimado: ~{MAX_CASOS * 2} minutos")
        print("=" * 60)
        logging.info("[HEADLESS] Executando em modo headless - sem interface gráfica")
        logging.info(f"[HEADLESS] Configurado para processar {MAX_CASOS} casos")
    else:
        logging.info("[GUI] Executando em modo interface gráfica")
        print("[GUI] Modo visual ativo - acompanhe pela interface")
        
    try:
        asyncio.run(executar_playwright())
        logging.info("[SUCESSO] Processamento finalizado com sucesso.")

    except SystemExit as e:
        # Captura sys.exit() chamado por erro de CAPTCHA
        if e.code == 1:
            logging.error("[FINALIZANDO] EXECUÇÃO FINALIZADA: Erro de CAPTCHA")
            print("[ERRO] PROGRAMA ENCERRADO: Erro no CAPTCHA detectado")
        else:
            logging.error(f"[FINALIZANDO] EXECUÇÃO FINALIZADA: Código de saída {e.code}")

    except KeyboardInterrupt:
        logging.info("[AVISO] Execução interrompida pelo usuário (Ctrl+C)")
        print("[AVISO] Execução cancelada pelo usuário")

    except Exception as e:
        logging.exception(f"[ERRO] Erro inesperado no fluxo principal: {e}")
        print(f"[ERRO] Erro inesperado: {e}")

    finally:
        logging.info("[FINALIZADO] Processamento finalizado.")
        print("[FINALIZADO] Programa finalizado.")

if __name__ == "__main__":
    main()
