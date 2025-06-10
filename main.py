import logging
from Execucao.limpeza import limpar_diretorio, limpar_todos_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from dotenv import load_dotenv
import os
from Config.config import obter_dados
from Execucao.executar_ativacao import executar_ativacao_completa

# Configurar logging para console e arquivo
log_file_path = "log_execucao.txt"

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file_path, mode='w'),
        logging.StreamHandler()
    ]
)

# Load environment variables from the .env file (if present)
load_dotenv()

def configurar_opcoes_edge():
    options = webdriver.EdgeOptions()
    options.add_argument('--headless')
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
        driver = preencher_captcha_e_enviar(driver, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF'))
        fazer_consulta(driver)
        dados = obter_dados()
        if not dados:
            logging.warning("Nenhum dado encontrado para processar.")
            return

        for registro in dados:
            try:
                logging.info(f"Processando registro ID {registro['id']}")
                resultado = executar_ativacao_completa(...)
                if resultado:
                    logging.info(f"Registro {registro['id']} processado com sucesso.")
                else:
                    logging.error(f"Falha ao processar registro {registro['id']}")
            except Exception:
                logging.exception(f"Erro ao processar registro {registro['id']}")

    except Exception:
        logging.exception(f"Erro inesperado no fluxo principal")

    finally:
        logging.info("Processamento finalizado.")
        if driver:
            driver.quit()

if __name__ == "__main__":
    main()
