import os
import asyncio
import logging
import Config.config  # Importa configuração de logging UTF-8
from Execucao.limpeza import limpar_diretorio, limpar_todos_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from Execucao.services.tratar_alerta import resetar_sistema_alertas
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load environment variables from the .env file (if present)
load_dotenv()

# Configurações - Modo Headless Ativado para Execução em Background
HEADLESS = False  # ATIVADO: Execução sem interface gráfica (funciona mesmo com tela bloqueada)
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080
# CONFIGURAÇÃO DE CASOS PARA TESTE:
# 3 casos = ~1-2 minutos (teste rápido)
# 50 casos = ~25 minutos (recomendado para teste)
# 100 casos = ~50 minutos (produção pequena)
# 200 casos = ~100 minutos (produção média)
# 500 casos = ~250 minutos (produção grande)
# Para processar todos os 4000+, execute múltiplas vezes ou aumente o limite
MAX_CASOS = 50   # TESTE: Configurado para teste com acompanhamento visual

async def executar_playwright():
    browser = None
    try:
        # Reset do sistema de alertas para nova execução
        resetar_sistema_alertas()
        
        async with async_playwright() as p:
            # Configurações otimizadas para modo headless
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
                f'--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}'
            ] if HEADLESS else []

            browser = await p.chromium.launch(
                headless=HEADLESS,
                channel="msedge",  # Usa Microsoft Edge
                args=browser_args
            )
            context = await browser.new_context(
                viewport={'width': WINDOW_WIDTH, 'height': WINDOW_HEIGHT},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            )
            page = await context.new_page()
            
            # Configurar handler de diálogos ANTES de qualquer operação
            from Execucao.services.tratar_alerta import tratar_alerta
            await tratar_alerta(page)
            
            limpar_todos_pycache()
            limpar_diretorio('Images')

            print("[LOGIN] Iniciando processo de login...")
            logging.info("[HEADLESS] Executando em modo headless - login iniciado")
            login_ok = await preencher_captcha_e_enviar(
                page, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF')
            )

            if login_ok:
                print("[SUCESSO] Login realizado com sucesso! Iniciando consulta...")
                logging.info("[HEADLESS] Login bem-sucedido - iniciando consulta")
                await fazer_consulta(page)
            else:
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
        logging.info("[HEADLESS] Executando em modo headless - sem interface gráfica")
        print("[HEADLESS] Modo headless ativo - acompanhe o progresso pelos logs")
    else:
        logging.info("[GUI] Executando em modo interface gráfica")
        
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
