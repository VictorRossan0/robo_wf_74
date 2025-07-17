import logging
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


def processar_linha(driver, linha):
    """
    Processa uma linha de dados do banco, realizando as validações e execuções necessárias.
    """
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
        logging.info(
            f"ID {id}: A diferença é maior do que 2 dias. Atualizando observações no banco..."
        )
        novaobs = "WF já antigo prosseguir para o próximo"
        atualizar_observacao(id, novaobs)
        return

    # Se tecnologia vier como None ou vazio, define como 'ACESSO CLIENTE'
    if not tecnologia:
        tecnologia = 'ACESSO CLIENTE'

    if tecnologia == 'BL TERCEIRO':
        tecnologia = 'ACESSO TERCEIROS'
    elif tecnologia == 'BLC + CPE' or tecnologia == 'BLC COM INFRA':
        tecnologia = 'BLC'

    if cliente == 'AEC CENTRO' and not tecnologia:
        tecnologia = 'ACESSO CLIENTE'

    # Condição para verificar se algum dado está faltando
    if (not designacao or not solid or not oe or not modalidade or not razao
            or not cliente or not cnpj or not cc or not contato or not endereco
            or not created_at):
        logging.warning(f"ID {id}: Está faltando algum dado ou já foi feito")
        if not obs:
            novaobs = "Faltando dado"
            atualizar_observacao(id, novaobs)
        return

    # Verificar e corrigir tecnologia para "banda larga"
    if servico == 'banda larga' and not tecnologia:
        tecnologia = '3G/4G'

    # Ignora caso o serviço não seja adequado
    if servico not in ['INTERNET', 'VIPLINE'] and not any(x in servico.lower(
    ) for x in ['banda larga', 'sdwan terceiro', 'infosat-prime', 'ipsat']):
        novaobs = "Não necessita de WF - Não é Internet, Banda Larga, Sdwan, ou Vipline"
        atualizar_observacao(id, novaobs)
        return

    if servico == "SDWAN TERCEIRO":
        servico = '300'

    if cliente == "CREFISA" and servico == "SDWAN TERCEIRO":
        try:
            novaobs = "Não necessita de WF - Feito um único WF"
            atualizar_observacao(id, novaobs)
            return
        except Exception:
            logging.exception(
                f"ID {id}: Erro ao atualizar o banco de dados para CREFISA/SDWAN TERCEIRO"
            )
            return

    velocidade = processar_velocidade(velocidade)
    cod_cir, ponta = separar_cir_ponta(cod_cir_ponta)

    logging.info(f"ID {id}: Iniciando consulta")
    try:
        start_time = time.time()
        remover_overlay_js(driver)

        elemento_consulta = espera_elemento_selecionavel(
            '//*[@id="NavigationMenu"]/ul/li[5]/a', driver)
        time.sleep(5)
        if elemento_consulta:
            elemento_consulta.click()
            logging.info(f"ID {id}: Click em Consulta")
        else:
            logging.error(f"Elemento consulta não encontrado ({id}).")

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]')))
        logging.info(f"ID {id}: Página de consulta carregada com sucesso")

        elemento_regional = espera_elemento_selecionavel(
            '//*[@id="MainContent_ddlRegional"]', driver)

        if elemento_regional:
            elemento_regional.click()
            logging.info(f"ID {id}: Click em 'Regional'")
            espera_gif_carregamento(driver)
            regional_obtida = obter_regional(regional)
            if regional_obtida:
                selecionar_regional(elemento_regional, regional_obtida)
            else:
                logging.error(
                    f"ID {id}: Regional não foi determinada corretamente.")
                novaobs = "Regional não determinada"
                atualizar_observacao(id, novaobs)
                return
        else:
            logging.error(
                f"ID {id}: Elemento de seleção de regional não encontrado.")
            novaobs = "Elemento de seleção de regional não encontrado"
            atualizar_observacao(id, novaobs)
            return

        espera_gif_carregamento(driver)
        pesquisa_ok = preencher_pesquisa(driver, cod_cir)
        if not pesquisa_ok:
            logging.error(f"ID {id}: Erro durante a execução da pesquisa")
            novaobs = "Erro durante a execução da pesquisa"
            atualizar_observacao(id, novaobs)
            return

        try:
            consulta = ''
            try:
                imagem_nenhum_resultado = driver.find_elements(
                    By.XPATH,
                    '//*[@id="MainContent_grdResultadoPesquisa"]//td[contains(text(), "Nenhum resultado encontrado")]'
                )
                if imagem_nenhum_resultado:
                    consulta = "nenhum resultado encontrado"
                else:
                    logging.info(
                        f"ID {id}: Elemento para nenhum resultado não encontrado na página."
                    )
            except Exception:
                logging.exception(
                    f"ID {id}: Erro ao verificar a existência do projeto")

            aberturaNovoProjeto = False

            if 'nenhum' in consulta.lower():
                logging.info(f"ID {id}: Início novo projeto")
                aberturaNovoProjeto = True
                remover_overlay_js(driver)
                novo_cliente(driver,
                             razao=razao,
                             cliente=cliente,
                             cnpj=cnpj,
                             cc=cc,
                             endereco=endereco,
                             cnl=cnl,
                             contato=contato)
                novo_projeto_botao = driver.find_element(
                    By.XPATH, '//a[contains(text(), "Novo Projeto")]')

                if novo_projeto_botao:
                    remover_overlay_js(driver)
                    novo_projeto_botao.click()
                    espera_gif_carregamento(driver)
                    regional_select_element = espera_elemento_selecionavel(
                        '//*[@id="MainContent_cboRegional"]', driver)
                    regional_select_element.click()
                    regional_obtida = obter_regional(regional)
                    selecionar_regional(regional_select_element,
                                        regional_obtida)
                    logging.info(f"ID {id}: Click em 'Regional'")
                    espera_gif_carregamento(driver)
                    projeto_modelo_select = espera_elemento_selecionavel(
                        '//*[@id="MainContent_cboProjetoModelo"]', driver)
                    projeto_modelo_select.click()
                    logging.info(f"ID {id}: Click em 'Projeto Modelo'")
                    espera_gif_carregamento(driver)
                    option_executar_mux = projeto_modelo_select.find_element(
                        By.XPATH,
                        './/option[contains(text(), "Executar Mux e Ativar Serviço")]'
                    )
                    option_executar_mux.click()
                    logging.info(
                        f"ID {id}: Click em 'Executar Mux e Ativar Serviço'")
                    espera_gif_carregamento(driver)
                    botao_criar = espera_elemento_selecionavel(
                        '//*[@id="MainContent_btnSalvar"]', driver)
                    botao_criar.click()
                    tratar_alerta(driver)
                    logging.info(f"ID {id}: Novo projeto salvo com sucesso")
                    espera_gif_carregamento(driver)
                else:
                    regional_element = espera_elemento_selecionavel(
                        '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]',
                        driver)
                    if regional_element:
                        regional_element[0].click()
                        espera_gif_carregamento(driver)
                        logging.info(
                            f"ID {id}: Elemento encontrado na tabela de regionais"
                        )
                    else:
                        logging.error(
                            f"ID {id}: Elemento não encontrado na tabela de regionais"
                        )
            else:
                logging.info(
                    f"ID {id}: Projeto já existe, prosseguindo com a execução."
                )

            regional_element = driver.find_elements(
                By.XPATH,
                '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]'
            )
            if regional_element:
                regional_element[0].click()
                espera_gif_carregamento(driver)
                logging.info(
                    f"ID {id}: Elemento encontrado na tabela de regionais")
            else:
                logging.error(
                    f"ID {id}: Elemento não encontrado na tabela de regionais")

            remover_overlay_js(driver)

            executar_ativacao_completa(driver,
                                       aberturaNovoProjeto=aberturaNovoProjeto,
                                       id=id,
                                       cod_cir=cod_cir,
                                       ponta=ponta,
                                       solid=solid,
                                       oe=oe,
                                       designacao=designacao,
                                       servico=servico,
                                       tecnologia=tecnologia,
                                       velocidade=velocidade,
                                       cm=cm,
                                       pvt=pvt,
                                       telefone=telefone,
                                       novaobs=obs,
                                       modalidade=modalidade,
                                       razao=razao,
                                       cliente=cliente,
                                       endereco=endereco,
                                       uf='',
                                       cidade='',
                                       agendamento_asta='',
                                       proprietario_router='',
                                       unidade_negocio='',
                                       ots='',
                                       priorizacao='')

        except UnexpectedAlertPresentException:
            tratar_alerta(driver)
            novaobs = "Alerta inesperado detectado"
            atualizar_observacao(id, novaobs)
            return
        except Exception:
            novaobs = f"Erro na execução"
            atualizar_observacao(id, novaobs)
            logging.exception(f"ID {id}: Erro na execução da consulta interna")
            return

        end_time = time.time()
        execution_time = end_time - start_time
        logging.info(
            f"ID {id}: Tempo de execução da abertura do WF para o dado {cod_cir_ponta}: {execution_time:.2f} segundos"
        )
    except UnexpectedAlertPresentException:
        logging.warning(
            f"ID {id}: Alerta inesperado detectado. Tratando o alerta.")
        novaobs = 'Alerta não previsto'
        atualizar_observacao(id, novaobs)
        tratar_alerta(driver)
    except Exception:
        logging.exception(f"ID {id}: Erro durante a execução da consulta")
        novaobs = 'Alerta não previsto'
        atualizar_observacao(id, novaobs)


def fazer_consulta(driver):
    """
    Executa a consulta e processamento dos dados do banco, interagindo com o sistema via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium já autenticado e pronto para uso.

    Retorno:
    - None. Atualiza observações no banco conforme o processamento.
    """
    dados = obter_dados(limite=1000)
    logging.info(f"{len(dados)} registros encontrados para processar.")
    # pprint(dados)  # Descomente se quiser ver os dados no log

    for linha in dados:
        try:
            processar_linha(driver, linha)
        except Exception:
            logging.exception(f"Erro ao processar linha ID {linha.get('id')}")
            atualizar_observacao(linha.get('id'), "Alerta não previsto")
            continue

    time.sleep(3)
    logging.info("Consulta concluída")
