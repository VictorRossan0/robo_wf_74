import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_acao(driver, xpath, acao):
    """
    Seleciona uma ação em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de ação.
    - acao (str): Ação a ser selecionada. Deve ser uma das: 'Alterar', 'Ativar', 'Desativar', 'Migrar'.

    Retorno:
    - True se a ação foi selecionada com sucesso, False caso contrário.
    """
    acoes_disponiveis = {
        "Alterar": "Alterar",
        "Ativar": "Ativar",
        "Desativar": "Desativar",
        "Migrar": "Migrar"
    }

    if acao not in acoes_disponiveis:
        logging.error(f"Ação '{acao}' não é válida.")
        return False

    descricao_acao = acoes_disponiveis[acao]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_acao}")
        campo_input.send_keys(descricao_acao)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para ação '{acao}': {e}")
        return False
