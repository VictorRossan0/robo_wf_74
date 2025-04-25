import logging
import time
import traceback
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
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

def executar_ativacao_completa(
        driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
                                       designacao, servico, tecnologia, velocidade, 
                                       cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):

    print('Início da lógica do preenchimento da ativação')

    # Chamando a função de pré-ativação
    success_condition_pre, numero_projeto_atualizado = abrir_pre_ativacao(
        driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
                                       designacao, servico, tecnologia, velocidade, 
                                       cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

    if not success_condition_pre:
        print("Falha na pré-ativação. Cancelando o processo.")
        return False

    # Após a pré-ativação, inicia a ativação
    success_condition_ativacao, numero_projeto_final = ativacao(
        driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
                                       designacao, servico, tecnologia, velocidade, 
                                       cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

    if not success_condition_ativacao:
        print("Falha na ativação. Cancelando o processo.")
        return False

    # Atualiza a observação no banco de dados com os números do projeto
    novaobs_atualizada = f"Pré-Ativação: {numero_projeto_atualizado}, Ativação: {numero_projeto_final}"
    atualizar_observacao(id, novaobs_atualizada)

    # Mensagem de confirmação
    print(f"Números do projeto registrados na observação: {numero_projeto_atualizado} (Pré-Ativação) e {numero_projeto_final} (Ativação).")
    print('Processo de ativação concluído com sucesso.')

    return True


def abrir_pre_ativacao(
        driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
                                       designacao, servico, tecnologia, velocidade, 
                                       cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):
    # Sua lógica de pré-ativação aqui
    success_condition_pre = True

    # Para novos projetos
    try:
        if aberturaNovoProjeto == True:  # Verifica se é um novo projeto
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = driver.find_element(
                By.XPATH,
                "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
            time.sleep(15)
            if botao_executar_mux_novo:  # Se o botão for encontrado
                print("Botão 'Executar Mux' novo encontrado.")
                # Movendo o mouse sobre o botão, sem clicar
                actions = ActionChains(driver)
                actions.move_to_element(botao_executar_mux_novo).perform()
                print(
                    "Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'."
                )

                time.sleep(2)

                # Acessa a pré-ativação
                pre_ativacao_novo = driver.find_element(
                    By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
                actions_pre = ActionChains(driver)
                actions_pre.move_to_element(
                    pre_ativacao_novo).click().perform()
                print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

                time.sleep(3)

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                # Conferindo se tem o botão iniciar
                try:
                    iniciarItem = espera_elemento_selecionavel(
                        '//*[@id="MainContent_btnStart"]',
                        driver)  # Espera pelo botão "Iniciar"
                    if iniciarItem:
                        iniciarItem.click()  # Clica no botão "Iniciar"
                        print('Botão "Iniciar" clicado com sucesso.')
                    else:
                        print('Elemento "Iniciar" não encontrado.'
                              )  # Informa que o botão não foi encontrado
                except Exception:
                    print('Não foi possível clicar no item "Iniciar".'
                          )  # Informa erro ao clicar
            else:
                print("Botão 'Executar Mux' novo não encontrado."
                      )  # Informa que o botão não foi encontrado
        else:  # Caso seja um projeto antigo, ignora o botão "Executar Mux"
            print('Projeto antigo, ignorando a interação com "Executar Mux".')
    except Exception:
        print('Não foi possível encontrar o botão Executar Mux'
              )  # Informa erro na busca do botão

    # Validação se está aberto ou não
    try:
        # Aguarda a presença do elemento que indica o status do projeto
        status_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[2]')))

        validacaoPreAtivacao = status_element.text  # Armazena o texto do status
        print("Status do projeto:", validacaoPreAtivacao)

        # Aguarda a presença do elemento que contém dados do projeto
        dados_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[1]')))

        numero_projeto = dados_element.text  # Armazena o número do projeto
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
                or 'agendamento' in validacaoPreAtivacao.lower()
                ):  # Se não estiver aberto ou agendado
            print(
                "Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'."
            )

            # Esperar pelo botão de replicar
            botao_replicar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//*[@id='MainContent_imgReplicar']")))
            botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//*[@id='MainContent_chkReplicarDados']")))
            botao_replicar_atributes.click(
            )  # Clica no botão de replicar atributos
            print("Botão de replicar atributos clicado.")

            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//*[@id='MainContent_btnOKReplicarItem']")))
            botao_ok_replicar_item.click(
            )  # Clica no botão "OK" de replicar item
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = WebDriverWait(driver, 50).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//span[text()='OK']/parent::button")))
            botao_ok.click()  # Clica no botão "OK"
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")))
            actions = ActionChains(driver)
            actions.move_to_element(
                botao_executar_mux).perform()  # Movendo o mouse sobre o botão
            print('Está entrando na pré-ativação replicada!')

            time.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = driver.find_element(
                By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
            actions_pre = ActionChains(driver)
            actions_pre.move_to_element(pre_ativacao_novo).click().perform(
            )  # Clica no botão "Pré-Ativação"
            print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

            time.sleep(3)

            espera_gif_carregamento(
                driver)  # Aguarda o carregamento do GIF de espera

            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = espera_elemento_selecionavel(
                    '//*[@id="MainContent_btnStart"]',
                    driver)  # Espera pelo botão "Iniciar"
                if iniciarItem:
                    iniciarItem.click()  # Clica no botão "Iniciar"
                    print('Botão "Iniciar" clicado com sucesso.')
                else:
                    print('Elemento "Iniciar" não encontrado.'
                          )  # Informa que o botão não foi encontrado
            except Exception:
                print('Não foi possível clicar no item "Iniciar".'
                      )  # Informa erro ao clicar
        else:
            print('Status do projeto válido, continuando a execução.'
                  )  # Informa que o status é válido, e a execução continua
            try:
                # Preenchimentos dos campos
                print('Preenchendo campo Cod. CIR 1')
                preencher_campo_cir(driver, cod_cir)  # Preenche o campo CIR

                time.sleep(2)

                print('Preenchendo campo Ponta')
                preencher_ponta(driver, ponta)  # Preenche o campo Ponta
                
                # Aguarda o carregamento do GIF de espera
                espera_gif_carregamento(driver)

                # Lida com o alerta e pop-up
                try:
                    # Aguarda o elemento identificado pelo XPATH (script ou outro)
                    script_element = WebDriverWait(driver, 30).until(
                        EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]/script[11]'))
                    )

                    # Opcional: Captura e imprime o texto do script para log
                    script_text = script_element.get_attribute("innerHTML")
                    print(f"Script detectado: {script_text}")

                    # Aguarda o alerta
                    WebDriverWait(driver, 10).until(EC.alert_is_present())

                    # Alterna para o alerta
                    alert = driver.switch_to.alert

                    # Captura o texto do alerta para log
                    alert_text = alert.text
                    print(f"Alerta detectado: {alert_text}")

                    # Aceita o alerta clicando em "OK"
                    alert.accept()
                    print("Pop-up fechado com sucesso. Clique em 'OK' realizado.")

                except Exception as e:
                    print(f"Erro ao lidar com o alerta ou pop-up: {e}")
                
                # Lida com o modal e clica no botão "OK"
                # try:
                #     # Aguarda o modal ser visível
                #     modal = WebDriverWait(driver, 20).until(
                #         EC.presence_of_element_located((By.XPATH, '/html/body/div[1]/div[3]'))
                #     )

                #     # Captura e imprime o texto do modal para log, se necessário
                #     modal_text = modal.text
                #     print(f"Modal detectado: {modal_text}")

                #     # Localiza o botão "OK" dentro do modal
                #     ok_button = modal.find_element(By.XPATH, './/button[span[text()="OK"]]')

                #     # Clica no botão "OK"
                #     ok_button.click()
                #     print("Botão 'OK' do modal clicado com sucesso.")

                # except Exception as e:
                #     print(f"Erro ao lidar com o modal: {e}")

                # Aguarda o carregamento do GIF de espera
                espera_gif_carregamento(driver)

                # Tratar Dados do Cliente criados antes mesmo de abrir uma nova ficha
                dados_cliente(driver, razao, cliente, endereco, uf, cidade)

                time.sleep(2)

                print('Preenchendo campo SOLID')
                preencher_campo_solid(driver, solid)  # Preenche o campo SOLID

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = espera_elemento_selecionavel(
                        '//*[@id="MainContent_btnCancelarReplicarItem"]',
                        driver)

                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem.is_displayed(
                    ) and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click(
                        )  # Clica no botão 'Cancelar Replicar Item'
                        print(
                            "Clique no botão 'Cancelar Replicar Item' realizado com sucesso."
                        )
                    else:
                        print(
                            "Botão 'Cancelar Replicar Item' não está visível ou não é clicável."
                        )  # Informa que o botão não está disponível
                except Exception:
                    print(
                        "Erro ao tentar clicar no botão 'Cancelar Replicar Item'"
                    )  # Informa erro ao clicar

                time.sleep(2)

                print('Preenchendo campo Priorização')
                preencher_priorizacao(driver)  # Preenche o campo Priorização

                time.sleep(2)

                print('Preenchendo campo Designação')
                preencher_designacao(driver, designacao,
                                     servico)  # Preenche o campo Designação

                time.sleep(2)

                print('Preenchendo campo Order Entry')
                preencher_oe(driver, oe)  # Preenche o campo Order Entry

                time.sleep(2)

                print('Preenchendo campo OTS')
                preencher_ots(driver)  # Preenche o campo OTS

                time.sleep(2)

                print('Preenchendo campo Atividade')
                preencher_atividade(
                    driver,
                    'Alteração de Acesso')  # Preenche o campo Atividade

                time.sleep(2)

                print('Preenchendo campo Serviço')
                preencher_servico(driver, servico,
                                  modalidade)  # Preenche o campo Serviço

                time.sleep(2)

                print('Preenchendo campo Ação')
                preencher_acao(driver, 'Alterar')  # Preenche o campo Ação

                time.sleep(2)

                print('Preenchendo campo Tecnologia')
                preencher_tecnologia(driver,
                                     tecnologia)  # Preenche o campo Tecnologia

                time.sleep(2)

                print('Preenchendo campo Velocidade')
                preencher_velocidade(driver,
                                     velocidade)  # Preenche o campo Velocidade

                time.sleep(2)

                print('Preenchendo campo CM')
                preencher_cm(driver, cm)  # Preenche o campo CM

                time.sleep(2)

                print('Preenchendo campo Agendamento com ASTA')
                preencher_agendamento_asta(
                    driver, servico)  # Preenche o campo Agendamento com ASTA

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = espera_elemento_selecionavel(
                        '//*[@id="MainContent_btnCancelarReplicarItem"]',
                        driver)

                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem.is_displayed(
                    ) and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click(
                        )  # Clica no botão 'Cancelar Replicar Item'
                        print(
                            "Clique no botão 'Cancelar Replicar Item' realizado com sucesso."
                        )
                    else:
                        print(
                            "Botão 'Cancelar Replicar Item' não está visível ou não é clicável."
                        )  # Informa que o botão não está disponível
                except Exception:
                    print(
                        "Erro ao tentar clicar no botão 'Cancelar Replicar Item'"
                    )  # Informa erro ao clicar

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                print('Preenchendo campo Proprietário do PABX')
                preencher_pabx(
                    driver, 'Cliente')  # Preenche o campo Proprietário do PABX

                time.sleep(2)

                # print('Preenchendo campo Responsável pelo Agendamento')
                # preencher_responsavel(driver, 'Agendamento')  # Preenche o campo Responsável pelo Agendamento (comentado)

                print('Preenchendo campo Unidade de Negócio')
                preencher_unidade_negocio(
                    driver,
                    'Empresarial')  # Preenche o campo Unidade de Negócio

                time.sleep(2)

                print('Preenchendo campo Proprietário do Roteador')
                preencher_proprietario(
                    driver,
                    'Embratel')  # Preenche o campo Proprietário do Roteador

                time.sleep(2)

                print(
                    'Preenchimentos realizados com sucesso.'
                )  # Informa que todos os preenchimentos foram realizados com sucesso

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                # Clicando em Salvar e Avançar
                clicar_salvar_avancar(driver)  # Clica em Salvar e Avançar

                success_condition_pre = True

                # Verifica se a operação foi bem-sucedida
                if not success_condition_pre:
                    print(
                        "Erro ao salvar e avançar, operação não bem-sucedida.")
                    return False, numero_projeto

                print(
                    "Operação realizada com sucesso, passando para o próximo status."
                )

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                espera_gif_carregamento(
                    driver)  # Aguarda o carregamento do GIF de espera

                time.sleep(5)

                proximo_status(driver)

                time.sleep(2)
                
                # Chamada da função `atualizar_observacao` após a ativação bem-sucedida
                novaobs = "Pré-ativação realizada com sucesso."
                logging.info(novaobs)

                return success_condition_pre, numero_projeto

            except Exception:
                print(f'Erro no preenchimento')  # Informa erro durante o preenchimento
                return False, numero_projeto
    except Exception as e:
        logging.error(f"Erro na execução: {e}")  # Informa erro na execução
        return False, numero_projeto

    # Retornar success_condition no final da função
    return success_condition_pre, numero_projeto

# Utilitários auxiliares para esperas e segurança

def espera_xpath(driver, xpath, timeout=30):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.XPATH, xpath)))

