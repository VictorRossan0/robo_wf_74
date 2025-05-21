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
    # Preenchimento dos campos para pesquisa
    elemento_pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_ddlCampoPesquisa_0"]', driver)

    elemento_pesquisar.click()
    logging.info("Click em 'Pesquisar Por'")

    select_pesquisar = Select(elemento_pesquisar)
    select_pesquisar.select_by_value('576_String_Cod. CIR 1')
    logging.info("Selecionando a Cod. CIR 1")

    espera_gif_carregamento(driver)

    elemento_input = espera_elemento_selecionavel(
        '//*[@id="MainContent_txtValor_0"]', driver)

    elemento_input.click()
    logging.info("Click em 'Input'")

    # Enviar informações para o campo de entrada
    elemento_input.clear()
    elemento_input.send_keys(str(cod_cir))

    pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_btnPesquisarBS"]', driver)
    pesquisar.click()
    logging.info("Click em 'Pesquisar'")

    espera_gif_carregamento(driver)

    # Evite usar sleep fixo, prefira waits explícitos.
    # time.sleep(5)
