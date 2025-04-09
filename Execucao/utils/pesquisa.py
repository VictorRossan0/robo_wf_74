import time
from selenium.webdriver.support.ui import Select
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento

def preencher_pesquisa(driver, cod_cir):
    # Preenchimento dos campos para pesquisa
    elemento_pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_ddlCampoPesquisa_0"]', driver)

    elemento_pesquisar.click()
    print("Click em 'Pesquisar Por'")

    select_pesquisar = Select(elemento_pesquisar)
    select_pesquisar.select_by_value('576_String_Cod. CIR 1')
    print("Selecionando a Cod. CIR 1")

    espera_gif_carregamento(driver)

    elemento_input = espera_elemento_selecionavel(
        '//*[@id="MainContent_txtValor_0"]', driver)

    elemento_input.click()
    print("Click em 'Input'")

    # Enviar informações para o campo de entrada
    elemento_input.clear()
    elemento_input.send_keys(str(cod_cir))

    pesquisar = espera_elemento_selecionavel(
        '//*[@id="MainContent_btnPesquisarBS"]', driver)
    pesquisar.click()

    espera_gif_carregamento(driver)

    time.sleep(5)  # Espera adicional após a pesquisa
