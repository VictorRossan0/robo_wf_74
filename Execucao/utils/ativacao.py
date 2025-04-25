import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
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

def abrir_ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                    proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade):
    print('Inicio da lógica do preenchimento da ativação')
    
    try:
        # Verifica se é um novo projeto
        if aberturaNovoProjeto == True:  # Para novos projetos ou nova pré-ativação
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
            if botao_executar_mux_novo:
                print("Botão 'Executar Mux' novo encontrado.")
                # Movendo o mouse sobre o botão, sem clicar
                actions = ActionChains(driver)
                actions.move_to_element(botao_executar_mux_novo).perform()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                time.sleep(2)

                # Acessa a pré-ativação
                pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
                actions_pre = ActionChains(driver)
                actions_pre.move_to_element(pre_ativacao_novo).perform()
                print("Mouse movido sobre o botão 'Pré-Ativação'.")

                time.sleep(2)

                # Aguarde até que o elemento "Ativação" esteja disponível e clique
                try:
                    ativacao_element = WebDriverWait(driver, 20).until(
                        EC.element_to_be_clickable((By.XPATH, "/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a"))
                    )
                    
                    ativacao_element.click()
                    
                    print("Clicou na opção 'Ativação'.")
                except Exception:
                    print("Erro ao clicar em 'Ativação'")

                time.sleep(3)

                espera_gif_carregamento(driver)
                
                # Conferindo se tem o botão iniciar
                try:
                    iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)
                    if iniciarItem:  
                        iniciarItem.click()  # Clica no botão "Iniciar"
                        print('Botão "Iniciar" clicado com sucesso.')
                    else:
                        print('Elemento "Iniciar" não encontrado.')
                except Exception:
                    print('Não foi possível clicar no item "Iniciar".')
            else:
                print("Botão 'Executar Mux' novo não encontrado.")
        else:  # Caso seja um projeto antigo, ignoramos o botão "Executar Mux"
            print('Projeto antigo, ignorando a interação com "Executar Mux".')
    except Exception:
        print('Não foi possível encontrar o botão Executar Mux')
    
    # Validação se está aberto ou não
    try:
        # Aguarda até que o status do projeto esteja visível
        status_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[2]'))
        )
        
        validacaoPreAtivacao = status_element.text  # Obtém o texto do status
        print("Status do projeto:", validacaoPreAtivacao)
        
        # Obtém informações adicionais sobre o projeto
        dados_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[1]'))
        )
        
        numero_projeto = dados_element.text
        print("Dados do Projeto", numero_projeto)
        
        # Verificando se a ativação está finalizada
        if 'finalizado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação finalizado', id)
            cursor.execute(consulta_sql, valores)  # Atualiza o banco de dados
            conexao.commit()
            print('Ativação finalizado. Consulta atualizada.')
            return
        
        if 'cancelado' in validacaoPreAtivacao.lower():
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
            valores = ('Ativação cancelada', id)
            cursor.execute(consulta_sql, valores)  # Atualiza o banco de dados
            conexao.commit()
            print('Ativação cancelada. Consulta atualizada.')
            return

        # Verificando se não está aberto ou agendado
        print("Verificando se o status é 'Aberto' ou 'Agendamento'")
        
        if not ('aberto' in validacaoPreAtivacao.lower() or 'agendamento' in validacaoPreAtivacao.lower()):
            print("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")

            # Esperar pelo botão de replicar
            botao_replicar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_imgReplicar']"))
            )
            botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_chkReplicarDados']"))
            )
            botao_replicar_atributes.click()  # Clica para replicar atributos
            print("Botão de replicar atributos clicado.")
            
            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//*[@id='MainContent_btnOKReplicarItem']"))
            )
            botao_ok_replicar_item.click()  # Clica no botão 'OK' para confirmar a replicação
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='OK']/parent::button"))
            )
            botao_ok.click()  # Clica no botão 'OK' para confirmar a ação
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]"))
            )
            actions = ActionChains(driver)
            actions.move_to_element(botao_executar_mux).perform()  # Move o mouse para o botão de ativação
            print('Está entrando na ativação replicada!')
            
            time.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
            actions_pre = ActionChains(driver)
            actions_pre.move_to_element(pre_ativacao_novo).perform()  # Move o mouse para a pré-ativação
            print("Mouse movido sobre o botão 'Pré-Ativação'.")

            # Localizar e clicar no último ativação amarela
            lista_ativacao = WebDriverWait(driver, 20).until(
                EC.presence_of_all_elements_located((By.XPATH, "//a[contains(text(), 'Ativação')]"))
            )
            
            if lista_ativacao:
                ultima_pre_ativacao = lista_ativacao[-1]  # Seleciona a última ativação encontrada
                ultima_pre_ativacao.click()  # Clica na última ativação
                print('Clicou na última ativação amarela.')
                espera_gif_carregamento(driver)
            else:
                print('Nenhuma ativação encontrada.')
                return
            time.sleep(3)

            espera_gif_carregamento(driver)
            
            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)
                if iniciarItem:  
                    iniciarItem.click()  # Clica no botão "Iniciar"
                    print('Botão "Iniciar" clicado com sucesso.')
                else:
                    print('Elemento "Iniciar" não encontrado.')
            except Exception:
                print('Não foi possível clicar no item "Iniciar".')
        else:
            print('Status do projeto válido, continuando a execução.')
            try:
                # Preenchimentos dos campos
                print('Preenchendo campo Cod. CIR 1')
                preencher_campo_cir(driver, cir)  # Preenche o campo CIR
                
                time.sleep(2)
                
                print('Preenchendo campo Ponta')
                preencher_ponta(driver, ponta)  # Preenche o campo Ponta  
                
                espera_gif_carregamento(driver)
                
                print('Preenchendo campo SOLID')
                preencher_campo_solid(driver, solid)  # Preenche o campo SOLID
                
                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnCancelarReplicarItem"]', driver)
                    
                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem.is_displayed() and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                
                time.sleep(2)
                
                print('Preenchendo campo Priorização')
                preencher_priorizacao(driver)  # Preenche o campo Priorização  
                
                time.sleep(2)
                
                print('Preenchendo campo Designação')
                preencher_designacao(driver, designacao, servico)  # Preenche o campo Designação
                
                time.sleep(2)
                
                print('Preenchendo campo Order Entry')
                preencher_oe(driver, oe)  # Preenche o campo Order Entry  
                
                time.sleep(2)
                
                print('Preenchendo campo OTS')
                preencher_ots(driver)  # Preenche o campo OTS
                
                time.sleep(2)
                
                print('Preenchendo campo Atividade')
                preencher_atividade(driver, 'Alteração de Acesso')  # Preenche o campo Atividade
                
                time.sleep(2)
                
                print('Preenchendo campo Serviço')
                preencher_servico(driver, servico, modalidade)  # Preenche o campo Serviço  
                
                time.sleep(2)
                
                print('Preenchendo campo Ação')
                preencher_acao(driver, 'Alterar')  # Preenche o campo Ação
                
                time.sleep(2)
                
                print('Preenchendo campo Tecnologia')
                preencher_tecnologia(driver, tecnologia)  # Preenche o campo Tecnologia  
                
                time.sleep(2)
                
                print('Preenchendo campo Velocidade')
                preencher_velocidade(driver, velocidade)  # Preenche o campo Velocidade  
                
                time.sleep(2)
                
                print('Preenchendo campo CM')
                preencher_cm(driver, cm)  # Preenche o campo CM  
                
                time.sleep(2)
                
                print('Preenchendo campo Agendamento com ASTA')
                preencher_agendamento_asta(driver, servico)  # Preenche o campo Agendamento com ASTA
                
                espera_gif_carregamento(driver)
                
                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnCancelarReplicarItem"]', driver)
                    
                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem.is_displayed() and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")
                
                espera_gif_carregamento(driver)
                
                print('Preenchendo campo Proprietário do PABX')
                preencher_pabx(driver, 'Cliente')  # Preenche o campo Proprietário do PABX
                
                time.sleep(2)
                
                print('Preenchendo campo Proprietário do Roteador')
                preencher_proprietario(driver, 'Embratel')  # Preenche o campo Proprietário do Roteador
                
                time.sleep(2)
                
                print('Preenchendo campo Responsável pelo Agendamento')
                preencher_responsavel(driver, 'Agendamento')  # Preenche o campo Responsável pelo Agendamento
                
                print('Preenchendo campo Unidade de Negócio')
                preencher_unidade_negocio(driver, 'Empresarial')  # Preenche o campo Unidade de Negócio

                time.sleep(2)
                
                print('Preenchimentos realizados com sucesso.')
                
                espera_gif_carregamento(driver)
                
                # Clicando em Salvar e Avançar
                clicar_salvar_avancar(driver)  
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento após salvar
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento após salvar
                
                time.sleep(2)
            except Exception:
                print(f'Erro no preenchimento')
    except Exception:
        print('Erro na verificação do status do projeto:')
        return
