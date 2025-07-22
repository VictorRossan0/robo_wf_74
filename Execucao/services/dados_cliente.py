import asyncio
from Execucao.novo_cliente import limpar_e_separar_endereco
from Execucao.services.espera_gif import espera_gif_carregamento
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.utils.preenchimento import preencher_campo_fantasia_2, preencher_campo_razao_2, preencher_cidade_2, preencher_endereco_2, preencher_uf_2

async def dados_cliente(page, razao, cliente, endereco, uf, cidade):
    """
    Preenche e seleciona os dados do cliente no sistema via Playwright.

    Parâmetros:
    - page: Page do Playwright.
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
        dados_cliente_img = await page.wait_for_selector('xpath=//*[@id="BodyTop_pnlEsteira"]/table/tbody/tr/td[4]/img', timeout=10000)
        if dados_cliente_img:
            print('Botão "Dados Cliente" encontrado.')
            await dados_cliente_img.click()

            await espera_gif_carregamento(page)

            # Preenche os campos do cliente
            print('Preenchendo campo Razão Social')
            await preencher_campo_razao_2(page, razao)

            print('Preenchendo campo Nome Fantasia')
            await preencher_campo_fantasia_2(page, cliente)

            print('Preenchendo campo Nome do Logradouro')
            await preencher_endereco_2(page, endereco_modificado)

            print('Preenchendo campo UF')
            await preencher_uf_2(page, uf)

            await espera_gif_carregamento(page)

            print('Preenchendo campo Cidade')
            await preencher_cidade_2(page, uf, cidade)

            # Clicar no botão Pesquisar
            botao_pesquisar = await page.wait_for_selector('#MainContent_wucCadastroClientes1_btnBuscar', timeout=10000)
            if botao_pesquisar:
                await botao_pesquisar.click()

            await espera_gif_carregamento(page)
            await asyncio.sleep(5)

            try:
                # Verifica se há mensagem de "Nenhum Campo cadastrado"
                mensagem_tabela = await page.query_selector('xpath=//*[@id="MainContent_wucCadastroClientes1_grvClientes"]/tbody/tr/td')
                
                if mensagem_tabela:
                    texto_mensagem = await mensagem_tabela.text_content()
                    if "Nenhum Campo cadastrado." in texto_mensagem:
                        print("Nenhum cliente encontrado. Encerrando fluxo atual.")
                        botao_sair = await page.wait_for_selector('xpath=//*[@id="MainContent_btnFechar"]', timeout=10000)
                        if botao_sair:
                            await botao_sair.click()
                        print("Fluxo encerrado com sucesso.")
                        return

                # Tenta selecionar o primeiro cliente da lista
                cliente_selecionado = await page.query_selector('xpath=//*[@id="MainContent_wucCadastroClientes1_grvClientes"]/tbody/tr[2]')
                if cliente_selecionado:
                    await cliente_selecionado.click()
                    print("Cliente selecionado com sucesso.")
                else:
                    print("Nenhum cliente encontrado na tabela de resultados.")

            except Exception as e:
                print(f"Erro ao processar tabela de resultados: {e}")

            await tratar_alerta(page)
            
        else:
            print('Botão "Dados Cliente" não encontrado.')

    except Exception:
        # Caso o botão alternativo esteja presente
        try:
            botao_tabela_fixa = await page.query_selector('xpath=//*[@id="spnExibeOculta"]/img')
            if botao_tabela_fixa:
                print("Tabela fixa encontrada, pulando procedimento atual.")
                await botao_tabela_fixa.click()
                # Aqui você pode adicionar os outros procedimentos que devem seguir
            else:
                print("Nenhum dos botões esperados foi encontrado.")
        except Exception as e:
            print(f"Erro ao tentar usar botão alternativo: {e}")
