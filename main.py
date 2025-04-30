from Execucao.limpeza import limpar_diretorio, limpar_pycache
from Execucao.login import preencher_captcha_e_enviar
from Execucao.consulta import fazer_consulta
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from dotenv import load_dotenv
import os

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
    options.add_argument('--disable-features=SmartScreen') # Opção para desativar o SmartScreen
    # options.add_argument('--start-maximized')
    return options

def iniciar_driver():
    caminho_driver_edge = os.getenv('CAMINHO_DRIVER_EDGE')
    edge_service = Service(caminho_driver_edge)
    edge_options = configurar_opcoes_edge()
    return webdriver.Edge(service=edge_service, options=edge_options)

if __name__ == "__main__":
    driver = None
    try:
        driver = iniciar_driver()
        limpar_pycache()
        limpar_diretorio('Images')
        driver = preencher_captcha_e_enviar(driver, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF'))
        fazer_consulta(driver)
    except Exception as e:
        print(f"Ocorreu um erro: {e}")
    finally:
        if driver:
            driver.quit()
