import os
import asyncio
import logging
from Execucao.limpeza import limpar_diretorio, limpar_todos_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load environment variables from the .env file (if present)
load_dotenv()

# Configurações
HEADLESS = False  # Mude para False se quiser ver o navegador
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080

async def executar_playwright():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=HEADLESS,
            channel="msedge"  # Usa Microsoft Edge
        )
        context = await browser.new_context(
            viewport={'width': WINDOW_WIDTH, 'height': WINDOW_HEIGHT},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        page = await context.new_page()
        limpar_todos_pycache()
        limpar_diretorio('Images')

        login_ok = await preencher_captcha_e_enviar(
            page, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF')
        )

        if login_ok:
            await fazer_consulta(page)
        else:
            logging.info("Login falhou ou CAPTCHA inválido. Encerrando execução.")

        await browser.close()

def main():
    logging.info("Iniciando o robô de workflow 74.")
    try:
        asyncio.run(executar_playwright())
    except Exception:
        logging.exception("Erro inesperado no fluxo principal")
    finally:
        logging.info("Processamento finalizado.")

if __name__ == "__main__":
    main()
