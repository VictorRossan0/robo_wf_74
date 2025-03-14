from datetime import datetime
import time  # Importa o módulo time para operações relacionadas ao tempo
import openpyxl  # Importa openpyxl para manipulação de arquivos Excel
import os  # Importa o módulo os para interações com o sistema operacional
import mysql.connector  # Importa mysql.connector para conexão com bancos de dados MySQL
from selenium.webdriver.support.ui import WebDriverWait  # Importa WebDriverWait para esperar por elementos no Selenium
from selenium.webdriver.support import expected_conditions as EC  # Importa condições esperadas para uso com WebDriverWait
from selenium.webdriver.common.by import By  # Importa By para localizar elementos no Selenium
from selenium.common.exceptions import UnexpectedAlertPresentException  # Importa exceção para alertas inesperados no Selenium
from dotenv import load_dotenv  # Importa load_dotenv para carregar variáveis de ambiente de um arquivo .env
from Execucao.executar_ativacao import executar_ativacao_completa
from Execucao.novo_cliente import novo_cliente
from Execucao.services.tratar_alerta import tratar_alerta  # Importa função para tratar alertas no Selenium
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento, remover_overlay_js  # Importa funções para esperar por elementos e GIFs de carregamento
from Execucao.utils.cir import separar_cir_ponta  # Importa função para separar CIR e ponta
from Execucao.utils.data_verification import verificar_data  # Importa função para verificar datas
from Execucao.utils.pesquisa import preencher_pesquisa  # Importa função para preencher pesquisa no sistema
from Execucao.utils.regional import selecionar_regional  # Importa função para selecionar a regional
from Execucao.utils.velocidade import processar_velocidade  # Importa função para processar a velocidade

# Carrega as variáveis de ambiente do arquivo .env (se presente)
load_dotenv()

# Obtenha o diretório do arquivo atual (consulta.py)
current_directory = os.path.dirname(__file__)

# Faz leitura de excel
# Caminho para o arquivo
caminho_arquivo = 'C:/Users/Hitss/Downloads/cir_wf.xlsx'

# Aguarda até que o arquivo Excel esteja disponível
while not os.path.exists(caminho_arquivo):  # Enquanto o arquivo não existir
    print("Aguardando o arquivo estar disponível...")  # Imprime mensagem de espera
    time.sleep(1)  # Aguarda 1 segundo antes de verificar novamente

# Carrega o arquivo Excel e ativa a planilha
workbook = openpyxl.load_workbook(caminho_arquivo)  # Carrega o arquivo Excel
sheet = workbook.active  # Define a planilha ativa

# Limpeza dos dados: Itera sobre todas as células e garante que os valores não sejam None e sejam strings
for row in sheet.iter_rows():
    for cell in row:
        if cell.value is None:
            cell.value = ""  # Substitui None por uma string vazia
        else:
            cell.value = str(cell.value)  # Garante que o valor seja uma string

# Define listas de regionais
RCO = [  # Lista de regionais para a categoria RCO
    'Acre', 'Amazonas', 'Roraima', 'Rondônia', 'Pará', 'Amapá', 'Maranhão',
    'Mato Grosso', 'Goiás', 'Distrito Federal', 'Mato Grosso do Sul',
    'Tocantins', 'Norte', 'Centro Oeste'
]
RRS = ['Rio Grande do Sul']  # Lista de regionais para a categoria RRS
RBS = ['Bahia', 'Sergipe']  # Lista de regionais para a categoria RBS
RNE = [  # Lista de regionais para a categoria RNE
    'Piauí', 'Ceara', 'Rio Grande do Norte', 'Paraíba', 'Pernambuco',
    'Alagoas', 'Nordeste'
]
RPS = ['Paraná', 'Santa Catarina']  # Lista de regionais para a categoria RPS
RMG = ['Minas Gerais']  # Lista de regionais para a categoria RMG
RRE = ['Espírito Santo', 'Rio de Janeiro']  # Lista de regionais para a categoria RRE