def espera_click(driver, xpath, timeout=30):
    return WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((By.XPATH, xpath)))

def segura_lower(texto):
    return texto.lower() if isinstance(texto, str) else ''

def ativacao(
    driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
    designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
    novaobs, modalidade, razao, cliente, endereco, uf, cidade,
    agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):

    try:
        sucesso_pre, numero_projeto = abrir_pre_ativacao(
            driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
            designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
            novaobs, modalidade, razao, cliente, endereco, uf, cidade,
            agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        if not sucesso_pre:
            print("Pré-ativação falhou. Interrompendo a ativação.")
            return False, numero_projeto

        print('Buscando o botão Executar Mux para novos projetos...')
        botao_executar_mux = espera_xpath(driver, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
        ActionChains(driver).move_to_element(botao_executar_mux).perform()
        print("Mouse sobre o botão 'Executar Mux e Ativar Serviço'.")

        time.sleep(2)
        pre_ativacao_novo = espera_xpath(driver, "//a[contains(text(), 'Pré-Ativação')]")
        ActionChains(driver).move_to_element(pre_ativacao_novo).perform()
        print("Mouse sobre 'Pré-Ativação'.")

        # Localiza a última ativação
        lista_ativacao = WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((
            By.XPATH,
            "/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a"
        )))
        if lista_ativacao:
            lista_ativacao[-1].click()
            print("Última ativação clicada.")
            espera_gif_carregamento(driver)

        # Inicia o item, se possível
        try:
            iniciar_btn = espera_click(driver, '//*[@id="MainContent_btnStart"]')
            iniciar_btn.click()
            print("Botão 'Iniciar' clicado com sucesso.")
        except:
            print("Botão 'Iniciar' não encontrado.")

        # Verifica status do projeto
        status_element = espera_xpath(driver, '//*[@id="MainContent_pnlCampos"]/span[2]')
        validacaoPreAtivacao = status_element.text or ''

        dados_element = espera_xpath(driver, '//*[@id="MainContent_pnlCampos"]/span[1]')
        numero_projeto = dados_element.text

        print(f"Status do projeto: {validacaoPreAtivacao}")
        print(f"Número do projeto: {numero_projeto}")

        status_lower = segura_lower(validacaoPreAtivacao)

        if 'finalizado' in status_lower:
            novaobs = "Ativação finalizada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return True, numero_projeto

        if 'cancelado' in status_lower:
            novaobs = "Ativação cancelada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return True, numero_projeto

        if not ('aberto' in status_lower or 'agendamento' in status_lower):
            replicar_ficha(driver)
            return ativacao(
                driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
                designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
                novaobs, modalidade, razao, cliente, endereco, uf, cidade,
                agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        # Preenchimentos finais para ativação
        
        preencher_campo_cir(driver, cod_cir)
        preencher_ponta(driver, ponta)
        preencher_campo_solid(driver, solid)
        preencher_priorizacao(driver)
        preencher_designacao(driver, designacao, servico)
        preencher_oe(driver, oe)
        preencher_ots(driver)
        preencher_atividade(driver,'Alteração de Acesso')
        preencher_servico(driver, servico, modalidade)
        preencher_acao(driver, 'Alterar')
        preencher_tecnologia(driver, tecnologia)
        preencher_velocidade(driver, velocidade)
        preencher_cm(driver, cm)
        preencher_agendamento_asta(driver, servico)
        preencher_pabx(driver, 'Cliente')
        preencher_unidade_negocio(driver, 'Empresarial')
        preencher_proprietario(driver, 'Embratel')
        preencher_responsavel(driver, 'Agendamento')

        clicar_salvar_avancar(driver)
        espera_gif_carregamento(driver)

        proximo_status(driver)

        novaobs = "Ativação realizada com sucesso."
        atualizar_observacao(id, novaobs)
        return True, numero_projeto

    except Exception as e:
        print("Erro geral na função ativacao:", e)
        traceback.print_exc()
        return False, None

def replicar_ficha(driver):
    try:
        print("Iniciando replicação de ficha...")
        espera_click(driver, "//*[@id='MainContent_imgReplicar']").click()
        espera_click(driver, "//*[@id='MainContent_chkReplicarDados']").click()
        espera_click(driver, "//*[@id='MainContent_btnOKReplicarItem']").click()
        espera_click(driver, "//span[text()='OK']/parent::button").click()
        print("Ficha replicada com sucesso!")
        time.sleep(2)
    except Exception as e:
        print("Erro ao replicar ficha:", e)
        traceback.print_exc()
        raise
