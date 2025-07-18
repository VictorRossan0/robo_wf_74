import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Opcional

import logging
from Execucao.limpeza import limpar_diretorio, limpar_todos_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from dotenv import load_dotenv
import tensorflow as tf
import warnings

# Load environment variables from the .env file (if present)
load_dotenv()

warnings.filterwarnings("ignore", category=UserWarning, module="keras")

def configurar_opcoes_edge():
    options = webdriver.EdgeOptions()
    # options.add_argument('--headless')
    options.add_argument('--disable-gpu')  # Desativa aceleração de hardware
    options.add_argument('--disable-dev-shm-usage')  # Reduz uso de memória compartilhada
    options.add_argument('--no-sandbox')  # Evita restrições de sandbox
    options.add_argument('--disable-extensions')  # Desativa extensões do navegador
    options.add_argument('--disable-usb-discovery')  # Ignora logs relacionados ao USB
    options.add_argument('--disable-features=SmartScreen')  # Opção para desativar o SmartScreen
    
    # Configuração de tamanho da janela
    options.add_argument("window-size=1920x1080")

    # Simular um navegador "normal" (evitar bloqueios por automação)
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')

    return options

def iniciar_driver():
    caminho_driver_edge = os.getenv('CAMINHO_DRIVER_EDGE')
    edge_service = Service(caminho_driver_edge)
    edge_options = configurar_opcoes_edge()
    return webdriver.Edge(service=edge_service, options=edge_options)

def main():
    logging.info("Iniciando o robô de workflow 74.")

    driver = None
    try:
        driver = iniciar_driver()
        limpar_todos_pycache()
        limpar_diretorio('Images')
        
        # Login no sistema
        driver = preencher_captcha_e_enviar(driver, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF'))
        
        # Só continua se o login foi bem-sucedido
        if driver is not None:
            fazer_consulta(driver)
        else:
            logging.info("Login falhou ou CAPTCHA inválido. Encerrando execução.")

    except Exception:
        logging.exception("Erro inesperado no fluxo principal")

    finally:
        logging.info("Processamento finalizado.")
        if driver:
            driver.quit()

if __name__ == "__main__":
    main()
