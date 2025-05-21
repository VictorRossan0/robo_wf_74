import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_responsavel(driver, xpath, responsavel):
    """
    Seleciona o responsável em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de responsável.
    - responsavel (str): Responsável a ser selecionado.

    Retorno:
    - True se o responsável foi selecionado com sucesso, False caso contrário.
    """
    responsaveis_disponiveis = {
        "Agendamento": "Agendamento",
        "Coordenação": "Coordenação",
        "Outros": "Outros"
    }
    
    if responsavel not in responsaveis_disponiveis:
        logging.error(f"Responsável '{responsavel}' não é válido.")
        return False

    descricao_responsavel = responsaveis_disponiveis[responsavel]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_responsavel}")
        campo_input.send_keys(descricao_responsavel)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para responsável '{responsavel}': {e}")
        return False
