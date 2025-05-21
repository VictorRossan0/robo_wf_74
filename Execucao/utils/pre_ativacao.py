import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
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

def abrir_pre_ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                    proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade):
    """
    Realiza o fluxo de pré-ativação no sistema via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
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
                botao_executar_mux_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
                if botao_executar_mux_novo:
                    logging.info("Botão 'Executar Mux' novo encontrado.")
                    actions = ActionChains(driver)
                    actions.move_to_element(botao_executar_mux_novo).perform()
                    logging.info("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")
                    time.sleep(2)
                    pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
                    actions_pre = ActionChains(driver)
                    actions_pre.move_to_element(pre_ativacao_novo).click().perform()
                    logging.info("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")
                    time.sleep(3)
                    espera_gif_carregamento(driver)
                    try:
                        iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)
                        if iniciarItem:
                            iniciarItem.click()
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
        status_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[2]'))
        )
        validacaoPreAtivacao = status_element.text
        logging.info(f"Status do projeto: {validacaoPreAtivacao}")

        dados_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[1]'))
        )
        numero_projeto = dados_element.text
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
            botao_replicar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_imgReplicar']"))
            )
            botao_replicar.click()
            logging.info("Botão de replicar clicado.")

            botao_replicar_atributes = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_chkReplicarDados']"))
            )
            botao_replicar_atributes.click()
            logging.info("Botão de replicar atributos clicado.")

            botao_ok_replicar_item = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//*[@id='MainContent_btnOKReplicarItem']"))
            )
            botao_ok_replicar_item.click()
            logging.info("Botão 'OK' de Replicar Item clicado.")

            botao_ok = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='OK']/parent::button"))
            )
            botao_ok.click()
            logging.info("Botão 'OK' clicado.")

            logging.info('Começo de entrada da ativação nova')
            botao_executar_mux = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]"))
            )
            actions = ActionChains(driver)
            actions.move_to_element(botao_executar_mux).perform()
            logging.info('Está entrando na pré-ativação replicada!')
            time.sleep(2)
            pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
            actions_pre = ActionChains(driver)
            actions_pre.move_to_element(pre_ativacao_novo).click().perform()
            logging.info("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")
            time.sleep(3)
            espera_gif_carregamento(driver)
            try:
                iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)
                if iniciarItem:
                    iniciarItem.click()
                    logging.info('Botão "Iniciar" clicado com sucesso.')
                else:
                    logging.warning('Elemento "Iniciar" não encontrado.')
            except Exception:
                logging.error('Não foi possível clicar no item "Iniciar".')
        else:
            logging.info('Status do projeto válido, continuando a execução.')
            try:
                logging.info('Preenchendo campo Cod. CIR 1')
                preencher_campo_cir(driver, cir)
                time.sleep(2)
                logging.info('Preenchendo campo Ponta')
                preencher_ponta(driver, ponta)
                espera_gif_carregamento(driver)
                logging.info('Preenchendo campo SOLID')
                preencher_campo_solid(driver, solid)
                try:
                    btnCancelarReplicarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnCancelarReplicarItem"]', driver)
                    if btnCancelarReplicarItem.is_displayed() and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click()
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                time.sleep(2)
                logging.info('Preenchendo campo Priorização')
                preencher_priorizacao(driver)
                time.sleep(2)
                logging.info('Preenchendo campo Designação')
                preencher_designacao(driver, designacao, servico)
                time.sleep(2)
                logging.info('Preenchendo campo Order Entry')
                preencher_oe(driver, oe)
                time.sleep(2)
                logging.info('Preenchendo campo OTS')
                preencher_ots(driver)
                time.sleep(2)
                logging.info('Preenchendo campo Atividade')
                preencher_atividade(driver, 'Alteração de Acesso')
                time.sleep(2)
                logging.info('Preenchendo campo Serviço')
                preencher_servico(driver, servico, modalidade)
                time.sleep(2)
                logging.info('Preenchendo campo Ação')
                preencher_acao(driver, 'Alterar')
                time.sleep(2)
                logging.info('Preenchendo campo Tecnologia')
                preencher_tecnologia(driver, tecnologia)
                time.sleep(2)
                logging.info('Preenchendo campo Velocidade')
                preencher_velocidade(driver, velocidade)
                time.sleep(2)
                logging.info('Preenchendo campo CM')
                preencher_cm(driver, cm)
                time.sleep(2)
                logging.info('Preenchendo campo Agendamento com ASTA')
                preencher_agendamento_asta(driver, servico)
                espera_gif_carregamento(driver)
                try:
                    btnCancelarReplicarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnCancelarReplicarItem"]', driver)
                    if btnCancelarReplicarItem.is_displayed() and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click()
                        logging.info("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        logging.warning("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    logging.error("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                espera_gif_carregamento(driver)
                logging.info('Preenchendo campo Proprietário do PABX')
                preencher_pabx(driver, 'Cliente')
                time.sleep(2)
                logging.info('Preenchendo campo Proprietário do Roteador')
                preencher_proprietario(driver, 'Embratel')
                time.sleep(2)
                logging.info('Preenchendo campo Unidade de Negócio')
                preencher_unidade_negocio(driver, 'Empresarial')
                time.sleep(2)
                logging.info('Preenchimentos realizados com sucesso.')
                espera_gif_carregamento(driver)
                success_condition = clicar_salvar_avancar(driver)
                if not success_condition:
                    logging.error("Erro ao salvar e avançar, operação não bem-sucedida.")
                    return False
                logging.info("Operação realizada com sucesso, passando para o próximo status.")
                espera_gif_carregamento(driver)
                time.sleep(2)
                return success_condition
            except Exception:
                logging.exception('Erro no preenchimento dos campos')
                success_condition = False
    except Exception:
        logging.exception('Erro na verificação do status do projeto')
        return False

    return success_condition