import logging
from pprint import pprint
import asyncio
import pandas as pd
from datetime import datetime
from Execucao.executar_ativacao import executar_ativacao_completa
# from Execucao.novo_cliente import novo_cliente  # DESABILITADO - não usar cadastro de cliente
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento, remover_overlay_js
from Execucao.utils.cir import separar_cir_ponta
from Execucao.utils.pesquisa import preencher_pesquisa
from Execucao.utils.regional import selecionar_regional
from Execucao.utils.velocidade import processar_velocidade
from Config.config import atualizar_observacao, obter_dados
from Config.excel_reader import obter_dados_excel, atualizar_observacao_excel, atualizar_tempo_execucao_excel, validar_estrutura_excel
from Config.timeouts import *  # Importa todas as configurações de timeout
from data.regionais.regionais import obter_regional


async def processar_linha(page, linha):
    """
    Processa uma linha de dados do Excel, realizando as validações e execuções necessárias.
    Inclui medição de tempo de execução para cada caso.
    """
    import time
    
    # =====================================
    # INÍCIO DA MEDIÇÃO DE TEMPO
    # =====================================
    tempo_inicio = time.time()
    
    id = linha["id"]
    cod_cir_ponta = linha["cod_cir_ponta"]
    
    print(f"[TEMPO] ID {id}: ⏱️ Iniciando processamento...")
    logging.info(f"[TEMPO] ID {id}: Tempo de execução iniciado")
    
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
    # Novos campos do Excel
    atividade_remota = linha.get("atividade_remota", "Presencial")
    pcl = linha.get("pcl", "Não")
    pvt = ''
    telefone = ''
    novaobs = ''

    # Log dos novos campos para debug
    logging.info(f"ID {id}: Atividade Remota: {atividade_remota}, PCL: {pcl}")

    # Verificação opcional de tempo (somente se created_at existir e não for NaN)
    try:
        if pd.notna(created_at):
            # Se por algum motivo vier como string, faz a conversão
            if isinstance(created_at, str):
                created_at = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")

            data = created_at.date()  # Converte datetime para date
            data_atual = datetime.now().date()  # Mantém como date

            diferenca_dias = (data_atual - data).days  # Agora ambos são date

            if diferenca_dias >= 2:
                logging.info(
                    f"ID {id}: A diferença é maior do que 2 dias. Atualizando observações..."
                )
                novaobs = "WF já antigo prosseguir para o próximo"
                atualizar_observacao_excel(id, novaobs)
                return
    except Exception as e:
        logging.info(f"ID {id}: Ignorando verificação de tempo - {e}")

    if tecnologia == "ACESSO CLIENTE":
        tecnologia = '3G/4G'
    
    if tecnologia == "ACESSO TERCEIROS":
        tecnologia = 'ACESSO TERCEIRO'

    # Se tecnologia vier como None ou vazio, define como '3G/4G'
    if not tecnologia:
        tecnologia = '3G/4G'

    if tecnologia == 'BL TERCEIRO':
        tecnologia = 'ACESSO TERCEIROS'
    elif tecnologia == 'BLC + CPE' or tecnologia == 'BLC COM INFRA':
        tecnologia = 'BLC'

    if cliente == 'AEC CENTRO' and not tecnologia:
        tecnologia = '3G/4G'

    # Condição para verificar se algum dado está faltando (somente campos necessários para workflow simplificado)
    if (not designacao or not solid or not oe or not modalidade or not razao or not cliente):
        logging.warning(f"ID {id}: Está faltando algum dado essencial")
        if not obs:
            novaobs = "Faltando dado"
            atualizar_observacao_excel(id, novaobs)
        return

    # Verificar e corrigir tecnologia para "banda larga"
    if servico == 'banda larga' and not tecnologia:
        tecnologia = '3G/4G'

    # Ignora caso o serviço não seja adequado
    if servico not in ['INTERNET', 'VIPLINE'] and not any(x in servico.lower(
    ) for x in ['banda larga', 'sdwan terceiro', 'infosat-prime', 'ipsat']):
        novaobs = "Não necessita de WF - Não é Internet, Banda Larga, Sdwan, ou Vipline"
        atualizar_observacao_excel(id, novaobs)
        return

    if servico == "SDWAN TERCEIRO":
        servico = '300'

    if cliente == "CREFISA" and servico == "SDWAN TERCEIRO":
        try:
            novaobs = "Não necessita de WF - Feito um único WF"
            atualizar_observacao_excel(id, novaobs)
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
        start_time = asyncio.get_event_loop().time()

        # Aguardar carregamento completo da página antes de qualquer interação
        await page.wait_for_load_state('networkidle', timeout=NETWORK_TIMEOUT)
        await asyncio.sleep(MEDIUM_DELAY)

        # Remover possíveis overlays JavaScript
        await remover_overlay_js(page)

        # Aguardar jQuery carregar (comum em sistemas antigos)
        await page.wait_for_function("typeof jQuery !== 'undefined'",
                                     timeout=JQUERY_TIMEOUT)
        await asyncio.sleep(SHORT_DELAY)

        # Aguardar controles ASP.NET e jQuery serem inicializados
        try:
            await page.wait_for_function("""
                () => {
                    // Verificar se jQuery está carregado e pronto
                    if (typeof $ !== 'undefined' && $.isReady) {
                        // Verificar se os menus estão inicializados
                        const menu = document.getElementById('NavigationMenu');
                        if (menu) {
                            // Para ASP.NET, aguardar controles serem inicializados
                            const links = menu.querySelectorAll('a[href*="consulta"]');
                            return links.length > 0;
                        }
                    }
                    return false;
                }
            """,
                                         timeout=MENU_TIMEOUT)
            logging.info(
                f"ID {id}: jQuery e controles de menu carregados com sucesso")
        except Exception as e:
            logging.warning(f"ID {id}: Timeout aguardando jQuery/menu: {e}")

        # Aguardar um pouco mais para estabilizar
        await asyncio.sleep(2)

        # Seletores otimizados para aplicações ASP.NET antigas
        elemento_consulta = None
        seletores_consulta = [
            # Seletor específico para o link de consulta
            '//a[@href="/wfep/relatorios/consulta/default.aspx"]',
            # Seletor por texto exato (mais confiável em sistemas antigos)
            '//a[normalize-space(text())="Consulta"]',
            # Seletor original como fallback
            '//*[@id="NavigationMenu"]/ul/li[5]/a',
            # Seletor por href parcial
            '//a[contains(@href, "consulta/default.aspx")]',
            # Seletor mais específico com classe CSS
            '//a[@class="popout level1 static"][contains(@href, "consulta")]',
            # Seletor CSS alternativo
            '#NavigationMenu a[href*="consulta"]',
            # Seletor por texto simples
            'text=Consulta'
        ]

        for seletor in seletores_consulta:
            try:
                # Aguardar elemento aparecer antes de tentar interagir
                await page.wait_for_selector(seletor,
                                             timeout=CONSULTATION_TIMEOUT,
                                             state='visible')
                elemento_consulta = await espera_elemento_selecionavel(
                    page, seletor)
                if elemento_consulta:
                    logging.info(
                        f"ID {id}: Elemento consulta encontrado com seletor: {seletor}"
                    )
                    break
            except Exception as e:
                logging.warning(f"ID {id}: Seletor {seletor} falhou: {e}")
                continue

        if not elemento_consulta:
            logging.error(
                f"ID {id}: Nenhum seletor de consulta funcionou. Verificando elementos disponíveis..."
            )
            # Debug: listar links disponíveis
            try:
                links = await page.query_selector_all('a')
                for i, link in enumerate(
                        links[:10]):  # Mostrar apenas os primeiros 10
                    href = await link.get_attribute('href')
                    text = await link.text_content()
                    logging.info(
                        f"ID {id}: Link {i}: href='{href}' text='{text}'")
            except Exception:
                pass

        await asyncio.sleep(3)  # Aguardar mais tempo para sistemas antigos
        if elemento_consulta:
            await elemento_consulta.click()
            logging.info(f"ID {id}: Click em Consulta")
            # Aguardar um pouco mais após o clique para garantir o carregamento
            await asyncio.sleep(3)
        else:
            logging.error(f"Elemento consulta não encontrado ({id}).")
            return

        # Tentar aguardar a página de consulta carregar com múltiplas tentativas
        try:
            await page.wait_for_selector('//*[@id="Form1"]', timeout=NAVIGATION_TIMEOUT)
            logging.info(f"ID {id}: Página de consulta carregada com sucesso")
        except Exception as e:
            logging.error(
                f"ID {id}: Timeout ao aguardar carregamento da página de consulta: {e}"
            )
            # Tentar aguardar um seletor alternativo
            try:
                await page.wait_for_selector(
                    '//*[@id="MainContent_ddlRegional"]', timeout=ELEMENT_TIMEOUT)
                logging.info(
                    f"ID {id}: Página carregada - elemento regional encontrado"
                )
            except Exception as e2:
                logging.error(
                    f"ID {id}: Falha completa no carregamento da página: {e2}")
                return

        elemento_regional = await espera_elemento_selecionavel(
            page, '//*[@id="MainContent_ddlRegional"]')

        if elemento_regional:
            await elemento_regional.click()
            logging.info(f"ID {id}: Click em 'Regional'")
            await espera_gif_carregamento(page)
            regional_obtida = obter_regional(regional)
            if regional_obtida:
                await selecionar_regional(elemento_regional, regional_obtida)
            else:
                logging.error(
                    f"ID {id}: Regional não foi determinada corretamente.")
                novaobs = "Regional não determinada"
                atualizar_observacao_excel(id, novaobs)
                return
        else:
            logging.error(
                f"ID {id}: Elemento de seleção de regional não encontrado.")
            novaobs = "Elemento de seleção de regional não encontrado"
            atualizar_observacao_excel(id, novaobs)
            return

        await espera_gif_carregamento(page)
        pesquisa_ok = await preencher_pesquisa(page, cod_cir)
        if not pesquisa_ok:
            logging.error(f"ID {id}: Erro durante a execução da pesquisa")
            novaobs = "Erro durante a execução da pesquisa"
            atualizar_observacao_excel(id, novaobs)
            return

        try:
            consulta = ''
            try:
                # Verifica se existe a mensagem "Nenhum resultado encontrado" com seletores baseados na estrutura real
                seletores_nenhum_resultado = [
                    # Seletor baseado na estrutura exata fornecida
                    '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr/td[contains(text(), "Nenhum resultado encontrado")]',
                    # Seletor mais específico com colspan
                    '//*[@id="MainContent_grdResultadoPesquisa"]//td[@colspan="12"][contains(text(), "Nenhum resultado encontrado")]',
                    # Seletor CSS equivalente
                    '#MainContent_grdResultadoPesquisa tbody tr td',
                    # Seletores alternativos
                    '//*[@id="MainContent_grdResultadoPesquisa"]//td[contains(text(), "Nenhum resultado")]',
                    '//td[contains(text(), "Nenhum resultado encontrado")]',
                    '//*[contains(text(), "Nenhum resultado encontrado")]'
                ]

                imagem_nenhum_resultado = None
                for seletor in seletores_nenhum_resultado:
                    try:
                        elementos = await page.query_selector_all(seletor)
                        if elementos:
                            # Verificar se algum elemento contém realmente o texto esperado
                            for elemento in elementos:
                                texto = await elemento.text_content()
                                if texto and "nenhum resultado encontrado" in texto.lower(
                                ):
                                    imagem_nenhum_resultado = elementos
                                    consulta = "nenhum resultado encontrado"
                                    logging.info(
                                        f"ID {id}: Mensagem 'Nenhum resultado encontrado' detectada com seletor: {seletor}, texto: '{texto.strip()}'"
                                    )
                                    break
                        if imagem_nenhum_resultado:
                            break
                    except Exception as e:
                        logging.debug(
                            f"ID {id}: Seletor {seletor} falhou: {e}")
                        continue

                if not imagem_nenhum_resultado:
                    logging.info(
                        f"ID {id}: Nenhuma mensagem de 'resultado não encontrado' detectada - projeto pode existir"
                    )
                    # Vamos também verificar se há dados na tabela de resultados
                    try:
                        linhas_resultado = await page.query_selector_all(
                            '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr'
                        )
                        logging.info(
                            f"ID {id}: Encontradas {len(linhas_resultado)} linhas na tabela de resultados"
                        )
                    except Exception as e:
                        logging.debug(
                            f"ID {id}: Erro ao verificar linhas da tabela: {e}"
                        )

            except Exception as e:
                logging.exception(
                    f"ID {id}: Erro ao verificar a existência do projeto: {e}")

            aberturaNovoProjeto = False

            if 'nenhum' in consulta.lower():
                logging.info(f"ID {id}: Início novo projeto")
                aberturaNovoProjeto = True
                await remover_overlay_js(page)

                # =====================================
                # CONFIGURAÇÃO: IGNORAR CADASTRO DE CLIENTE
                # Pulando toda a parte de "Novo Cliente" conforme solicitado
                # =====================================
                print(f"[INFO] ID {id}: Pulando cadastro de cliente - indo direto para Novo Projeto")
                logging.info(f"ID {id}: Cadastro de cliente DESABILITADO - processando apenas Novo Projeto")

                # 1º Passo: REMOVIDO - Não vai mais clicar em Cliente nem cadastrar
                # 2º Passo: REMOVIDO - Não vai mais chamar novo_cliente()
                
                # DIRETO PARA NOVO PROJETO:
                novo_projeto_botao = await page.query_selector(
                    '//a[contains(text(), "Novo Projeto")]')

                if novo_projeto_botao:
                    await remover_overlay_js(page)
                    await novo_projeto_botao.click()
                    await espera_gif_carregamento(page)
                    regional_select_element = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_cboRegional"]')
                    await regional_select_element.click()
                    regional_obtida = obter_regional(regional)
                    await selecionar_regional(regional_select_element,
                                              regional_obtida)
                    logging.info(f"ID {id}: Click em 'Regional'")
                    await espera_gif_carregamento(page)

                    # 3º Passo: Clicar em Projeto Modelo e selecionar "Executar Mux e Ativar Serviço"
                    try:
                        projeto_modelo_select = await espera_elemento_selecionavel(
                            page, '//*[@id="MainContent_cboProjetoModelo"]')
                        
                        # Selecionar diretamente a opção usando o valor ou texto
                        await projeto_modelo_select.select_option(label="Executar Mux e Ativar Serviço")
                        logging.info(f"ID {id}: Selecionado 'Executar Mux e Ativar Serviço' no Projeto Modelo")
                        await espera_gif_carregamento(page)
                        
                    except Exception as e:
                        logging.warning(f"ID {id}: Erro com select_option, tentando método alternativo: {e}")
                        # Método alternativo caso select_option não funcione
                        try:
                            projeto_modelo_select = await espera_elemento_selecionavel(
                                page, '//*[@id="MainContent_cboProjetoModelo"]')
                            await projeto_modelo_select.click()
                            logging.info(f"ID {id}: Click em 'Projeto Modelo' dropdown")
                            await espera_gif_carregamento(page)
                            
                            # Aguardar um pouco para o dropdown carregar
                            await asyncio.sleep(1)
                            
                            option_executar_mux = await page.query_selector(
                                '//*[@id="MainContent_cboProjetoModelo"]//option[contains(text(), "Executar Mux e Ativar Serviço")]'
                            )
                            if option_executar_mux:
                                await option_executar_mux.click()
                                logging.info(f"ID {id}: Click em 'Executar Mux e Ativar Serviço'")
                                await espera_gif_carregamento(page)
                            else:
                                logging.error(f"ID {id}: Opção 'Executar Mux e Ativar Serviço' não encontrada")
                                return
                        except Exception as e2:
                            logging.error(f"ID {id}: Falha completa ao selecionar projeto modelo: {e2}")
                            return

                    # 4º Passo: Esperar carregar a página completamente e clicar em "MainContent_btnSalvar"
                    await asyncio.sleep(3)  # Aguardar página carregar completamente

                    botao_criar = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnSalvar"]')
                    await botao_criar.click()
                    await tratar_alerta(page)
                    logging.info(f"ID {id}: Novo projeto salvo com sucesso")
                    await espera_gif_carregamento(page)
                else:
                    regional_element = await page.query_selector_all(
                        '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]'
                    )
                    if regional_element:
                        await regional_element[0].click()
                        await espera_gif_carregamento(page)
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

            # Verifica se existe linha de resultado para clicar
            regional_element = await page.query_selector_all(
                '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr[2]/td[1]'
            )
            if regional_element:
                await regional_element[0].click()
                await espera_gif_carregamento(page)
                logging.info(
                    f"ID {id}: Elemento encontrado na tabela de regionais")
            else:
                logging.error(
                    f"ID {id}: Elemento não encontrado na tabela de regionais")

            await remover_overlay_js(page)

            await executar_ativacao_completa(
                page,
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
                atividade_remota=atividade_remota,  # Novo campo
                pcl=pcl,  # Novo campo
                ots='',
                priorizacao='')

        except Exception as e:
            logging.warning(f"ID {id}: Erro detectado: {e}")
            await tratar_alerta(page)
            novaobs = "Alerta inesperado detectado"
            atualizar_observacao_excel(id, novaobs)
            return

        end_time = asyncio.get_event_loop().time()
        execution_time = end_time - start_time
        logging.info(
            f"ID {id}: Tempo de execução da abertura do WF para o dado {cod_cir_ponta}: {execution_time:.2f} segundos"
        )
    except Exception as e:
        logging.warning(f"ID {id}: Alerta inesperado detectado: {e}")
        novaobs = 'Alerta não previsto'
        atualizar_observacao_excel(id, novaobs)
        await tratar_alerta(page)
    except Exception:
        logging.exception(f"ID {id}: Erro durante a execução da consulta")
        novaobs = 'Alerta não previsto'
        atualizar_observacao_excel(id, novaobs)
    
    finally:
        # =====================================
        # FINALIZAÇÃO DA MEDIÇÃO DE TEMPO
        # =====================================
        tempo_fim = time.time()
        tempo_execucao = tempo_fim - tempo_inicio
        
        print(f"[TEMPO] ID {id}: ✅ Processamento concluído em {tempo_execucao:.2f}s")
        logging.info(f"[TEMPO] ID {id}: Tempo total de execução: {tempo_execucao:.2f} segundos")
        
        # Salva o tempo de execução no Excel
        try:
            atualizar_tempo_execucao_excel(id, tempo_execucao)
            logging.info(f"[TEMPO] ID {id}: Tempo de execução salvo no Excel com sucesso")
        except Exception as e:
            logging.error(f"[TEMPO] ID {id}: Erro ao salvar tempo de execução no Excel: {e}")


