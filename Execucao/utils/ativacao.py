import time
import logging
import asyncio
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
from Execucao.utils.preenchimento import (
    preencher_acao,
    preencher_atividade,
    preencher_campo_cir,
    preencher_pabx,
    preencher_ponta,
    preencher_campo_solid,
    preencher_oe,
    preencher_ots,
    preencher_priorizacao,
    preencher_designacao,
    preencher_responsavel,
    preencher_servico,
    preencher_tecnologia,
    preencher_velocidade,
    preencher_cm,
    preencher_agendamento_asta,
    preencher_proprietario,
    preencher_unidade_negocio,
    clicar_salvar_avancar,
    proximo_status
)

async def abrir_ativacao(page, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                    proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade):
    """
    Realiza o fluxo de abertura de ativação no sistema via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - aberturaNovoProjeto: bool, indica se é novo projeto.
    - cursor, conexao: objetos de banco de dados.
    - id, cir, ponta, ...: dados do projeto.
    - Demais parâmetros: conforme necessidade do fluxo.

    Retorna:
    - None
    """
    logging.info('Início da lógica do preenchimento da ativação')
    try:
        if aberturaNovoProjeto:
            logging.info('Buscando o botão Executar Mux para novos projetos...')
            try:
                botao_executar_mux_novo = await page.wait_for_selector('xpath=//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=20000)
                if botao_executar_mux_novo:
                    logging.info("Botão 'Executar Mux' novo encontrado.")
                    await botao_executar_mux_novo.hover()
                    logging.info("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")
                    await asyncio.sleep(2)
                    pre_ativacao_novo = await page.wait_for_selector('xpath=//a[contains(text(), "Pré-Ativação")]', timeout=20000)
                    await pre_ativacao_novo.hover()
                    logging.info("Mouse movido sobre o botão 'Pré-Ativação'.")
                    await asyncio.sleep(2)
                    try:
                        ativacao_element = await page.wait_for_selector('xpath=/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a', state='visible', timeout=20000)
                        await ativacao_element.click()
                        logging.info("Clicou na opção 'Ativação'.")
                    except Exception:
                        logging.error("Erro ao clicar em 'Ativação'")
                    await asyncio.sleep(3)
                    await espera_gif_carregamento(page)
                    try:
                        iniciarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnStart"]')
                        if iniciarItem:
                            await iniciarItem.click()
                            logging.info('Botão "Iniciar" clicado com sucesso.')
                        else:
                            logging.warning('Elemento "Iniciar" não encontrado.')
                    except Exception:
                        logging.error('Não foi possível clicar no item "Iniciar".')
                else:
                    logging.warning("Botão 'Executar Mux' novo não encontrado.")
            except Exception:
                logging.error('Não foi possível encontrar o botão Executar Mux')
        else:
            logging.info('Projeto antigo, ignorando a interação com "Executar Mux".')
    except Exception as e:
        logging.exception('Erro no início da ativação: %s', e)
    
    # Validação se está aberto ou não
    try:
        # Aguarda até que o status do projeto esteja visível
        status_element = await page.wait_for_selector('xpath=//*[@id="MainContent_pnlCampos"]/span[2]', timeout=20000)
        
        validacaoPreAtivacao = await status_element.text_content()  # Obtém o texto do status
        logging.info(f"Status do projeto: {validacaoPreAtivacao}")
        
        # Obtém informações adicionais sobre o projeto
        dados_element = await page.wait_for_selector('xpath=//*[@id="MainContent_pnlCampos"]/span[1]', timeout=20000)
        
        numero_projeto = await dados_element.text_content()
        logging.info("Dados do Projeto", numero_projeto)
        
        # Verificando se a ativação está finalizada
        if 'finalizado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação finalizado', id)
            cursor.execute(consulta_sql, valores)  # Atualiza o banco de dados
            conexao.commit()
            logging.info('Ativação finalizado. Consulta atualizada.')
            return
        
        if 'cancelado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação cancelada', id)
            cursor.execute(consulta_sql, valores)  # Atualiza o banco de dados
            conexao.commit()
            logging.info('Ativação cancelada. Consulta atualizada.')
            return

        # Verificando se não está aberto ou agendado
        logging.info("Verificando se o status é 'Aberto' ou 'Agendamento'")
        
        if not ('aberto' in validacaoPreAtivacao.lower() or 'agendamento' in validacaoPreAtivacao.lower()):
            logging.info("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")

            # Esperar pelo botão de replicar
            botao_replicar = await page.wait_for_selector('xpath=//*[@id="MainContent_imgReplicar"]', timeout=20000)
            await botao_replicar.click()  # Clica no botão de replicar
            logging.info("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = await page.wait_for_selector('xpath=//*[@id="MainContent_chkReplicarDados"]', timeout=20000)
            await botao_replicar_atributes.click()  # Clica para replicar atributos
            logging.info("Botão de replicar atributos clicado.")
            
            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = await page.wait_for_selector('xpath=//*[@id="MainContent_btnOKReplicarItem"]', state='visible', timeout=20000)
            await botao_ok_replicar_item.click()  # Clica no botão 'OK' para confirmar a replicação
            logging.info("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = await page.wait_for_selector('xpath=//span[text()="OK"]/parent::button', state='visible', timeout=20000)
            await botao_ok.click()  # Clica no botão 'OK' para confirmar a ação
            logging.info("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            logging.info('Começo de entrada da ativação nova')
            botao_executar_mux = await page.wait_for_selector('xpath=//a[contains(text(), "Executar Mux e Ativar Serviço")]', state='visible', timeout=20000)
            await botao_executar_mux.hover()  # Move o mouse para o botão de ativação
            logging.info('Está entrando na ativação replicada!')
            
            await asyncio.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = await page.wait_for_selector('xpath=//a[contains(text(), "Pré-Ativação")]', timeout=20000)
            await pre_ativacao_novo.hover()  # Move o mouse para a pré-ativação
            logging.info("Mouse movido sobre o botão 'Pré-Ativação'.")

            # Localizar e clicar no último ativação amarela
            lista_ativacao = await page.query_selector_all('xpath=//a[contains(text(), "Ativação")]')
            
            if lista_ativacao:
                ultima_pre_ativacao = lista_ativacao[-1]  # Seleciona a última ativação encontrada
                await ultima_pre_ativacao.click()  # Clica na última ativação
                logging.info('Clicou na última ativação amarela.')
                await espera_gif_carregamento(page)
            else:
                logging.warning('Nenhuma ativação encontrada.')
                return
            await asyncio.sleep(3)

            await espera_gif_carregamento(page)
            
            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnStart"]')
                if iniciarItem:  
                    await iniciarItem.click()  # Clica no botão "Iniciar"
                    logging.info('Botão "Iniciar" clicado com sucesso.')
                else:
                    logging.warning('Elemento "Iniciar" não encontrado.')
            except Exception:
                logging.error('Não foi possível clicar no item "Iniciar".')
        else:
            logging.info('Status do projeto válido, continuando a execução.')
            try:
                # Preenchimentos dos campos
                logging.info('Preenchendo campo Cod. CIR 1')
                await preencher_campo_cir(page, cir)  # Preenche o campo CIR
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Ponta')
                await preencher_ponta(page, ponta)  # Preenche o campo Ponta  
                
                await espera_gif_carregamento(page)
                
                logging.info('Preenchendo campo SOLID')
                await preencher_campo_solid(page, solid)  # Preenche o campo SOLID
                
                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
                    
                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem and await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Priorização')
                await preencher_priorizacao(page)  # Preenche o campo Priorização  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Designação')
                await preencher_designacao(page, designacao, servico)  # Preenche o campo Designação
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Order Entry')
                await preencher_oe(page, oe)  # Preenche o campo Order Entry  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo OTS')
                await preencher_ots(page)  # Preenche o campo OTS
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Atividade')
                await preencher_atividade(page, 'Alteração de Acesso')  # Preenche o campo Atividade
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Serviço')
                await preencher_servico(page, servico, modalidade)  # Preenche o campo Serviço  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Ação')
                await preencher_acao(page, 'Alterar')  # Preenche o campo Ação
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Tecnologia')
                await preencher_tecnologia(page, tecnologia)  # Preenche o campo Tecnologia  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Velocidade')
                await preencher_velocidade(page, velocidade)  # Preenche o campo Velocidade  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo CM')
                await preencher_cm(page, cm)  # Preenche o campo CM  
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Agendamento com ASTA')
                await preencher_agendamento_asta(page, servico)  # Preenche o campo Agendamento com ASTA
                
                await espera_gif_carregamento(page)
                
                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
                    
                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem and await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                
                await espera_gif_carregamento(page)
                
                logging.info('Preenchendo campo Proprietário do PABX')
                await preencher_pabx(page, 'Cliente')  # Preenche o campo Proprietário do PABX
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Proprietário do Roteador')
                await preencher_proprietario(page, 'Embratel')  # Preenche o campo Proprietário do Roteador
                
                await asyncio.sleep(2)
                
                logging.info('Preenchendo campo Responsável pelo Agendamento')
                await preencher_responsavel(page, 'Agendamento')  # Preenche o campo Responsável pelo Agendamento
                
                logging.info('Preenchendo campo Unidade de Negócio')
                await preencher_unidade_negocio(page, 'Empresarial')  # Preenche o campo Unidade de Negócio

                await asyncio.sleep(2)
                
                logging.info('Preenchimentos realizados com sucesso.')
                
                await espera_gif_carregamento(page)
                
                # Clicando em Salvar e Avançar
                await clicar_salvar_avancar(page)  
                
                await espera_gif_carregamento(page)  # Aguarda o carregamento após salvar
                
                await espera_gif_carregamento(page)  # Aguarda o carregamento após salvar
                
                await asyncio.sleep(2)
            except Exception as e:
                logging.error(f'Erro no preenchimento: {e}')
    except Exception as e:
        logging.exception('Erro na verificação do status do projeto: %s', e)
        return