def fazer_consulta(driver):  # Define a função para fazer a consulta
    # Armazena o identificador da página principal
    main_page = driver.current_window_handle  # Armazena o identificador da janela atual

    # Inicializa a linha para leitura dos dados da planilha
    novaLinha = 1  # Inicia a contagem das linhas

    # Itera por todas as linhas da planilha a partir da segunda linha
    for linha in sheet.iter_rows(min_row=2):  # Itera sobre as linhas, pulando a primeira
        # Lê os valores de cada coluna da linha
        id = linha[0].value  # Obtém o ID
        cir = linha[1].value  # Obtém o CIR
        regional = linha[2].value  # Obtém a regional
        cm = linha[3].value  # Obtém o CM
        tecnologia = linha[4].value  # Obtém a tecnologia
        servico = linha[5].value  # Obtém o serviço
        atividade_remota = linha[6].value  # Obtém a atividade remota
        designacao = linha[7].value  # Obtém a designação
        pcl = linha[8].value  # Obtém o PCL
        obs = linha[9].value  # Obtém as observações
        solid = linha[10].value  # Obtém o SOLID
        velocidade = linha[11].value  # Obtém a velocidade
        oe = linha[12].value  # Obtém o OE
        modalidade = linha[13].value  # Obtém a modalidade
        razao = linha[14].value
        cliente = linha[15].value
        cnpj = linha[16].value
        cc = linha[17].value
        cnl = linha[18].value
        contato = linha[19].value
        endereco = linha[20].value
        data_str = linha[21].value  # Obtém a data como string
        pvt = ''  # Define seu valor para pvt
        telefone = ''  # Define seu valor para telefone
        novaLinha += 1  # Incrementa o número da linha para a próxima iteração
        novaobs = ''  # Inicializa novaobs

        # Data
        if isinstance(data_str, datetime):
            data = data_str
        else:
            data_str = data_str.split()[0]
            data = datetime.strptime(data_str, "%Y-%m-%d")

        # Obter a data atual
        data_atual = datetime.now()

        # Calcular a diferença em dias
        diferenca_dias = (data_atual - data).days

        # Verificar se a diferença é maior do que 2 dias
        if diferenca_dias >= 2:
            print("A diferença é maior do que 2 dias. Atualizando observações...")
            novaobs = "WF já antigo prosseguir para o próximo"
            linha[9].value = novaobs
            workbook.save(caminho_arquivo)
            continue
        
        # Processamento de velocidade
        velocidade = processar_velocidade(velocidade)  # Processa a velocidade

        # Separando o CIR da ponta
        cir, ponta = separar_cir_ponta(cir)  # Separa CIR e ponta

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

            # Aguarda e clica no elemento de regional
            elemento_regional = espera_elemento_selecionavel('//*[@id="MainContent_ddlRegional"]', driver)  # Espera pelo elemento de regional
            elemento_regional.click()  # Clica no elemento de regional
            print("Click em 'Regional'")  # Informa que o clique foi realizado
            
            # Aguarda o GIF de carregamento
            espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF

            # Seleciona a regional com base nos critérios definidos
            selecionar_regional(elemento_regional, regional, cm, RMG, RPS, RRS, RRE, RCO, RBS, RNE)  # Seleciona a regional

            # Aguarda o carregamento da página após a seleção
            espera_gif_carregamento(driver)  # Espera pelo carregamento do GIF
            
            # Preenche o campo de pesquisa com o CIR
            preencher_pesquisa(driver, cir)  # Preenche o campo de pesquisa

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
                        
                        selecionar_regional(regional_select_element, regional, cm, RMG, RPS, RRS, RRE, RCO, RBS, RNE)  # Seleciona a regional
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

                # Chama função para abrir a pré-ativação e ativação com os parâmetros necessários
                executar_ativacao_completa(driver, aberturaNovoProjeto, id=id,
                            cir=cir, ponta=ponta, solid=solid, oe=oe, ots='', priorizacao='', 
                            designacao=designacao, servico=servico, tecnologia=tecnologia, 
                            velocidade=velocidade, cm=cm, pvt=pvt, telefone=telefone, 
                            agendamento_asta='', proprietario_router='', unidade_negocio='', 
                            atividade_remota=atividade_remota, pcl=pcl, novaobs=obs, 
                            caminho_arquivo=caminho_arquivo, numero_projeto='', 
                            workbook=workbook, sheet=sheet, novaLinha=novaLinha, modalidade=modalidade, razao=razao, cliente=cliente, endereco=endereco, uf='', cidade='')
            
            except UnexpectedAlertPresentException:
                print("Alerta inesperado presente. Continuando para o próximo item...")  # Informa que um alerta inesperado foi encontrado
                tratar_alerta(driver)  # Chama função para tratar o alerta
                continue  # Continua para a próxima iteração após tratar o alerta
            except Exception as e:
                print('Erro ao buscar ou salvar informações do projeto:', e)  # Informa erro ao buscar ou salvar
                novaobs = f"Erro ao buscar ou salvar informações do projeto: {e}"  # Define a observação de erro
                sheet['J' + str(novaLinha)].value = novaobs  # Atualiza a planilha com a observação de erro
                workbook.save(caminho_arquivo)  # Salva as alterações no arquivo Excel
        
            end_time = time.time()
            execution_time = end_time - start_time
            print(
                f"Tempo de execução da abertura do WF para o dado {cir}: {execution_time:.2f} segundos"
            )
        except UnexpectedAlertPresentException:
            print("Alerta inesperado detectado. Tratando o alerta.")  # Informa que um alerta inesperado foi detectado
            if novaobs != '':
                sheet['J' + str(novaLinha)].value = 'Alerta não previsto'  # Atualiza a planilha com a observação de alerta não previsto
                workbook.save(caminho_arquivo)  # Salva as alterações no arquivo Excel
            tratar_alerta(driver)  # Chama função para tratar o alerta inesperado
            continue  # Continua para a próxima iteração após tratar o alerta
        except Exception as e:
            print('Erro durante a execução da consulta:', e)  # Informa erro durante a execução da consulta
            novaobs = f"Erro durante a execução da consulta: {e}"  # Define a observação de erro
            if novaobs != '':
                sheet['J' + str(novaLinha)].value = novaobs  # Atualiza a planilha com a observação de erro
                workbook.save(caminho_arquivo)  # Salva as alterações no arquivo Excel
    time.sleep(3)  # Aguarda 3 segundos antes de finalizar
    print("Consulta concluída")  # Informa que a consulta foi concluída