async def fazer_consulta(page):
    """
    Executa a consulta e processamento dos dados do Excel, interagindo com o sistema via Playwright.

    Parâmetros:
    - page: Page do Playwright já autenticado e pronto para uso.

    Retorno:
    - None. Processa os dados do Excel sem salvar no banco de dados.
    """
    # Verifica se o arquivo Excel existe e tem estrutura correta
    if not validar_estrutura_excel("cir_wf.xlsx"):
        logging.error("Arquivo Excel não encontrado ou estrutura inválida. Criando arquivo exemplo...")
        criar_arquivo_excel_exemplo()
        return
    
    # Lê dados do Excel (limitado a 50 casos como configurado no main.py)
    dados = obter_dados_excel("cir_wf.xlsx", limite=50)
    logging.info(f"{len(dados)} registros encontrados no Excel para processar.")
    print(f"[EXCEL] Processando {len(dados)} casos do arquivo cir_wf.xlsx")
    
    if not dados:
        logging.warning("Nenhum dado encontrado no arquivo Excel")
        return
    
    # Processa cada linha do Excel
    for linha in dados:
        try:
            await processar_linha(page, linha)
        except Exception as e:
            logging.exception(f"Erro ao processar linha ID {linha.get('id')}: {e}")
            # Em vez de salvar no banco, apenas loga o erro
            atualizar_observacao_excel(linha.get('id'), "Alerta não previsto")
            continue

    await asyncio.sleep(3)
    logging.info("Consulta do Excel concluída")


