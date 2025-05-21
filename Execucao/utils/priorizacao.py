import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_priorizacao(driver, xpath, priorizacao):
    """
    Seleciona uma priorização em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de priorização.
    - priorizacao (str): Prioridade a ser selecionada.

    Retorno:
    - True se a priorização foi selecionada com sucesso, False caso contrário.
    """
    priorizacoes_disponiveis = {
        "Normal": "Normal",
        "Atendimento Anatel": "Atendimento Anatel",
        "EILD Normal": "EILD Normal",
        "EILD Especial": "EILD Especial",
        "Interligação": "Interligação",
        "P0": "P0",
        "P-1": "P-1"
    }

    if priorizacao not in priorizacoes_disponiveis:
        logging.error(f"Prioridade '{priorizacao}' não é válida.")
        return False

    descricao_priorizacao = priorizacoes_disponiveis[priorizacao]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_priorizacao}")
        campo_input.send_keys(descricao_priorizacao)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo de priorização: {e}")
        return False
