from pprint import pprint
import time
from datetime import datetime
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import UnexpectedAlertPresentException
from Execucao.executar_ativacao import executar_ativacao_completa
from Execucao.novo_cliente import novo_cliente
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento, remover_overlay_js
from Execucao.utils.cir import separar_cir_ponta
from Execucao.utils.pesquisa import preencher_pesquisa
from Execucao.utils.regional import selecionar_regional
from Execucao.utils.velocidade import processar_velocidade
from Config.config import atualizar_observacao, obter_dados
from data.regionais.regionais import obter_regional

def fazer_consulta(driver):
    # Conectar ao banco de dados e obter os dados
    dados = obter_dados()
    pprint(dados)
    
    driver.current_window_handle

    for linha in dados:        
        id = linha["id"]
        cod_cir_ponta = linha["cod_cir_ponta"]
        regional = linha["regional"]
        cm = linha["cm"]
        tecnologia = linha["tecnologia"]
        servico = linha["servico"]
        designacao = linha["designacao"]
        obs = linha["obs"]
        solid = linha["solid"]
        velocidade = linha["velocidade"]
        oe = linha["oe"]
        modalidade = linha["modalidade"]
        razao = linha["razao"]
        cliente = linha["cliente"]
        cnpj = linha["cnpj"]
        cc = linha["cc"]
        cnl = linha["cnl"]
        contato = linha["contato"]
        endereco = linha["endereco"]
        created_at = linha["created_at"]  # Já é um datetime.datetime
        pvt = ''
        telefone = ''
        novaobs = ''


        # Se por algum motivo vier como string, faz a conversão
        if isinstance(created_at, str):  
            created_at = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")

        data = created_at.date()  # Converte datetime para date
        data_atual = datetime.now().date()  # Mantém como date

        diferenca_dias = (data_atual - data).days  # Agora ambos são date

        if diferenca_dias >= 2:
            print("A diferença é maior do que 2 dias. Atualizando observações no banco...")
            novaobs = "WF já antigo prosseguir para o próximo"
            atualizar_observacao(id, novaobs)  # Salva no banco de dados
            continue
        
        # Condição para verificar se algum dado está faltando
        if (not designacao or not solid or not oe 
            or not modalidade or not razao or not cliente or not cnpj or not cc 
            or not contato or not endereco or not created_at):
            print('Está faltando algum dado ou já foi feito')  # Informa que há dados faltantes
            if not obs:  # Se não houver observações
                novaobs = "Faltando dado"
                atualizar_observacao(id, novaobs)  # Salva no banco de dados
                continue  # Continua para a próxima linha da planilha
        
        # Verificar e corrigir tecnologia para "banda larga"
        if servico == 'banda larga' and not tecnologia:
            tecnologia = '3G/4G'  # Atualiza a variável tecnologia com "3G/4G"
        
        # Ignora caso não tenha PCL e atividade remota
        # if atividade_remota.lower() == 'remoto' and pcl == 'Não':
        #     consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"  # SQL para atualizar observação
        #     valores = ('Não necessita de WF - Remoto sem pcl', id)  # Valores para a consulta
        #     cursor.execute(consulta_sql, valores)  # Executa a consulta SQL
        #     conexao.commit()  # Confirma a transação no banco de dados
        #     continue  # Continua para a próxima linha da planilha

        # Ignora caso o serviço não seja adequado
        if servico not in ['INTERNET', 'VIPLINE'] and not any(x in servico.lower() for x in ['banda larga', 'sdwan terceiro', 'infosat-prime', 'ipsat']):
            novaobs = "Não necessita de WF - Não é Internet, Banda Larga, Sdwan, ou Vipline"
            atualizar_observacao(id, novaobs)  # Salva no banco de dados
            continue  # Continua para a próxima linha da planilha
        
        if cliente == "CREFISA" and servico == "SDWAN TERCEIRO":
            try:
                novaobs = "Não necessita de WF - Feito um único WF"
                atualizar_observacao(id, novaobs)  # Salva no banco de dados
                continue  # Continua para a próxima linha da planilha
            except Exception as e:
                print(f"Erro ao atualizar o banco de dados: {e}")
                continue

        velocidade = processar_velocidade(velocidade)
        cod_cir, ponta = separar_cir_ponta(cod_cir_ponta)

        print("Iniciando consulta")  # Informa que a consulta está começando
        try:
            start_time = time.time()
            # Remova o overlay
            remover_overlay_js(driver)
            
            # Aguarda e clica no elemento de consulta
            elemento_consulta = espera_elemento_selecionavel('//*[@id="NavigationMenu"]/ul/li[5]/a', driver)  # Espera pelo elemento de consulta
            elemento_consulta.click()  # Clica no elemento de consulta
            print("Click em Consulta")  # Informa que o clique foi realizado

            # Aguarda o carregamento da página de consulta
            WebDriverWait(driver, 30).until(  # Espera até 30 segundos
                EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]'))  # Verifica se o formulário está presente
            )
            print("Página de consulta carregada com sucesso")  # Informa que a página foi carregada

            # Aguarda e obtém o elemento de seleção da regional
            elemento_regional = espera_elemento_selecionavel('//*[@id="MainContent_ddlRegional"]', driver) 

            if elemento_regional:  # Só continua se o elemento foi encontrado
                elemento_regional.click()  # Clica no elemento de regional
                print("Click em 'Regional'")  

                # Aguarda o GIF de carregamento antes de prosseguir
                espera_gif_carregamento(driver)

                # Obtém a regional com base no estado ou outro parâmetro relevante
                regional_obtida = obter_regional(regional)

                # Só tenta selecionar se a regional foi obtida corretamente
                if regional_obtida:
                    selecionar_regional(elemento_regional, regional_obtida)
                else:
                    print("Erro: Regional não foi determinada corretamente.")
            else:
                print("Erro: Elemento de seleção de regional não encontrado.")

            # Aguarda o carregamento da página após a seleção
            espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
            
            # Preenche o campo de pesquisa com o CIR
            preencher_pesquisa(driver, cod_cir)  # Preenche o campo de pesquisa

            try:
                # Validação se tem projeto existente
                consulta = ''  # Define um valor padrão para consulta
                
                try:
                    # Verifica se o elemento de "nenhum resultado encontrado" está presente
                    imagem_nenhum_resultado = driver.find_elements(By.XPATH, '//*[@id="MainContent_grdResultadoPesquisa"]//td[contains(text(), "Nenhum resultado encontrado")]')  # Procura pela mensagem de nenhum resultado
                    if imagem_nenhum_resultado:  # Se o elemento for encontrado
                        consulta = "nenhum resultado encontrado"  # Ajuste conforme necessário
                    else:
                        print('Elemento para nenhum resultado não encontrado na página.')  # Informa que não encontrou o elemento
                except Exception as e:
                    print('Erro ao verificar a existência do projeto:', e)  # Informa erro na verificação

                # Variável para identificar se é novo projeto, pois tem uma singularidade
                aberturaNovoProjeto = False  # Inicializa a variável para controle de novo projeto

                # Código para adicionar novo projeto caso não tenha
                if 'nenhum' in consulta.lower():  # Se a consulta indicar que não há resultados
                    print("Início novo projeto")  # Informa que um novo projeto está começando
                    aberturaNovoProjeto = True  # Define que é um novo projeto
                    # Remova o overlay
                    remover_overlay_js(driver)
                    
                    # Até o momento não será utilizado, até correção do 2º Robô
                    novo_cliente(driver, razao=razao, cliente=cliente, cnpj=cnpj, cc=cc, endereco=endereco, cnl=cnl, contato=contato)
                    
                    # Localiza o botão "Novo Projeto" pelo Selenium
                    novo_projeto_botao = driver.find_element(By.XPATH, '//a[contains(text(), "Novo Projeto")]')  # Encontra o botão de novo projeto

                    if novo_projeto_botao:  # Se o botão foi encontrado
                        # Remova o overlay
                        remover_overlay_js(driver)
                        novo_projeto_botao.click()  # Clica no botão "Novo Projeto"

                        # Espera o carregamento da página antes de interagir com o elemento
                        espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF

                        # Espera até que o elemento select para a regional esteja presente na página
                        regional_select_element = espera_elemento_selecionavel('//*[@id="MainContent_cboRegional"]', driver)  # Espera pelo elemento de seleção de regional
                        
                        regional_select_element.click()  # Clica no elemento de seleção de regional
                        
                        # Obtém a regional com base no estado ou outro parâmetro relevante
                        regional_obtida = obter_regional(regional)  # Usa a função para determinar a regional

                        # Seleciona a regional usando o valor retornado
                        selecionar_regional(regional_select_element, regional_obtida)  # Seleciona a regional com o valor obtido

                        print("Click em 'Regional'")  # Informa que o clique foi realizado
                        
                        # Aguarda o GIF de carregamento
                        espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
                        
                        # Localiza o elemento select para o modelo de projeto
                        projeto_modelo_select = espera_elemento_selecionavel('//*[@id="MainContent_cboProjetoModelo"]', driver)  # Espera pelo elemento de seleção de modelo de projeto
                        
                        projeto_modelo_select.click()  # Clica no elemento de seleção de modelo de projeto
                        print("Click em 'Projeto Modelo'")  # Informa que o clique foi realizado
                        
                        # Aguarda o carregamento do select
                        espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF

                        # Seleciona a opção "Executar Mux e Ativar Serviço"
                        option_executar_mux = projeto_modelo_select.find_element(By.XPATH, './/option[contains(text(), "Executar Mux e Ativar Serviço")]')  # Encontra a opção desejada
                        option_executar_mux.click()  # Clica na opção
                        print("Click em 'Executar Mux e Ativar Serviço'")  # Informa que o clique foi realizado
                        
                        # Aguarda carregamento da página
                        espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF

                        # Localiza e clica no botão de criar
                        botao_criar = espera_elemento_selecionavel('//*[@id="MainContent_btnSalvar"]', driver)  # Espera pelo botão de salvar
                        botao_criar.click()  # Clica no botão de criar

                        tratar_alerta(driver)  # Chama função para tratar alertas

                        print("Novo projeto salvo com sucesso", aberturaNovoProjeto)  # Informa que o novo projeto foi salvo
                        espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
                    else:
                        # Código para clicar na regional caso tenha, usando Selenium
                        regional_element = espera_elemento_selecionavel('//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]',driver)  # Espera pela regional na tabela
                        
                        if regional_element:  # Verifica se o elemento foi encontrado
                            regional_element[0].click()  # Clica no primeiro elemento encontrado
                            espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
                            print("Elemento encontrado:", regional_element)  # Informa que o elemento foi encontrado
                        else:
                            print("Elemento não encontrado")  # Informa que o elemento não foi encontrado
                else:
                    print("Projeto já existe, prosseguindo com a execução.")  # Informa que o projeto já existe

                # Código para clicar na regional caso tenha, usando Selenium
                regional_element = driver.find_elements(By.XPATH, '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]')  # Encontra a regional na tabela

                if regional_element:  # Verifica se o elemento foi encontrado
                    regional_element[0].click()  # Clica no primeiro elemento encontrado
                    espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
                    print("Elemento encontrado")  # Informa que o elemento foi encontrado
                else:
                    print("Elemento não encontrado")  # Informa que o elemento não foi encontrado
                
                # Remova o overlay
                remover_overlay_js(driver)            

                # Agora chama a função para abrir a pré-ativação e ativação com os parâmetros necessários
                executar_ativacao_completa(driver, aberturaNovoProjeto, id=id, cod_cir=cod_cir, ponta=ponta, solid=solid, oe=oe, 
                                       designacao=designacao, servico=servico, tecnologia=tecnologia, velocidade=velocidade, 
                                       cm=cm, pvt=pvt, telefone=telefone, novaobs=obs, modalidade=modalidade, razao=razao, cliente=cliente, endereco=endereco, 
                                       uf='', cidade='', agendamento_asta='', proprietario_router='', unidade_negocio='',ots='', priorizacao='')
            
            except UnexpectedAlertPresentException:
                tratar_alerta(driver)
                novaobs = "Alerta inesperado detectado"
                atualizar_observacao(id, novaobs)
                continue
            except Exception as e:
                novaobs = f"Erro na execução: {e}"
                atualizar_observacao(id, novaobs)
                continue
        
            end_time = time.time()
            execution_time = end_time - start_time
            print(
                f"Tempo de execução da abertura do WF para o dado {cod_cir_ponta}: {execution_time:.2f} segundos"
            )
        except UnexpectedAlertPresentException:
            print("Alerta inesperado detectado. Tratando o alerta.")  # Informa que um alerta inesperado foi detectado
            if novaobs != '':
                novaobs = 'Alerta não previsto'  # Define a mensagem de alerta inesperado
                # Atualiza diretamente o banco de dados
                atualizar_observacao(id, novaobs)  # Salva a observação no banco de dados
            tratar_alerta(driver)  # Chama função para tratar o alerta inesperado
            continue  # Continua para a próxima iteração após tratar o alerta
        except Exception as e:
            print('Erro durante a execução da consulta:', e)  # Informa erro durante a execução da consulta
            novaobs = f"Erro durante a execução da consulta: {e}"  # Define a observação de erro
            if novaobs != '':
                novaobs = 'Alerta não previsto'  # Define a mensagem de alerta inesperado
                # Atualiza diretamente o banco de dados
                atualizar_observacao(id, novaobs)  # Salva a observação no banco de dados
    time.sleep(3)
    print("Consulta concluída")