def criar_arquivo_excel_exemplo():
    """
    Cria um arquivo Excel de exemplo com a estrutura correta.
    """
    import pandas as pd
    
    dados_exemplo = [
        {
            'id': 1,
            'cir': '2390598',
            'regional': 'CENTRO OESTE',
            'cm': 'BSA',
            'tecnologia': 'ACESSO TERCEIROS',
            'servico': 'INTERNET',
            'atividade_remota': 'Presencial',
            'designacao': 'BSA/IP/30337',
            'pcl': 'Não',
            'obs': '',
            'solid': '1234567',
            'velocidade': '20000M',
            'oe': '11015/2025',
            'modalidade': 'BLD',
            'razao': 'TELMEX DO BRASIL S/A',
            'cliente': 'TELMEX BRASIL',
            'cnpj': '00000000146056',
            'cc': '000000161450100',
            'cnl': 'BSA',
            'contato': '11 959756594',
            'endereco': 'GRANJA DO TORTO, Número: 0, Bairro: GRANJA DO TORTO, Cidade: BRASILIA, UF: DF'
        }
    ]
    
    df = pd.DataFrame(dados_exemplo)
    df.to_excel('cir_wf_exemplo.xlsx', index=False)
    logging.info("Arquivo de exemplo criado: cir_wf_exemplo.xlsx")
    print("[INFO] Arquivo de exemplo criado: cir_wf_exemplo.xlsx")
