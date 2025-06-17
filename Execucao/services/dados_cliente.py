import time
from selenium.webdriver.common.by import By
from Execucao.novo_cliente import limpar_e_separar_endereco
from Execucao.services.espera_gif import espera_gif_carregamento
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.utils.preenchimento import preencher_campo_fantasia_2, preencher_campo_razao_2, preencher_cidade_2, preencher_endereco_2, preencher_uf_2
from selenium.common.exceptions import NoSuchElementException

def dados_cliente(driver, razao, cliente, endereco, uf, cidade):
    """
    Preenche e seleciona os dados do cliente no sistema via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - razao (str): Razão social do cliente.
    - cliente (str): Nome fantasia do cliente.
    - endereco (str): Endereço completo.
    - uf (str): Unidade Federativa.
    - cidade (str): Cidade.

    Retorno:
    - None
    """
    # Limpa e separa os componentes do endereço
    endereco_completo = limpar_e_separar_endereco(endereco)
    endereco_modificado = endereco_completo["endereco"]
    cidade = endereco_completo["cidade"]
    uf = endereco_completo["uf"]

    try:
        # Verifica se o botão "Dados Cliente" está presente
        dados_cliente_img = driver.find_element(By.XPATH, "//*[@id='BodyTop_pnlEsteira']/table/tbody/tr/td[4]/img")
        print('Botão "Dados Cliente" encontrado.')
        dados_cliente_img.click()

        espera_gif_carregamento(driver)

        # Preenche os campos do cliente
        print('Preenchendo campo Razão Social')
        preencher_campo_razao_2(driver, razao)

        print('Preenchendo campo Nome Fantasia')
        preencher_campo_fantasia_2(driver, cliente)

        print('Preenchendo campo Nome do Logradouro')
        preencher_endereco_2(driver, endereco_modificado)

        print('Preenchendo campo UF')
        preencher_uf_2(driver, uf)

        espera_gif_carregamento(driver)

        print('Preenchendo campo Cidade')
        preencher_cidade_2(driver, uf, cidade)

        # Clicar no botão Pesquisar
        botao_pesquisar = driver.find_element(By.ID, "MainContent_wucCadastroClientes1_btnBuscar")
        botao_pesquisar.click()

        espera_gif_carregamento(driver)
        time.sleep(5)

        try:
            mensagem_tabela = driver.find_element(
                By.XPATH, "//*[@id='MainContent_wucCadastroClientes1_grvClientes']/tbody/tr/td"
            )
            if "Nenhum Campo cadastrado." in mensagem_tabela.text:
                print("Nenhum cliente encontrado. Encerrando fluxo atual.")
                botao_sair = driver.find_element(By.XPATH, "//*[@id='MainContent_btnFechar']")
                botao_sair.click()
                print("Fluxo encerrado com sucesso.")
                return

            cliente_selecionado = driver.find_element(
                By.XPATH, "//*[@id='MainContent_wucCadastroClientes1_grvClientes']/tbody/tr[2]"
            )
            cliente_selecionado.click()

        except NoSuchElementException:
            print("Tabela de resultados indisponível ou elemento não encontrado.")

        tratar_alerta(driver)
        print("Cliente selecionado com sucesso.")

    except NoSuchElementException:
        # Caso o botão alternativo esteja presente
        try:
            botao_tabela_fixa = driver.find_element(By.XPATH, "//*[@id='spnExibeOculta']/img")
            print("Tabela fixa encontrada, pulando procedimento atual.")
            botao_tabela_fixa.click()
            # Aqui você pode adicionar os outros procedimentos que devem seguir
        except NoSuchElementException:
            print("Nenhum dos botões esperados foi encontrado.")
