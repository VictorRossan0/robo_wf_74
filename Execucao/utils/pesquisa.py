import time
import logging
import asyncio
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento

async def preencher_pesquisa(page, cod_cir):
    """
    Preenche e executa a pesquisa pelo código CIR no sistema via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - cod_cir (str): Código CIR a ser pesquisado.
    """
    elemento_pesquisar = await espera_elemento_selecionavel(
        'xpath=//*[@id="MainContent_ddlCampoPesquisa_0"]', page)
    if elemento_pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (xpath=//*[@id=\"MainContent_ddlCampoPesquisa_0\"])")
        return False

    await elemento_pesquisar.click()
    logging.info("Click em 'Pesquisar Por'")

    await elemento_pesquisar.select_option(value='576_String_Cod. CIR 1')
    logging.info("Selecionando a Cod. CIR 1")

    await espera_gif_carregamento(page)

    elemento_input = await espera_elemento_selecionavel(
        'xpath=//*[@id="MainContent_txtValor_0"]', page)
    if elemento_input is None:
        logging.error("Erro ao esperar elemento selecionável (xpath=//*[@id=\"MainContent_txtValor_0\"])")
        return False

    await elemento_input.click()
    logging.info("Click em 'Input'")

    await elemento_input.clear()
    await elemento_input.fill(str(cod_cir))

    pesquisar = await espera_elemento_selecionavel(
        'xpath=//*[@id="MainContent_btnPesquisarBS"]', page)
    if pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (xpath=//*[@id=\"MainContent_btnPesquisarBS\"])")
        return False

    await pesquisar.click()
    logging.info("Click em 'Pesquisar'")

    await espera_gif_carregamento(page)
    return True
