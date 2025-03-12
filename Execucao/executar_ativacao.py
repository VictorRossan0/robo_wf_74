import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from Execucao.services.dados_cliente import dados_cliente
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

def executar_ativacao_completa(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                                proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade):
    print('Início da lógica do preenchimento da ativação')

    time.sleep(30)
    
    # Chamando a função de pré-ativação
    success_condition_pre, numero_projeto_atualizado = abrir_pre_ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                                                proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade)
    
    # Verifica se a pré-ativação foi bem-sucedida
    if not success_condition_pre:
        print("Erro durante a pré-ativação, cancelando o processo.")
        return False

    # Após a pré-ativação, inicia a ativação
    success_condition_ativacao, numero_projeto_final = ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                        proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade)

    # Verifica se a ativação foi bem-sucedida
    if not success_condition_ativacao:
        print("Erro durante a ativação, cancelando o processo.")
        return False
    
    # Atualiza a planilha com a mensagem de sucesso
    sheet['J' + str(novaLinha)].value = 'Dados salvos com sucesso'
    workbook.save(caminho_arquivo)
    
    # Sucesso! Agora vamos atualizar o banco de dados com os números dos projetos
    consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
    valores = (f'Ok, número do projeto (Pré-Ativação): {numero_projeto_atualizado}, número do projeto (Ativação): {numero_projeto_final}', id)
    cursor.execute(consulta_sql, valores)
    conexao.commit()

    # Imprime uma mensagem de confirmação no console
    print(f"Atualizando o banco de dados com os números do projeto: {numero_projeto_atualizado} (Pré-Ativação) e {numero_projeto_final} (Ativação)")
    print('Processo de ativação concluído com sucesso.')
    
    return True

def abrir_pre_ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                        proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade):
    # Sua lógica de pré-ativação aqui
    success_condition_pre = True
    
    # Para novos projetos
    try:
        if aberturaNovoProjeto == True:  # Verifica se é um novo projeto
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
            time.sleep(15)
            if botao_executar_mux_novo:  # Se o botão for encontrado
                print("Botão 'Executar Mux' novo encontrado.")
                # Movendo o mouse sobre o botão, sem clicar
                actions = ActionChains(driver)
                actions.move_to_element(botao_executar_mux_novo).perform()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                time.sleep(2)

                # Acessa a pré-ativação
                pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
                actions_pre = ActionChains(driver)
                actions_pre.move_to_element(pre_ativacao_novo).click().perform()
                print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

                time.sleep(3)
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                # Conferindo se tem o botão iniciar
                try:
                    iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)  # Espera pelo botão "Iniciar"
                    if iniciarItem:  
                        iniciarItem.click()  # Clica no botão "Iniciar"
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
        status_element = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[2]'))
        )
        
        validacaoPreAtivacao = status_element.text  # Armazena o texto do status
        print("Status do projeto:", validacaoPreAtivacao)
        
        # Aguarda a presença do elemento que contém dados do projeto
        dados_element = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[1]'))
        )
        
        numero_projeto = dados_element.text  # Armazena o número do projeto
        print("Dados do Projeto", numero_projeto)
        
        # Verificando se a ativação está finalizada
        if 'finalizado' in validacaoPreAtivacao.lower():  # Se está finalizado
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"  # SQL para atualizar observação
            valores = ('Ativação finalizado', id)  # Valores para a consulta
            cursor.execute(consulta_sql, valores)  # Executa a atualização
            conexao.commit()  # Salva as alterações no banco de dados
            print('Ativação finalizado. Consulta atualizada.')  # Informa que a ativação foi finalizada
            return
        
        if 'cancelado' in validacaoPreAtivacao.lower():  # Se está cancelado
            consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"  # SQL para atualizar observação
            valores = ('Ativação cancelada', id)  # Valores para a consulta
            cursor.execute(consulta_sql, valores)  # Executa a atualização
            conexao.commit()  # Salva as alterações no banco de dados
            print('Ativação cancelada. Consulta atualizada.')  # Informa que a ativação foi cancelada
            return

        # Verificando se não está aberto ou agendado
        print("Verificando se o status é 'Aberto' ou 'Agendamento'")
        if not ('aberto' in validacaoPreAtivacao.lower() or 'agendamento' in validacaoPreAtivacao.lower()):  # Se não estiver aberto ou agendado
            print("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")

            # Esperar pelo botão de replicar
            botao_replicar = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_imgReplicar']"))
            )
            botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_chkReplicarDados']"))
            )
            botao_replicar_atributes.click()  # Clica no botão de replicar atributos
            print("Botão de replicar atributos clicado.")
            
            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, "//*[@id='MainContent_btnOKReplicarItem']"))
            )
            botao_ok_replicar_item.click()  # Clica no botão "OK" de replicar item
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='OK']/parent::button"))
            )
            botao_ok.click()  # Clica no botão "OK"
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]"))
            )
            actions = ActionChains(driver)
            actions.move_to_element(botao_executar_mux).perform()  # Movendo o mouse sobre o botão
            print('Está entrando na pré-ativação replicada!')
            
            time.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Pré-Ativação')]")
            actions_pre = ActionChains(driver)
            actions_pre.move_to_element(pre_ativacao_novo).click().perform()  # Clica no botão "Pré-Ativação"
            print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

            time.sleep(3)

            espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
            
            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnStart"]', driver)  # Espera pelo botão "Iniciar"
                if iniciarItem:  
                    iniciarItem.click()  # Clica no botão "Iniciar"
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
                preencher_campo_cir(driver, cir)  # Preenche o campo CIR
                
                time.sleep(2)
                
                print('Preenchendo campo Ponta')
                preencher_ponta(driver, ponta)  # Preenche o campo Ponta
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                # Tratar Dados do Cliente criados antes mesmo de abrir uma nova ficha
                dados_cliente(driver, razao, cliente, endereco, uf, cidade)
                
                time.sleep(2)
                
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
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar
                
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
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = espera_elemento_selecionavel('//*[@id="MainContent_btnCancelarReplicarItem"]', driver)
                    
                    # Verificar se o botão está visível antes de clicar
                    if btnCancelarReplicarItem.is_displayed() and btnCancelarReplicarItem.is_enabled():
                        btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                print('Preenchendo campo Proprietário do PABX')
                preencher_pabx(driver, 'Cliente')  # Preenche o campo Proprietário do PABX
                
                time.sleep(2)
                
                # print('Preenchendo campo Responsável pelo Agendamento')
                # preencher_responsavel(driver, 'Agendamento')  # Preenche o campo Responsável pelo Agendamento (comentado)
                
                print('Preenchendo campo Unidade de Negócio')
                preencher_unidade_negocio(driver, 'Empresarial')  # Preenche o campo Unidade de Negócio

                time.sleep(2)

                print('Preenchendo campo Proprietário do Roteador')
                preencher_proprietario(driver, 'Embratel')  # Preenche o campo Proprietário do Roteador
                
                time.sleep(2)
                
                print('Preenchimentos realizados com sucesso.')  # Informa que todos os preenchimentos foram realizados com sucesso
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                # Clicando em Salvar e Avançar
                clicar_salvar_avancar(driver)  # Clica em Salvar e Avançar
                
                success_condition_pre = True
                
                # Verifica se a operação foi bem-sucedida
                if not success_condition_pre:
                    print("Erro ao salvar e avançar, operação não bem-sucedida.")
                    return
                
                print("Operação realizada com sucesso, passando para o próximo status.")
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                espera_gif_carregamento(driver)  # Aguarda o carregamento do GIF de espera
                
                time.sleep(5)
                
                proximo_status(driver)
                
                time.sleep(2)
                
                return success_condition_pre, numero_projeto
            
            except Exception:
                print(f'Erro no preenchimento')  # Informa erro durante o preenchimento
    except Exception:
        print('Erro na verificação do status do projeto:')  # Informa erro na verificação do status do projeto
        return False, numero_projeto

    # Retornar success_condition no final da função
    return success_condition_pre, numero_projeto

def ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                        proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade):
    
    # Chamando a função pre_ativacao e verificando o sucesso
    if not abrir_pre_ativacao(driver, aberturaNovoProjeto, cursor, conexao, id, cir, ponta, solid, oe, ots, priorizacao, designacao, servico, tecnologia, velocidade, cm, pvt, telefone, agendamento_asta,
                            proprietario_router, unidade_negocio, atividade_remota, pcl, novaobs, caminho_arquivo, numero_projeto, workbook, sheet, novaLinha, modalidade, razao, cliente, endereco, uf, cidade):
        print("Pré-ativação falhou. Interrompendo a ativação.")
        return False
    
    try:
        print('Buscando o botão Executar Mux para novos projetos...')
        botao_executar_mux_novo = driver.find_element(By.XPATH, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
        time.sleep(15)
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
                # Aguarde até que os elementos de ativação estejam disponíveis
                lista_ativacao = WebDriverWait(driver, 30).until(
                    EC.presence_of_all_elements_located((By.XPATH, "/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a"))
                )
                
                if lista_ativacao:
                    ultima_pre_ativacao = lista_ativacao[-1]  # Seleciona a última ativação encontrada
                    try:
                        ultima_pre_ativacao.click()  # Tenta clicar na última ativação
                        print('Clicou na última ativação amarela.')
                        espera_gif_carregamento(driver)  # Espera o carregamento após o clique
                    except Exception:
                        print(f"Erro ao clicar na última ativação")
                else:
                    print('Nenhuma ativação encontrada.')
            except Exception:
                print("Erro ao tentar buscar ativações")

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
    except Exception:
        print('Não foi possível encontrar o botão Executar Mux')
    
    # Validação se está aberto ou não
    try:
        # Aguarda até que o status do projeto esteja visível
        status_element = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="MainContent_pnlCampos"]/span[2]'))
        )
        
        validacaoPreAtivacao = status_element.text  # Obtém o texto do status
        print("Status do projeto:", validacaoPreAtivacao)
        
        # Obtém informações adicionais sobre o projeto
        dados_element = WebDriverWait(driver, 30).until(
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
            botao_replicar = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_imgReplicar']"))
            )
            botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//*[@id='MainContent_chkReplicarDados']"))
            )
            botao_replicar_atributes.click()  # Clica para replicar atributos
            print("Botão de replicar atributos clicado.")
            
            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, "//*[@id='MainContent_btnOKReplicarItem']"))
            )
            botao_ok_replicar_item.click()  # Clica no botão 'OK' para confirmar a replicação
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='OK']/parent::button"))
            )
            botao_ok.click()  # Clica no botão 'OK' para confirmar a ação
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = WebDriverWait(driver, 30).until(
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
            lista_ativacao = WebDriverWait(driver, 30).until(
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
                
                proximo_status(driver)
                
                time.sleep(2)
                
                return True, numero_projeto
            except Exception:
                print(f'Erro no preenchimento')
        return True, numero_projeto
    except Exception:
        print('Erro na verificação do status do projeto:')