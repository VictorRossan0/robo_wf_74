import time
import logging
from selenium.webdriver.support.ui import Select
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento

def preencher_pesquisa(driver, cod_cir):
    """
    Preenche e executa a pesquisa pelo código CIR no sistema via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - cod_cir (str): Código CIR a ser pesquisado.
    """
    elemento_pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_ddlCampoPesquisa_0"]', driver)
    if elemento_pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_ddlCampoPesquisa_0\"])")
        return False

    elemento_pesquisar.click()
    logging.info("Click em 'Pesquisar Por'")

    select_pesquisar = Select(elemento_pesquisar)
    select_pesquisar.select_by_value('576_String_Cod. CIR 1')
    logging.info("Selecionando a Cod. CIR 1")

    espera_gif_carregamento(driver)

    elemento_input = espera_elemento_selecionavel(
        '//*[@id="MainContent_txtValor_0"]', driver)
    if elemento_input is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_txtValor_0\"])")
        return False

    elemento_input.click()
    logging.info("Click em 'Input'")

    elemento_input.clear()
    elemento_input.send_keys(str(cod_cir))

    pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_btnPesquisarBS"]', driver)
    if pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_btnPesquisarBS\"])")
        return False

    pesquisar.click()
    logging.info("Click em 'Pesquisar'")

    espera_gif_carregamento(driver)
    return True
