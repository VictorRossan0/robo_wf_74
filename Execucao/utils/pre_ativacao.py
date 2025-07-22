import logging
import asyncio
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
from Execucao.utils.ativacao import abrir_ativacao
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

async def abrir_pre_ativacao(page, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                    proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade):
    """
    Realiza o fluxo de pré-ativação no sistema via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - aberturaNovoProjeto: bool, indica se é novo projeto.
    - cursor, conexao: objetos de banco de dados.
    - id, cir, ponta, ...: dados do projeto.
    - Demais parâmetros: conforme necessidade do fluxo.

    Retorna:
    - True se o fluxo foi realizado com sucesso, False caso contrário.
    """
    logging.info('Início da lógica do preenchimento da pré-ativação')
    success_condition = True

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
                    await pre_ativacao_novo.click()
                    logging.info("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")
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
    except Exception:
        logging.exception('Erro ao buscar o botão Executar Mux')

    # Validação se está aberto ou não
    try:
        status_element = await page.wait_for_selector('xpath=//*[@id="MainContent_pnlCampos"]/span[2]', timeout=20000)
        validacaoPreAtivacao = await status_element.text_content()
        logging.info(f"Status do projeto: {validacaoPreAtivacao}")

        dados_element = await page.wait_for_selector('xpath=//*[@id="MainContent_pnlCampos"]/span[1]', timeout=20000)
        numero_projeto = await dados_element.text_content()
        logging.info(f"Dados do Projeto: {numero_projeto}")

        if 'finalizado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação finalizado', id)
            cursor.execute(consulta_sql, valores)
            conexao.commit()
            logging.info('Ativação finalizada. Consulta atualizada.')
            return True

        if 'cancelado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação cancelada', id)
            cursor.execute(consulta_sql, valores)
            conexao.commit()
            logging.info('Ativação cancelada. Consulta atualizada.')
            return True

        logging.info("Verificando se o status é 'Aberto' ou 'Agendamento'")
        if not ('aberto' in validacaoPreAtivacao.lower() or 'agendamento' in validacaoPreAtivacao.lower()):
            logging.info("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")
            botao_replicar = await page.wait_for_selector('xpath=//*[@id="MainContent_imgReplicar"]', timeout=20000)
            await botao_replicar.click()
            logging.info("Botão de replicar clicado.")

            botao_replicar_atributes = await page.wait_for_selector('xpath=//*[@id="MainContent_chkReplicarDados"]', timeout=20000)
            await botao_replicar_atributes.click()
            logging.info("Botão de replicar atributos clicado.")

            botao_ok_replicar_item = await page.wait_for_selector('xpath=//*[@id="MainContent_btnOKReplicarItem"]', timeout=20000)
            await botao_ok_replicar_item.click()
            logging.info("Botão 'OK' de Replicar Item clicado.")

            botao_ok = await page.wait_for_selector('xpath=//span[text()="OK"]/parent::button', timeout=20000)
            await botao_ok.click()
            logging.info("Botão 'OK' clicado.")

            logging.info('Começo de entrada da ativação nova')
            botao_executar_mux = await page.wait_for_selector('xpath=//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=20000)
            await botao_executar_mux.hover()
            logging.info('Está entrando na pré-ativação replicada!')
            await asyncio.sleep(2)
            pre_ativacao_novo = await page.wait_for_selector('xpath=//a[contains(text(), "Pré-Ativação")]', timeout=20000)
            await pre_ativacao_novo.hover()
            await pre_ativacao_novo.click()
            logging.info("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")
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
            logging.info('Status do projeto válido, continuando a execução.')
            try:
                logging.info('Preenchendo campo Cod. CIR 1')
                await preencher_campo_cir(page, cir)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Ponta')
                await preencher_ponta(page, ponta)
                await espera_gif_carregamento(page)
                logging.info('Preenchendo campo SOLID')
                await preencher_campo_solid(page, solid)
                try:
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Priorização')
                await preencher_priorizacao(page)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Designação')
                await preencher_designacao(page, designacao, servico)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Order Entry')
                await preencher_oe(page, oe)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo OTS')
                await preencher_ots(page)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Atividade')
                await preencher_atividade(page, 'Alteração de Acesso')
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Serviço')
                await preencher_servico(page, servico, modalidade)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Ação')
                await preencher_acao(page, 'Alterar')
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Tecnologia')
                await preencher_tecnologia(page, tecnologia)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Velocidade')
                await preencher_velocidade(page, velocidade)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo CM')
                await preencher_cm(page, cm)
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Agendamento com ASTA')
                await preencher_agendamento_asta(page, servico)
                await espera_gif_carregamento(page)
                try:
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                await espera_gif_carregamento(page)
                logging.info('Preenchendo campo Proprietário do PABX')
                await preencher_pabx(page, 'Cliente')
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Proprietário do Roteador')
                await preencher_proprietario(page, 'Embratel')
                await asyncio.sleep(2)
                logging.info('Preenchendo campo Unidade de Negócio')
                await preencher_unidade_negocio(page, 'Empresarial')
                await asyncio.sleep(2)
                logging.info('Preenchimentos realizados com sucesso.')
                await espera_gif_carregamento(page)
                success_condition = await clicar_salvar_avancar(page)
                if not success_condition:
                    logging.error("Erro ao salvar e avançar, operação não bem-sucedida.")
                    return False
                logging.info("Operação realizada com sucesso, passando para o próximo status.")
                await espera_gif_carregamento(page)
                await asyncio.sleep(2)
                return success_condition
            except Exception:
                logging.exception('Erro no preenchimento dos campos')
                success_condition = False
    except Exception:
        logging.exception('Erro na verificação do status do projeto')
        return False

    return success_condition