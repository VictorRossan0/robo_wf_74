import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_unidade_negocio(driver, xpath, unidade_negocio):
    """
    Seleciona a unidade de negócio em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de unidade de negócio.
    - unidade_negocio (str): Unidade de negócio a ser selecionada.

    Retorno:
    - True se a unidade foi selecionada com sucesso, False caso contrário.
    """
    unidade_negocios_disponiveis = {
        "Empresarial": "Empresarial",
        "Pessoal": "Pessoal",
        "TELMEX": "TELMEX"
    }

    if unidade_negocio not in unidade_negocios_disponiveis:
        logging.error(f"Unidade de Negócio '{unidade_negocio}' não é válida.")
        return False

    descricao_unidade = unidade_negocios_disponiveis[unidade_negocio]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_unidade}")
        campo_input.send_keys(descricao_unidade)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para unidade de negócio '{unidade_negocio}': {e}")
        return False
