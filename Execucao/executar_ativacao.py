import logging
import asyncio
import traceback
from Config.config import atualizar_observacao
from Execucao.services.dados_cliente import dados_cliente
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
from Execucao.utils.preenchimento import (
    preencher_acao, preencher_atividade, preencher_campo_cir, preencher_pabx,
    preencher_ponta, preencher_campo_solid, preencher_oe, preencher_ots,
    preencher_priorizacao, preencher_designacao, preencher_responsavel,
    preencher_servico, preencher_tecnologia, preencher_velocidade,
    preencher_cm, preencher_agendamento_asta, preencher_proprietario,
    preencher_unidade_negocio, clicar_salvar_avancar, proximo_status)

async def executar_ativacao_completa(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):

    logging.info('Início da lógica do preenchimento da ativação')

    # Chamando a função de pré-ativação
    success_condition_pre, numero_projeto_atualizado = await abrir_pre_ativacao(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

    if not success_condition_pre:
        logging.error("Falha na pré-ativação. Cancelando o processo.")
        return False

    # Após a pré-ativação, inicia a ativação
    success_condition_ativacao, numero_projeto_final = await ativacao(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

    if not success_condition_ativacao:
        logging.error("Falha na ativação. Cancelando o processo.")
        return False

    # Atualiza a observação no banco de dados com os números do projeto
    novaobs_atualizada = f"Pré-Ativação: {numero_projeto_atualizado}, Ativação: {numero_projeto_final}"
    atualizar_observacao(id, novaobs_atualizada)

    # Mensagem de confirmação
    logging.info(f"Números do projeto registrados na observação: {numero_projeto_atualizado} (Pré-Ativação) e {numero_projeto_final} (Ativação).")
    logging.info('Processo de ativação concluído com sucesso.')

    return True


async def abrir_pre_ativacao(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):
    
    success_condition_pre = True

    # Para novos projetos
    try:
        if aberturaNovoProjeto == True:  # Verifica se é um novo projeto
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = await page.wait_for_selector(
                'xpath=//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=30000)
            await asyncio.sleep(15)
            
            if botao_executar_mux_novo:  # Se o botão for encontrado
                print("Botão 'Executar Mux' novo encontrado.")
                # Movendo o mouse sobre o botão, sem clicar
                await botao_executar_mux_novo.hover()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                await asyncio.sleep(2)

                # Acessa a pré-ativação
                pre_ativacao_novo = await page.wait_for_selector(
                    'xpath=//a[contains(text(), "Pré-Ativação")]', timeout=30000)
                await pre_ativacao_novo.hover()
                await pre_ativacao_novo.click()
                print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

                await asyncio.sleep(3)

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                # Conferindo se tem o botão iniciar
                try:
                    iniciarItem = await espera_elemento_selecionavel(
                        page, 'xpath=//*[@id="MainContent_btnStart"]')  # Espera pelo botão "Iniciar"
                    if iniciarItem:
                        await iniciarItem.click()  # Clica no botão "Iniciar"
                        print('Botão "Iniciar" clicado com sucesso.')
                    else:
                        print('Elemento "Iniciar" não encontrado.')  # Informa que o botão não foi encontrado
                except Exception:
                    print('Não foi possível clicar no item "Iniciar".')  # Informa erro ao clicar
            else:
                print("Botão 'Executar Mux' novo não encontrado.")  # Informa que o botão não foi encontrado
        else:  # Caso seja um projeto antigo, ignora o botão "Executar Mux"
            print('Projeto antigo, ignorando a interação com "Executar Mux".')
    except Exception:
        print('Não foi possível encontrar o botão Executar Mux')  # Informa erro na busca do botão

    # Validação se está aberto ou não
    try:
        # Aguarda a presença do elemento que indica o status do projeto
        status_element = await page.wait_for_selector(
            'xpath=//*[@id="MainContent_pnlCampos"]/span[2]', timeout=20000)

        validacaoPreAtivacao = await status_element.text_content()  # Armazena o texto do status
        print("Status do projeto:", validacaoPreAtivacao)

        # Aguarda a presença do elemento que contém dados do projeto
        dados_element = await page.wait_for_selector(
            'xpath=//*[@id="MainContent_pnlCampos"]/span[1]', timeout=20000)

        numero_projeto = await dados_element.text_content()  # Armazena o número do projeto
        print("Dados do Projeto", numero_projeto)

        # Se a ativação estiver finalizada
        if 'finalizado' in validacaoPreAtivacao.lower():
            novaobs = "Ativação finalizado. Consulta atualizada."
            atualizar_observacao(id, novaobs)  # Chamada da função
            logging.info(novaobs)
            return success_condition_pre, numero_projeto

        # Se a ativação estiver cancelada
        if 'cancelado' in validacaoPreAtivacao.lower():
            novaobs = "Ativação cancelada. Consulta atualizada."
            atualizar_observacao(id, novaobs)  # Chamada da função
            logging.info(novaobs)
            return success_condition_pre, numero_projeto

        # Verificando se não está aberto ou agendado
        print("Verificando se o status é 'Aberto' ou 'Agendamento'")
        if not ('aberto' in validacaoPreAtivacao.lower()
                or 'agendamento' in validacaoPreAtivacao.lower()):  # Se não estiver aberto ou agendado
            print("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")

            # Esperar pelo botão de replicar
            botao_replicar = await page.wait_for_selector(
                'xpath=//*[@id="MainContent_imgReplicar"]', timeout=20000)
            await botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = await page.wait_for_selector(
                'xpath=//*[@id="MainContent_chkReplicarDados"]', timeout=20000)
            await botao_replicar_atributes.click()  # Clica no botão de replicar atributos
            print("Botão de replicar atributos clicado.")

            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = await page.wait_for_selector(
                'xpath=//*[@id="MainContent_btnOKReplicarItem"]', state='visible', timeout=20000)
            await botao_ok_replicar_item.click()  # Clica no botão "OK" de replicar item
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = await page.wait_for_selector(
                'xpath=//span[text()="OK"]/parent::button', state='visible', timeout=50000)
            await botao_ok.click()  # Clica no botão "OK"
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = await page.wait_for_selector(
                'xpath=//a[contains(text(), "Executar Mux e Ativar Serviço")]', state='visible', timeout=20000)
            await botao_executar_mux.hover()  # Movendo o mouse sobre o botão
            print('Está entrando na pré-ativação replicada!')

            await asyncio.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = await page.wait_for_selector(
                'xpath=//a[contains(text(), "Pré-Ativação")]', timeout=30000)
            await pre_ativacao_novo.hover()
            await pre_ativacao_novo.click()  # Clica no botão "Pré-Ativação"
            print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

            await asyncio.sleep(3)

            await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = await espera_elemento_selecionavel(
                    page, 'xpath=//*[@id="MainContent_btnStart"]')  # Espera pelo botão "Iniciar"
                if iniciarItem:
                    await iniciarItem.click()  # Clica no botão "Iniciar"
                    print('Botão "Iniciar" clicado com sucesso.')
                else:
                    print('Elemento "Iniciar" não encontrado.')  # Informa que o botão não foi encontrado
            except Exception:
                print('Não foi possível clicar no item "Iniciar".')  # Informa erro ao clicar
        else:
            print('Status do projeto válido, continuando a execução.')  # Informa que o status é válido, e a execução continua
            try:
                # Preenchimentos dos campos
                print('Preenchendo campo Cod. CIR 1')
                await preencher_campo_cir(page, cod_cir)  # Preenche o campo CIR

                await asyncio.sleep(2)

                print('Preenchendo campo Ponta')
                await preencher_ponta(page, ponta)  # Preenche o campo Ponta
                
                # Aguarda o carregamento do GIF de espera
                await espera_gif_carregamento(page)

                # Tratar Dados do Cliente criados antes mesmo de abrir uma nova ficha
                await dados_cliente(page, razao, cliente, endereco, uf, cidade)

                await asyncio.sleep(5)

                print('Preenchendo campo SOLID')
                await preencher_campo_solid(page, solid)  # Preenche o campo SOLID

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(
                        page, 'xpath=//*[@id="MainContent_btnCancelarReplicarItem"]')

                    # Verificar se o botão está visível antes de clicar
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar

                await asyncio.sleep(2)

                print('Preenchendo campo Priorização')
                await preencher_priorizacao(page)  # Preenche o campo Priorização

                print('Preenchendo campo Designação')
                await preencher_designacao(page, designacao, servico)  # Preenche o campo Designação

                print('Preenchendo campo Order Entry')
                await preencher_oe(page, oe)  # Preenche o campo Order Entry

                print('Preenchendo campo OTS')
                await preencher_ots(page)  # Preenche o campo OTS

                print('Preenchendo campo Atividade')
                await preencher_atividade(page, 'Alteração de Acesso')  # Preenche o campo Atividade

                print('Preenchendo campo Serviço')
                await preencher_servico(page, servico, modalidade)  # Preenche o campo Serviço

                print('Preenchendo campo Ação')
                await preencher_acao(page, 'Alterar')  # Preenche o campo Ação

                print('Preenchendo campo Tecnologia')
                await preencher_tecnologia(page, tecnologia)  # Preenche o campo Tecnologia

                print('Preenchendo campo Velocidade')
                await preencher_velocidade(page, velocidade)  # Preenche o campo Velocidade

                print('Preenchendo campo CM')
                await preencher_cm(page, cm)  # Preenche o campo CM

                print('Preenchendo campo Agendamento com ASTA')
                await preencher_agendamento_asta(page, servico)  # Preenche o campo Agendamento com ASTA

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(
                        page, 'xpath=//*[@id="MainContent_btnCancelarReplicarItem"]')

                    # Verificar se o botão está visível antes de clicar
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                print('Preenchendo campo Proprietário do PABX')
                await preencher_pabx(page, 'Cliente')  # Preenche o campo Proprietário do PABX

                await asyncio.sleep(2)

                print('Preenchendo campo Unidade de Negócio')
                await preencher_unidade_negocio(page, 'Empresarial')  # Preenche o campo Unidade de Negócio

                await asyncio.sleep(2)

                print('Preenchendo campo Proprietário do Roteador')
                await preencher_proprietario(page, 'Embratel')  # Preenche o campo Proprietário do Roteador

                await asyncio.sleep(2)

                print('Preenchimentos realizados com sucesso.')  # Informa que todos os preenchimentos foram realizados com sucesso

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                # Clicando em Salvar e Avançar
                await clicar_salvar_avancar(page)  # Clica em Salvar e Avançar

                success_condition_pre = True

                # Verifica se a operação foi bem-sucedida
                if not success_condition_pre:
                    print("Erro ao salvar e avançar, operação não bem-sucedida.")
                    return False, numero_projeto

                print("Operação realizada com sucesso, passando para o próximo status.")

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera
                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                await asyncio.sleep(5)

                await proximo_status(page)

                await asyncio.sleep(2)
                
                # Chamada da função `atualizar_observacao` após a ativação bem-sucedida
                novaobs = "Pré-ativação realizada com sucesso."
                logging.info(novaobs)

                return success_condition_pre, numero_projeto

            except Exception:
                print(f'Erro no preenchimento')  # Informa erro durante o preenchimento
                return False, numero_projeto
    except Exception:
        logging.error(f"Erro na execução")  # Informa erro na execução
        return False, numero_projeto

    # Retornar success_condition no final da função
    return success_condition_pre, numero_projeto

# Utilitários auxiliares para esperas e segurança

async def espera_xpath(page, xpath, timeout=30000):
    return await page.wait_for_selector(f'xpath={xpath}', timeout=timeout)

async def espera_click(page, xpath, timeout=30000):
    return await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=timeout)

def segura_lower(texto):
    return texto.lower() if isinstance(texto, str) else ''

async def ativacao(
    page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
    designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
    novaobs, modalidade, razao, cliente, endereco, uf, cidade,
    agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):

    success_condition_ativacao = True
    
    try:
        sucesso_pre, numero_projeto = await abrir_pre_ativacao(
            page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
            designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
            novaobs, modalidade, razao, cliente, endereco, uf, cidade,
            agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        if not sucesso_pre:
            print("Pré-ativação falhou. Interrompendo a ativação.")
            return False, numero_projeto

        print('Buscando o botão Executar Mux para novos projetos...')
        botao_executar_mux = await espera_xpath(page, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
        await botao_executar_mux.hover()
        print("Mouse sobre o botão 'Executar Mux e Ativar Serviço'.")

        await asyncio.sleep(2)
        pre_ativacao_novo = await espera_xpath(page, "//a[contains(text(), 'Pré-Ativação')]")
        await pre_ativacao_novo.hover()
        print("Mouse sobre 'Pré-Ativação'.")

        # Localiza a última ativação
        lista_ativacao = await page.query_selector_all(
            'xpath=/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a'
        )
        if lista_ativacao:
            await lista_ativacao[-1].click()
            print("Última ativação clicada.")
            await espera_gif_carregamento(page)

        # Inicia o item, se possível
        try:
            iniciar_btn = await espera_click(page, '//*[@id="MainContent_btnStart"]')
            await iniciar_btn.click()
            print("Botão 'Iniciar' clicado com sucesso.")
        except:
            print("Botão 'Iniciar' não encontrado.")

        # Verifica status do projeto
        status_element = await espera_xpath(page, '//*[@id="MainContent_pnlCampos"]/span[2]')
        validacaoPreAtivacao = await status_element.text_content() or ''

        dados_element = await espera_xpath(page, '//*[@id="MainContent_pnlCampos"]/span[1]')
        numero_projeto = await dados_element.text_content()

        print(f"Status do projeto: {validacaoPreAtivacao}")
        print(f"Número do projeto: {numero_projeto}")

        status_lower = segura_lower(validacaoPreAtivacao)

        if 'finalizado' in status_lower:
            novaobs = "Ativação finalizada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return success_condition_ativacao, numero_projeto

        if 'cancelado' in status_lower:
            novaobs = "Ativação cancelada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return success_condition_ativacao, numero_projeto

        if not ('aberto' in status_lower or 'agendamento' in status_lower):
            await replicar_ficha(page)
            return await ativacao(
                page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
                designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
                novaobs, modalidade, razao, cliente, endereco, uf, cidade,
                agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        # Preenchimentos finais para ativação
        await preencher_campo_cir(page, cod_cir)
        await preencher_ponta(page, ponta)
        await preencher_campo_solid(page, solid)
        await preencher_priorizacao(page)
        await preencher_designacao(page, designacao, servico)
        await preencher_oe(page, oe)
        await preencher_ots(page)
        await preencher_atividade(page, 'Alteração de Acesso')
        await preencher_servico(page, servico, modalidade)
        await preencher_acao(page, 'Alterar')
        await preencher_tecnologia(page, tecnologia)
        await preencher_velocidade(page, velocidade)
        await preencher_cm(page, cm)
        await preencher_agendamento_asta(page, servico)
        await preencher_pabx(page, 'Cliente')
        await preencher_unidade_negocio(page, 'Empresarial')
        await preencher_proprietario(page, 'Embratel')
        await preencher_responsavel(page, 'Agendamento')

        await clicar_salvar_avancar(page)
        await espera_gif_carregamento(page)

        await proximo_status(page)

        novaobs = "Ativação realizada com sucesso."
        atualizar_observacao(id, novaobs)
        return success_condition_ativacao, numero_projeto

    except Exception:
        print("Erro geral na função ativacao:")
        traceback.print_exc()
        return False, None

async def replicar_ficha(page):
    try:
        print("Iniciando replicação de ficha...")
        replicar_btn = await espera_click(page, "//*[@id='MainContent_imgReplicar']")
        await replicar_btn.click()
        
        replicar_dados_btn = await espera_click(page, "//*[@id='MainContent_chkReplicarDados']")
        await replicar_dados_btn.click()
        
        ok_replicar_btn = await espera_click(page, "//*[@id='MainContent_btnOKReplicarItem']")
        await ok_replicar_btn.click()
        
        ok_btn = await espera_click(page, "//span[text()='OK']/parent::button")
        await ok_btn.click()
        
        print("Ficha replicada com sucesso!")
        await asyncio.sleep(2)
    except Exception:
        print("Erro ao replicar ficha:")
        traceback.print_exc()
        raise
