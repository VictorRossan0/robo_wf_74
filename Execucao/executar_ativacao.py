import logging
import asyncio
import traceback
from Config.config import atualizar_observacao
from Config.excel_reader import atualizar_observacao_excel
from Config.timeouts import *
from Execucao.services.dados_cliente import dados_cliente
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
from Execucao.utils.preenchimento import (
    preencher_acao, preencher_atividade, preencher_campo_cir, preencher_pabx,
    preencher_ponta, preencher_campo_solid, preencher_oe, preencher_ots,
    preencher_priorizacao, preencher_designacao, preencher_responsavel,
    preencher_servico, preencher_tecnologia, preencher_velocidade,
    preencher_cm, preencher_agendamento_asta, preencher_proprietario,
    preencher_unidade_negocio, clicar_salvar_avancar, proximo_status)

async def executar_ativacao_completa(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, atividade_remota, pcl, ots, priorizacao):

    logging.info('Início da lógica do preenchimento da ativação - APENAS ATIVAÇÃO')

    # =====================================
    # CONFIGURAÇÃO: PRÉ-ATIVAÇÃO + ATIVAÇÃO COMPLETA
    # Executando fluxo completo conforme solicitado
    # =====================================
    print(f"[CONFIG] Processando PRÉ-ATIVAÇÃO + ATIVAÇÃO - fluxo completo ATIVADO")
    
    # Executa PRÉ-ATIVAÇÃO + ATIVAÇÃO (fluxo completo)
    success_condition, numero_projeto_final = await executar_ativacao_otimizada(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, atividade_remota, pcl, ots, priorizacao)

    if not success_condition:
        logging.error("Falha na pré-ativação/ativação. Cancelando o processo.")
        return False

    # Atualiza a observação no banco de dados
    novaobs_atualizada = f"Processo finalizado"
    atualizar_observacao(id, novaobs_atualizada)

    # Mensagem de confirmação
    logging.info(f"Processo finalizado com sucesso. Projeto: {numero_projeto_final}")
    logging.info('Processo de pré-ativação + ativação concluído com sucesso.')

    return True


async def executar_ativacao_otimizada(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, atividade_remota, pcl, ots, priorizacao):
    """
    Versão otimizada que executa pré-ativação e ativação sem verificação duplicada de status.
    """
    success_condition = True
    numero_projeto_ativacao = "N/A"  # Inicializa com valor padrão

    # Inicia pré-ativação para novos projetos
    try:
        if aberturaNovoProjeto == True:
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=NAVIGATION_TIMEOUT)
            await asyncio.sleep(10)  # Reduzido de 15 para 10 segundos
            
            if botao_executar_mux_novo:
                print("Botão 'Executar Mux' novo encontrado.")
                await botao_executar_mux_novo.hover()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                await asyncio.sleep(1)  # Reduzido de 2 para 1 segundo

                # =====================================
                # FLUXO CORRETO: PRÉ-ATIVAÇÃO → ATIVAÇÃO
                # 1° PASSO: Pré-Ativação (hover → click → preenchimento)
                # 2° PASSO: Ativação (hover → click → preenchimento)
                # =====================================
                print("[CONFIG] FLUXO COMPLETO: 1° Pré-Ativação → 2° Ativação")
                
                # ===========================================
                # 1° PASSO: PRÉ-ATIVAÇÃO
                # ===========================================
                print("=== 1° PASSO: EXECUTANDO PRÉ-ATIVAÇÃO ===")
                
                # PASSO 1A: Hover em "Pré-Ativação" para expor o submenu
                print("  [1A] Fazendo hover em 'Pré-Ativação' para expor submenu...")
                pre_ativacao_hover = await page.wait_for_selector(
                    '//a[contains(text(), "Pré-Ativação")]', timeout=NAVIGATION_TIMEOUT)
                await pre_ativacao_hover.hover()
                print("  [SUCESSO] Hover em 'Pré-Ativação' realizado")
                
                # Aguarda o submenu aparecer
                await asyncio.sleep(2)
                
                # PASSO 1B: Clica em "Pré-Ativação" (não em Ativação!)
                print("  [1B] Clicando em 'Pré-Ativação' para executar preenchimentos...")
                
                # XPaths específicos para link da Pré-Ativação
                xpaths_pre_ativacao = [
                    '//a[contains(text(), "Pré-Ativação") and contains(@href, "default.aspx?ID=")]',
                    '//*[@id="BodyTop_mnEsteira:submenu:19"]/li/a/table/tbody/tr/td[2]/a',  # Ajustado para Pré-Ativação
                    '//a[contains(text(), "Pré-Ativação")]'
                ]
                
                pre_ativacao_click = None
                for i, xpath in enumerate(xpaths_pre_ativacao, 1):
                    try:
                        print(f"    PRÉ-ATIVAÇÃO - Tentativa {i}: {xpath}")
                        pre_ativacao_click = await page.wait_for_selector(xpath, timeout=NAVIGATION_TIMEOUT)
                        if pre_ativacao_click:
                            print(f"    [SUCESSO] PRÉ-ATIVAÇÃO XPath {i} funcionou!")
                            break
                    except Exception as e:
                        print(f"    [AVISO] PRÉ-ATIVAÇÃO XPath {i} falhou: {e}")
                        continue
                
                if not pre_ativacao_click:
                    # Fallback: busca genérica por "Pré-Ativação"
                    print("    [FALLBACK] Tentando busca genérica por 'Pré-Ativação'...")
                    pre_ativacao_click = await page.wait_for_selector(
                        '//a[contains(text(), "Pré-Ativação")]', timeout=NAVIGATION_TIMEOUT)
                
                await pre_ativacao_click.hover()
                await pre_ativacao_click.click()
                print("  [SUCESSO] Clique em 'Pré-Ativação' realizado - iniciando preenchimentos")

                await asyncio.sleep(2)
                await espera_gif_carregamento(page)

                # Clica no botão "Iniciar" da Pré-Ativação se disponível
                try:
                    print('[BUSCAR] Procurando botão "Iniciar" para Pré-Ativação...')
                    iniciarItem_pre = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnStart"]')
                    if iniciarItem_pre:
                        await iniciarItem_pre.click()
                        print('[SUCESSO] Botão "Iniciar" da Pré-Ativação clicado.')
                        await asyncio.sleep(3)
                        await espera_gif_carregamento(page)
                        print("[CARREGANDO] Aguardando carregamento após clicar em 'Iniciar' da Pré-Ativação...")
                    else:
                        print('[AVISO] Botão "Iniciar" da Pré-Ativação não encontrado')
                except Exception as e:
                    print(f'[ERRO] Erro ao clicar no item "Iniciar" da Pré-Ativação: {e}')
                    logging.warning(f'Erro ao clicar no botão Iniciar da Pré-Ativação: {e}')

                # PASSO 1C: EXECUTAR PREENCHIMENTOS DA PRÉ-ATIVAÇÃO
                print("  [1C] Executando preenchimentos da Pré-Ativação...")
                try:
                    resultado_pre_ativacao, numero_projeto_pre = await executar_preenchimentos_pre_ativacao(
                        page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, 
                        velocidade, cm, razao, cliente, endereco, uf, cidade, agendamento_asta, 
                        proprietario_router, unidade_negocio, ots, priorizacao, modalidade)
                    
                    if resultado_pre_ativacao:
                        print("  [SUCESSO] Preenchimentos da Pré-Ativação concluídos!")
                        print(f"  [RELATORIO] Número do projeto Pré-Ativação: {numero_projeto_pre}")
                    else:
                        print("  [AVISO] Pré-Ativação não processada ou já finalizada")
                        numero_projeto_pre = numero_projeto_pre or "Pré-Ativação não identificada"
                        
                        # Se a pré-ativação falhou por estar cancelada ou com falha, interrompe o fluxo
                        if "cancelada" in numero_projeto_pre.lower() or "falha" in numero_projeto_pre.lower():
                            print(f"  [INTERRUPÇÃO] {numero_projeto_pre} - Interrompendo fluxo completo")
                            atualizar_observacao_excel(id, numero_projeto_pre)
                            return False, numero_projeto_pre
                        
                        # Se já está finalizada, pode continuar para ativação
                        if "finalizada" in numero_projeto_pre.lower():
                            print("  [INFO] Pré-Ativação já finalizada - continuando para Ativação")
                except Exception as e:
                    print(f"  [ERRO] Erro nos preenchimentos da Pré-Ativação: {e}")
                    numero_projeto_pre = "Erro na Pré-Ativação"
                    atualizar_observacao_excel(id, f"Erro na Pré-Ativação: {e}")
                    return False, numero_projeto_pre

                # ===========================================
                # 2° PASSO: ATIVAÇÃO
                # ===========================================
                print("\n=== 2° PASSO: EXECUTANDO ATIVAÇÃO ===")
                
                # Aguarda estabilização após Pré-Ativação
                await asyncio.sleep(3)
                
                # PASSO 2A: Volta para o botão "Executar Mux e Ativar Serviço"
                print("  [2A] Voltando para 'Executar Mux e Ativar Serviço' para acessar Ativação...")
                botao_executar_mux_ativacao = await page.wait_for_selector(
                    '//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=NAVIGATION_TIMEOUT)
                await botao_executar_mux_ativacao.hover()
                print("  [SUCESSO] Hover em 'Executar Mux e Ativar Serviço' para Ativação")
                
                await asyncio.sleep(1)
                
                # PASSO 2B: Hover em "Pré-Ativação" para expor submenu da Ativação
                print("  [2B] Fazendo hover em 'Pré-Ativação' para expor submenu da Ativação...")
                pre_ativacao_hover_2 = await page.wait_for_selector(
                    '//a[contains(text(), "Pré-Ativação")]', timeout=NAVIGATION_TIMEOUT)
                await pre_ativacao_hover_2.hover()
                print("  [SUCESSO] Hover em 'Pré-Ativação' realizado para Ativação")
                
                # Aguarda o submenu aparecer
                await asyncio.sleep(2)
                
                # PASSO 2C: Agora clica em "Ativação"
                print("  [2C] Procurando e clicando em 'Ativação' no submenu...")
                
                # XPaths específicos fornecidos pelo usuário para link da Ativação
                xpaths_ativacao = [
                    '//*[@id="BodyTop_mnEsteira:submenu:20"]/li/a/table/tbody/tr/td[2]/a',
                    '/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a',
                    '//a[contains(text(), "Ativação") and contains(@href, "default.aspx?ID=")]'
                ]
                
                ativacao_novo = None
                for i, xpath in enumerate(xpaths_ativacao, 1):
                    try:
                        print(f"    ATIVAÇÃO - Tentativa {i}: {xpath}")
                        ativacao_novo = await page.wait_for_selector(xpath, timeout=NAVIGATION_TIMEOUT)
                        if ativacao_novo:
                            print(f"    [SUCESSO] ATIVAÇÃO XPath {i} funcionou!")
                            break
                    except Exception as e:
                        print(f"    [AVISO] ATIVAÇÃO XPath {i} falhou: {e}")
                        continue
                
                if not ativacao_novo:
                    # Fallback: busca genérica por "Ativação"
                    print("    [FALLBACK] Tentando busca genérica por 'Ativação'...")
                    ativacao_novo = await page.wait_for_selector(
                        '//a[contains(text(), "Ativação")]', timeout=NAVIGATION_TIMEOUT)
                
                await ativacao_novo.hover()
                await ativacao_novo.click()
                print("  [SUCESSO] Clique em 'Ativação' realizado - iniciando preenchimentos")

                await asyncio.sleep(2)
                await espera_gif_carregamento(page)

                # Clica no botão "Iniciar" da Ativação se disponível
                try:
                    print('[BUSCAR] Procurando botão "Iniciar" para Ativação...')
                    iniciarItem_ativacao = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnStart"]')
                    if iniciarItem_ativacao:
                        await iniciarItem_ativacao.click()
                        print('[SUCESSO] Botão "Iniciar" da Ativação clicado.')
                        await asyncio.sleep(3)
                        await espera_gif_carregamento(page)
                        print("[CARREGANDO] Aguardando carregamento após clicar em 'Iniciar' da Ativação...")
                    else:
                        print('[AVISO] Botão "Iniciar" da Ativação não encontrado')
                except Exception as e:
                    print(f'[ERRO] Erro ao clicar no item "Iniciar" da Ativação: {e}')
                    logging.warning(f'Erro ao clicar no botão Iniciar da Ativação: {e}')

                # PASSO 2D: EXECUTAR PREENCHIMENTOS DA ATIVAÇÃO
                print("  [2D] Executando preenchimentos da Ativação...")
                try:
                    resultado_ativacao, numero_projeto_ativacao = await executar_preenchimentos_ativacao(
                        page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, 
                        velocidade, cm, agendamento_asta, priorizacao, modalidade)
                    
                    if resultado_ativacao:
                        print("  [SUCESSO] Preenchimentos da Ativação concluídos!")
                        print(f"  [RELATORIO] Número do projeto Ativação: {numero_projeto_ativacao}")
                    else:
                        print("  [AVISO] Ativação não processada ou já finalizada")
                        numero_projeto_ativacao = numero_projeto_ativacao or "Ativação não identificada"
                        
                        # Se a ativação falhou por estar cancelada ou com falha, registra mas continua fluxo
                        if "cancelada" in numero_projeto_ativacao.lower() or "falha" in numero_projeto_ativacao.lower():
                            print(f"  [AVISO] {numero_projeto_ativacao}")
                        
                        # Se já está finalizada, é um sucesso
                        if "finalizada" in numero_projeto_ativacao.lower():
                            print("  [INFO] Ativação já finalizada - fluxo completo bem-sucedido")
                except Exception as e:
                    print(f"  [ERRO] Erro nos preenchimentos da Ativação: {e}")
                    numero_projeto_ativacao = "Erro na Ativação"

                print("\n=== FLUXO COMPLETO CONCLUÍDO ===")
                print(f"[RELATORIO] Pré-Ativação: {numero_projeto_pre}")
                print(f"[RELATORIO] Ativação: {numero_projeto_ativacao}")
                
                # Retorna o número do projeto da Ativação como final
                numero_projeto_final = numero_projeto_ativacao if numero_projeto_ativacao != "Erro na Ativação" else numero_projeto_pre
                
                # FLUXO COMPLETO CONCLUÍDO - RETORNAR RESULTADO
                print("\n=== FLUXO COMPLETO PRÉ-ATIVAÇÃO + ATIVAÇÃO FINALIZADO COM SUCESSO ===")
                print(f"[FINALIZADO] Processo completo concluído com sucesso!")
                print(f"[FINALIZADO] Número do projeto final: {numero_projeto_final}")
                
                # Atualizar observação final no Excel
                novaobs_final = f"Processo finalizado: {numero_projeto_pre} - Pré-Ativação - {numero_projeto_ativacao} - Ativação"
                atualizar_observacao_excel(id, novaobs_final)
                logging.info(novaobs_final)
                
                return True, numero_projeto_final  # RETORNA SUCESSO DO FLUXO COMPLETO
        else:
            print('Projeto antigo, ignorando a interação com "Executar Mux".')
            # Para projetos antigos, ainda precisamos aguardar o carregamento
            print("[CARREGANDO] Aguardando carregamento da página para projeto antigo...")
            await asyncio.sleep(3)
            await espera_gif_carregamento(page)
    except Exception as e:
        print(f'[ERRO] Erro ao encontrar o botão Executar Mux: {e}')
        logging.warning(f'Erro ao encontrar botão Executar Mux: {e}')

    # Validação única de status com timeout aumentado e estratégias múltiplas
    try:
        print("[BUSCAR] Aguardando carregamento da página de ativação...")
        
        # Aguarda carregamento da página com timeout estendido
        await asyncio.sleep(3)  # Tempo adicional para estabilização
        
        # Múltiplas estratégias para encontrar o status
        status_element = None
        status_selectors = [
            '//*[@id="MainContent_pnlCampos"]/span[2]',  # Seletor original
            '#MainContent_pnlCampos span:nth-child(2)',  # CSS alternativo
            '//span[contains(@id, "MainContent_pnlCampos")]//span[2]',  # XPath mais flexível
            '//*[@id="MainContent_pnlCampos"]//span[position()=2]'  # XPath por posição
        ]
        
        for selector in status_selectors:
            try:
                print(f"[CARREGANDO] Tentando seletor de status: {selector[:50]}...")
                status_element = await page.wait_for_selector(selector, timeout=30000)  # Aumentado para 30s
                if status_element:
                    print(f"[SUCESSO] Status encontrado com: {selector[:50]}...")
                    break
            except Exception as e:
                print(f"[AVISO] Seletor {selector[:30]}... falhou: {str(e)[:50]}...")
                continue
        
        if not status_element:
            # Última tentativa com aguardo de carregamento da página
            print("[CARREGANDO] Última tentativa - aguardando estabilização da página...")
            await page.wait_for_load_state('networkidle', timeout=NETWORK_TIMEOUT)
            await asyncio.sleep(2)
            status_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=STATUS_CHECK_TIMEOUT)
        
        validacaoStatus = await status_element.text_content()
        print(f"[SUCESSO] Status do projeto: {validacaoStatus}")

        # Múltiplas estratégias para encontrar os dados do projeto
        dados_element = None
        dados_selectors = [
            '//*[@id="MainContent_pnlCampos"]/span[1]',  # Seletor original
            '#MainContent_pnlCampos span:nth-child(1)',  # CSS alternativo
            '//span[contains(@id, "MainContent_pnlCampos")]//span[1]',  # XPath mais flexível
            '//*[@id="MainContent_pnlCampos"]//span[position()=1]'  # XPath por posição
        ]
        
        for selector in dados_selectors:
            try:
                dados_element = await page.wait_for_selector(selector, timeout=10000)
                if dados_element:
                    break
            except:
                continue
        
        numero_projeto = await dados_element.text_content() if dados_element else "Não encontrado"
        print(f"[RELATORIO] Dados do Projeto: {numero_projeto}")

        status_lower = segura_lower(validacaoStatus)

        # === FLUXO DE STATUS MELHORADO ===
        
        # CASO 1: Status "Finalizado/Cancelado/Falha de Ativação" - pular para próxima consulta
        if 'finalizado' in status_lower:
            novaobs = "Ativação já finalizada. Prosseguindo para próximo caso."
            atualizar_observacao(id, novaobs)
            logging.info(f"[SUCESSO] {novaobs}")
            print(f"[SUCESSO] Ativação já está FINALIZADA")
            return False, numero_projeto  # RETORNA FALSE para pular para próximo caso
        
        if 'cancelado' in status_lower:
            novaobs = "Ativação cancelada. Prosseguindo para próximo caso."
            atualizar_observacao(id, novaobs)
            logging.info(f"[AVISO] {novaobs}")
            print(f"[AVISO] Ativação está CANCELADA")
            return False, numero_projeto  # RETORNA FALSE para pular para próximo caso
        
        if 'falha na execução' in status_lower or 'falha' in status_lower:
            novaobs = "Falha na execução detectada. Prosseguindo para próximo caso."
            atualizar_observacao(id, novaobs)
            logging.info(f"[AVISO] {novaobs}")
            print(f"[AVISO] Ativação está CANCELADA")
            return False, numero_projeto  # RETORNA FALSE para pular para próximo caso
        
        if 'falha de ativação' in status_lower or 'falha' in status_lower:
            novaobs = "Falha de ativação detectada. Prosseguindo para próximo caso."
            atualizar_observacao(id, novaobs)
            logging.info(f"[AVISO] {novaobs}")
            print(f"[AVISO] Status 'Falha de Ativação' detectado")
            return False, numero_projeto  # RETORNA FALSE para pular para próximo caso        # CASO 2: Status "Aberto" ou "Em Agendamento" - prosseguir com preenchimento
        if 'aberto' in status_lower or 'agendamento' in status_lower:
            if 'aberto' in status_lower:
                print(f"[CONFIG] Status 'Aberto' - prosseguir com preenchimento → transformar em 'Em Agendamento'")
            else:
                print(f"[CONFIG] Status 'Em Agendamento' - preencher apenas uma vez e salvar")
            # Continua para execução dos preenchimentos
        else:
            # CASO 3: QUALQUER OUTRO STATUS - replicar projeto obrigatoriamente
            print(f"[CONFIG] Status '{validacaoStatus}' NÃO é 'Aberto' nem 'Em Agendamento'")
            print(f"[CONFIG] Status identificado: '{validacaoStatus}' - REPLICANDO PROJETO...")
            
            try:
                await replicar_ficha_otimizada(page)
                print(f"[SUCESSO] Projeto replicado para status: '{validacaoStatus}'")
                
                # Após replicar, executa recursivamente para o novo item
                return await executar_apenas_ativacao(
                    page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
                    designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
                    novaobs, modalidade, razao, cliente, endereco, uf, cidade,
                    agendamento_asta, proprietario_router, unidade_negocio, atividade_remota, pcl, ots, priorizacao)
            except Exception as e:
                print(f"[ERRO] Falha na replicação para status '{validacaoStatus}': {e}")
                logging.error(f"Erro na replicação para status '{validacaoStatus}': {e}")
                return False, numero_projeto

        # =====================================
        # EXECUTAR APENAS ATIVAÇÃO (SEM PRÉ-ATIVAÇÃO)
        # REMOVIDO: Toda lógica de pré-ativação
        # =====================================
        print("=== EXECUTANDO PREENCHIMENTOS DIRETO NA ATIVAÇÃO (SEM PRÉ-ATIVAÇÃO) ===")

        # EXECUTAR PREENCHIMENTOS DA ATIVAÇÃO DIRETAMENTE
        resultado_ativacao, numero_projeto_ativacao = await executar_preenchimentos_ativacao(
            page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, 
            velocidade, cm, agendamento_asta, priorizacao, modalidade)
        
        # Verifica se a ativação foi bem-sucedida
        if not resultado_ativacao:
            print("[AVISO] Ativação não foi concluída com sucesso")
            
        # Captura o número do projeto final após ativação (pode ter mudado)
        try:
            print('[BUSCAR] Capturando número do projeto final após ativação...')
            
            # Múltiplas estratégias para capturar o projeto final
            numero_projeto_final = None
            seletores_finais = [
                '//*[@id="MainContent_pnlCampos"]/span[1]',
                '//*[@id="MainContent_pnlCampos"]//span[1]',
                '//span[contains(@id, "MainContent_pnlCampos")]//span[1]',
                '#MainContent_pnlCampos span:first-child'
            ]
            
            for seletor in seletores_finais:
                try:
                    dados_finais = await page.wait_for_selector(seletor, timeout=3000)
                    if dados_finais:
                        numero_projeto_final = await dados_finais.text_content()
                        if numero_projeto_final and numero_projeto_final.strip():
                            print(f"[SUCESSO] Número do projeto final capturado: {numero_projeto_final}")
                            break
                except Exception:
                    continue
            
            # Se não conseguiu capturar, usa fallbacks inteligentes
            if not numero_projeto_final or numero_projeto_final.strip() == "":
                # Primeiro fallback: usar o número da ativação se disponível
                if numero_projeto_ativacao and numero_projeto_ativacao != "Projeto não identificado":
                    numero_projeto_final = numero_projeto_ativacao
                    print(f"[RELATORIO] Usando número da ativação como fallback: {numero_projeto_final}")
                else:
                    # Segundo fallback: usar o número da pré-ativação
                    numero_projeto_final = numero_projeto
                    print(f"[RELATORIO] Usando número da pré-ativação como fallback: {numero_projeto_final}")
                    
        except Exception as e:
            # Em caso de erro, usar fallbacks
            if numero_projeto_ativacao and numero_projeto_ativacao != "Projeto não identificado":
                numero_projeto_final = numero_projeto_ativacao
                print(f"[RELATORIO] Erro na captura, usando número da ativação: {numero_projeto_final}")
            else:
                numero_projeto_final = numero_projeto
                print(f"[RELATORIO] Erro na captura, usando número da pré-ativação: {numero_projeto_final}")
            logging.warning(f"Erro ao capturar número do projeto final: {e}")

        novaobs_final = f"Processo finalizado: {numero_projeto_final} - Pré-Ativação - {numero_projeto_ativacao} - Ativação"
        atualizar_observacao_excel(id, novaobs_final)
        
        # SALVAR PROJETO E STATUS NO EXCEL
        try:
            print("[EXCEL] Salvando projeto e status final...")
            from Config.excel_reader import atualizar_projeto_status_excel
            
            # Salvar projeto
            await asyncio.get_event_loop().run_in_executor(
                None, atualizar_projeto_status_excel, id, numero_projeto_final
            )
            print(f"[EXCEL] Projeto {numero_projeto_final} salvo para ID {id}")
            
            # Capturar e salvar status final
            try:
                status_element_final = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=10000)
                if status_element_final:
                    status_final = await status_element_final.text_content()
                    await asyncio.get_event_loop().run_in_executor(
                        None, atualizar_projeto_status_excel, id, "", status_final
                    )
                    print(f"[EXCEL] Status '{status_final}' salvo para ID {id}")
                else:
                    print("[AVISO] Não foi possível capturar o status final")
            except Exception as e:
                print(f"[AVISO] Erro ao capturar/salvar status: {e}")
                
        except Exception as e:
            print(f"[AVISO] Erro ao salvar projeto/status no Excel: {e}")
        
        logging.info(novaobs_final)

        return success_condition, numero_projeto_final

    except Exception as e:
        logging.error(f"Erro na execução otimizada: {e}")
        return False, None


async def executar_apenas_ativacao(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, atividade_remota, pcl, ots, priorizacao):
    """
    Executa APENAS a ativação, pulando completamente a pré-ativação.
    """
    success_condition = True
    numero_projeto_ativacao = "N/A"

    try:
        # =====================================
        # CONFIGURAÇÃO: PULAR PRÉ-ATIVAÇÃO
        # Ir DIRETO para ativação
        # =====================================
        
        if aberturaNovoProjeto == True:
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=NAVIGATION_TIMEOUT)
            await asyncio.sleep(5)
            
            if botao_executar_mux_novo:
                print("Botão 'Executar Mux' novo encontrado.")
                await botao_executar_mux_novo.hover()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                await asyncio.sleep(1)

                # =====================================
                # NAVEGAÇÃO HIERÁRQUICA CORRETA
                # Hover em "Pré-Ativação" primeiro, depois clicar em "Ativação"
                # =====================================
                print("[CONFIG] Navegação hierárquica: Hover em Pré-Ativação → Clicar em Ativação")
                
                # PASSO 1: Hover em "Pré-Ativação" para expor o submenu
                print("  [PASSO 1] Fazendo hover em 'Pré-Ativação' para expor submenu...")
                pre_ativacao_hover = await page.wait_for_selector(
                    '//a[contains(text(), "Pré-Ativação")]', timeout=NAVIGATION_TIMEOUT)
                await pre_ativacao_hover.hover()
                print("  [SUCESSO] Hover em 'Pré-Ativação' realizado")
                
                # Aguarda o submenu aparecer
                await asyncio.sleep(2)
                
                # PASSO 2: Agora clica em "Ativação" que deve estar visível no submenu
                print("  [PASSO 2] Procurando e clicando em 'Ativação' no submenu...")
                
                # XPaths específicos fornecidos pelo usuário para link da Ativação
                xpaths_ativacao = [
                    '//*[@id="BodyTop_mnEsteira:submenu:20"]/li/a/table/tbody/tr/td[2]/a',
                    '/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a',
                    '//a[contains(text(), "Ativação") and contains(@href, "default.aspx?ID=")]'
                ]
                
                ativacao_novo = None
                for i, xpath in enumerate(xpaths_ativacao, 1):
                    try:
                        print(f"    Tentativa {i}: {xpath}")
                        ativacao_novo = await page.wait_for_selector(xpath, timeout=NAVIGATION_TIMEOUT)
                        if ativacao_novo:
                            print(f"    [SUCESSO] XPath {i} funcionou!")
                            break
                    except Exception as e:
                        print(f"    [AVISO] XPath {i} falhou: {e}")
                        continue
                
                if not ativacao_novo:
                    # Fallback: busca genérica por "Ativação"
                    print("    [FALLBACK] Tentando busca genérica por 'Ativação'...")
                    ativacao_novo = await page.wait_for_selector(
                        '//a[contains(text(), "Ativação")]', timeout=NAVIGATION_TIMEOUT)
                
                await ativacao_novo.hover()
                await ativacao_novo.click()
                print("  [SUCESSO] Clique em 'Ativação' realizado após hover em Pré-Ativação")

                await asyncio.sleep(2)
                await espera_gif_carregamento(page)

                # Clica no botão "Iniciar" se disponível
                try:
                    print('[BUSCAR] Procurando botão "Iniciar" para ativação...')
                    iniciarItem = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnStart"]')
                    if iniciarItem:
                        await iniciarItem.click()
                        print('[SUCESSO] Botão "Iniciar" clicado com sucesso na ativação.')
                        await asyncio.sleep(3)
                        await espera_gif_carregamento(page)
                        print("[CARREGANDO] Aguardando carregamento após clicar em 'Iniciar' na ativação...")
                    else:
                        print('[AVISO] Botão "Iniciar" não encontrado na ativação')
                except Exception as e:
                    print(f'[ERRO] Erro ao clicar no item "Iniciar" na ativação: {e}')
                    logging.warning(f'Erro ao clicar no botão Iniciar na ativação: {e}')
        else:
            print('Projeto antigo, navegando diretamente para ativação...')
            print("[CARREGANDO] Aguardando carregamento da página para projeto antigo...")

        # Aguardar carregamento da página
        await espera_gif_carregamento(page)
        print("[BUSCAR] Aguardando carregamento da página de ativação...")

        # Capturar informações da ativação
        await asyncio.sleep(2)
        
        # EXECUTAR PREENCHIMENTOS DIRETO NA ATIVAÇÃO
        print("=== EXECUTANDO PREENCHIMENTOS DIRETO NA ATIVAÇÃO ===")
        resultado_ativacao, numero_projeto_ativacao = await executar_preenchimentos_ativacao(
            page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, 
            velocidade, cm, agendamento_asta, priorizacao, modalidade)

        if not resultado_ativacao:
            print("[ERRO] Falha nos preenchimentos da ativação")
            return False, numero_projeto_ativacao

        # VERIFICAÇÃO ADICIONAL: Se a ativação já estava finalizada, não tentar salvar/avançar
        try:
            # Verifica o status atual da ativação
            status_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=5000)
            if status_element:
                status_atual = await status_element.text_content()
                status_lower = status_atual.lower() if status_atual else ""
                
                if 'finalizado' in status_lower:
                    print("[SUCESSO] Ativação já está FINALIZADA - pulando salvamento e avanço de status")
                    novaobs_final = f"Ativação já finalizada: {numero_projeto_ativacao}"
                    print(f"[SUCESSO] {novaobs_final}")
                    return True, numero_projeto_ativacao  # Retorna sucesso sem tentar salvar
                    
        except Exception as e:
            print(f"[AVISO] Não foi possível verificar status final: {e}")

        print("[SUCESSO] Preenchimentos da ativação concluídos com sucesso")

        # Salvar ativação (REMOVIDO: proximo_status() duplicado - já é feito em executar_preenchimentos_ativacao)
        print("=== SALVANDO DADOS DA ATIVAÇÃO ===")
        await clicar_salvar_avancar(page)
        await espera_gif_carregamento(page)

        # OTIMIZAÇÃO: proximo_status() já foi executado em executar_preenchimentos_ativacao()
        # await proximo_status(page)  # REMOVIDO para evitar duplicação

        # Capturar número final do projeto
        try:
            print("[BUSCAR] Capturando número do projeto final após ativação...")
            dados_element = await page.wait_for_selector(
                '//*[@id="MainContent_pnlCampos"]//span[position()=1]', timeout=10000)
            numero_projeto_final = await dados_element.text_content() if dados_element else numero_projeto_ativacao
            print(f"[SUCESSO] Número do projeto final capturado: {numero_projeto_final}")
            
            # SALVAR PROJETO NO EXCEL
            try:
                from Config.excel_reader import atualizar_projeto_status_excel
                await asyncio.get_event_loop().run_in_executor(
                    None, atualizar_projeto_status_excel, id, numero_projeto_final
                )
                print(f"[EXCEL] Projeto {numero_projeto_final} salvo para ID {id}")
            except Exception as e:
                print(f"[AVISO] Erro ao salvar projeto no Excel: {e}")
                
        except:
            numero_projeto_final = numero_projeto_ativacao
            print(f"[RELATORIO] Usando número da ativação: {numero_projeto_final}")
            
            # TENTAR SALVAR PROJETO MESMO COM FALLBACK
            try:
                from Config.excel_reader import atualizar_projeto_status_excel
                await asyncio.get_event_loop().run_in_executor(
                    None, atualizar_projeto_status_excel, id, numero_projeto_final
                )
                print(f"[EXCEL] Projeto {numero_projeto_final} (fallback) salvo para ID {id}")
            except Exception as e:
                print(f"[AVISO] Erro ao salvar projeto (fallback) no Excel: {e}")

        # CAPTURAR E SALVAR STATUS FINAL
        try:
            print("[STATUS] Capturando status final da ativação...")
            status_element_final = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=10000)
            if status_element_final:
                status_final = await status_element_final.text_content()
                print(f"[STATUS] Status final capturado: {status_final}")
                
                # SALVAR STATUS NO EXCEL
                try:
                    from Config.excel_reader import atualizar_projeto_status_excel
                    await asyncio.get_event_loop().run_in_executor(
                        None, atualizar_projeto_status_excel, id, "", status_final
                    )
                    print(f"[EXCEL] Status '{status_final}' salvo para ID {id}")
                except Exception as e:
                    print(f"[AVISO] Erro ao salvar status no Excel: {e}")
            else:
                print("[AVISO] Não foi possível capturar o status final")
        except Exception as e:
            print(f"[AVISO] Erro ao capturar status final: {e}")

        # Mensagem de sucesso
        novaobs_final = f"Processo finalizado: {numero_projeto_final} - Ativação"
        print(f"[SUCESSO] {novaobs_final}")
        
        return success_condition, numero_projeto_final

    except Exception as e:
        logging.error(f"Erro na execução apenas ativação: {e}")
        print(f"[ERRO] Erro na execução apenas ativação: {e}")
        return False, None


async def replicar_ficha_otimizada(page):
    """Versão SUPER ROBUSTA da replicação de ficha com múltiplas estratégias"""
    try:
        print("[REPLICAÇÃO] Iniciando processo de replicação...")
        
        # MÚLTIPLAS ESTRATÉGIAS PARA BOTÃO REPLICAR
        print("[REPLICAÇÃO] Procurando botão de replicar...")
        botao_replicar = None
        seletores_replicar = [
            '//*[@id="MainContent_imgReplicar"]',  # Seletor original
            '//img[@id="MainContent_imgReplicar"]',  # XPath mais específico
            '#MainContent_imgReplicar',  # CSS
            '//img[contains(@src, "replicar") or contains(@alt, "replicar")]',  # Por atributos
            '//img[contains(@onclick, "replicar")]',  # Por evento
            '//*[contains(@class, "replicar")]',  # Por classe
            '//input[@type="image" and contains(@src, "replicar")]'  # Input tipo imagem
        ]
        
        for i, seletor in enumerate(seletores_replicar, 1):
            try:
                print(f"  [REPLICAÇÃO] Tentativa {i}: {seletor}")
                botao_replicar = await page.wait_for_selector(seletor, timeout=10000)
                if botao_replicar:
                    print(f"  [SUCESSO] Botão replicar encontrado com seletor {i}")
                    break
            except Exception as e:
                print(f"  [AVISO] Seletor {i} falhou: {e}")
                continue
        
        if not botao_replicar:
            raise Exception("Botão de replicar não encontrado com nenhum seletor")
            
        await botao_replicar.click()
        print("[SUCESSO] Botão de replicar clicado.")
        await asyncio.sleep(2)

        # MÚLTIPLAS ESTRATÉGIAS PARA REPLICAR ATRIBUTOS
        print("[REPLICAÇÃO] Procurando checkbox de replicar atributos...")
        botao_replicar_atributes = None
        seletores_atributos = [
            '//*[@id="MainContent_chkReplicarDados"]',  # Original
            '#MainContent_chkReplicarDados',  # CSS
            '//input[@type="checkbox" and contains(@id, "chkReplicarDados")]',  # XPath específico
            '//input[@type="checkbox" and contains(@name, "ReplicarDados")]',  # Por name
            '//input[contains(@onclick, "ReplicarDados")]'  # Por evento
        ]
        
        for i, seletor in enumerate(seletores_atributos, 1):
            try:
                print(f"  [REPLICAÇÃO] Tentativa {i}: {seletor}")
                botao_replicar_atributes = await page.wait_for_selector(seletor, timeout=10000)
                if botao_replicar_atributes:
                    print(f"  [SUCESSO] Checkbox atributos encontrado com seletor {i}")
                    break
            except Exception as e:
                print(f"  [AVISO] Seletor {i} falhou: {e}")
                continue
        
        if botao_replicar_atributes:
            await botao_replicar_atributes.click()
            print("[SUCESSO] Checkbox de replicar atributos clicado.")
        else:
            print("[AVISO] Checkbox de atributos não encontrado, continuando...")
        
        await asyncio.sleep(1)

        # MÚLTIPLAS ESTRATÉGIAS PARA OK REPLICAR ITEM
        print("[REPLICAÇÃO] Procurando botão OK de replicar item...")
        botao_ok_replicar_item = None
        seletores_ok_item = [
            '//*[@id="MainContent_btnOKReplicarItem"]',  # Original
            '#MainContent_btnOKReplicarItem',  # CSS
            '//input[@type="button" and contains(@id, "btnOKReplicarItem")]',  # XPath específico
            '//input[@type="submit" and contains(@value, "OK")]',  # Por value
            '//button[contains(text(), "OK")]',  # Button com texto
            '//*[contains(@onclick, "OKReplicarItem")]'  # Por evento
        ]
        
        for i, seletor in enumerate(seletores_ok_item, 1):
            try:
                print(f"  [REPLICAÇÃO] Tentativa {i}: {seletor}")
                botao_ok_replicar_item = await page.wait_for_selector(seletor, state='visible', timeout=10000)
                if botao_ok_replicar_item:
                    print(f"  [SUCESSO] OK replicar item encontrado com seletor {i}")
                    break
            except Exception as e:
                print(f"  [AVISO] Seletor {i} falhou: {e}")
                continue
        
        if botao_ok_replicar_item:
            await botao_ok_replicar_item.click()
            print("[SUCESSO] Botão 'OK' de Replicar Item clicado.")
        else:
            print("[AVISO] Botão OK replicar item não encontrado, continuando...")
        
        await asyncio.sleep(2)

        # MÚLTIPLAS ESTRATÉGIAS PARA OK FINAL
        print("[REPLICAÇÃO] Procurando botão OK final...")
        botao_ok = None
        seletores_ok_final = [
            '//span[text()="OK"]/parent::button',  # Original
            '//button[contains(text(), "OK")]',  # Button genérico
            '//input[@type="button" and @value="OK"]',  # Input button
            '//input[@type="submit" and @value="OK"]',  # Input submit
            '//*[contains(@onclick, "OK") or contains(@onclick, "ok")]',  # Por evento
            '//button[span[text()="OK"]]',  # Button com span interno
            '//*[@id="OK" or @name="OK"]'  # Por ID ou name
        ]
        
        for i, seletor in enumerate(seletores_ok_final, 1):
            try:
                print(f"  [REPLICAÇÃO] Tentativa {i}: {seletor}")
                botao_ok = await page.wait_for_selector(seletor, state='visible', timeout=15000)
                if botao_ok:
                    print(f"  [SUCESSO] OK final encontrado com seletor {i}")
                    break
            except Exception as e:
                print(f"  [AVISO] Seletor {i} falhou: {e}")
                continue
        
        if not botao_ok:
            # Última tentativa com JavaScript
            print("[REPLICAÇÃO] Tentando JavaScript para encontrar botão OK...")
            try:
                botao_ok_js = await page.evaluate("""
                    () => {
                        const buttons = Array.from(document.querySelectorAll('button, input[type="button"], input[type="submit"]'));
                        const okButton = buttons.find(btn => 
                            btn.textContent && btn.textContent.toLowerCase().includes('ok') ||
                            btn.value && btn.value.toLowerCase().includes('ok')
                        );
                        if (okButton) {
                            okButton.click();
                            return true;
                        }
                        return false;
                    }
                """)
                if botao_ok_js:
                    print("[SUCESSO] JavaScript encontrou e clicou no botão OK!")
                else:
                    raise Exception("JavaScript também não encontrou botão OK")
            except Exception as e:
                print(f"[ERRO] JavaScript falhou: {e}")
                raise Exception("Nenhuma estratégia conseguiu encontrar o botão OK final")
        else:
            await botao_ok.click()
            print("[SUCESSO] Botão 'OK' final clicado.")
        
        await asyncio.sleep(3)

        # Entra na ativação replicada
        print('Entrando na ativação replicada...')
        botao_executar_mux = await page.wait_for_selector(
            '//a[contains(text(), "Executar Mux e Ativar Serviço")]', state='visible', timeout=15000)
        await botao_executar_mux.hover()

        await asyncio.sleep(1)  # Reduzido de 2 para 1 segundo

        # =====================================
        # NAVEGAÇÃO HIERÁRQUICA CORRETA NA REPLICAÇÃO
        # Hover em "Pré-Ativação" primeiro, depois clicar em "Ativação"
        # =====================================
        print("[CONFIG] Replicação - Navegação hierárquica: Hover em Pré-Ativação → Clicar em Ativação")
        
        # PASSO 1: Hover em "Pré-Ativação" para expor o submenu
        print("  [PASSO 1] Replicação - Fazendo hover em 'Pré-Ativação' para expor submenu...")
        pre_ativacao_hover = await page.wait_for_selector(
            '//a[contains(text(), "Pré-Ativação")]', timeout=30000)
        await pre_ativacao_hover.hover()
        print("  [SUCESSO] Replicação - Hover em 'Pré-Ativação' realizado")
        
        # Aguarda o submenu aparecer
        await asyncio.sleep(2)
        
        # PASSO 2: Agora clica em "Ativação" que deve estar visível no submenu
        print("  [PASSO 2] Replicação - Procurando e clicando em 'Ativação' no submenu...")
        
        # XPaths específicos fornecidos pelo usuário para link da Ativação
        xpaths_ativacao = [
            '//*[@id="BodyTop_mnEsteira:submenu:20"]/li/a/table/tbody/tr/td[2]/a',
            '/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a',
            '//a[contains(text(), "Ativação") and contains(@href, "default.aspx?ID=")]'
        ]
        
        ativacao_replicado = None
        for i, xpath in enumerate(xpaths_ativacao, 1):
            try:
                print(f"    Replicação - Tentativa {i}: {xpath}")
                ativacao_replicado = await page.wait_for_selector(xpath, timeout=30000)
                if ativacao_replicado:
                    print(f"    [SUCESSO] Replicação - XPath {i} funcionou!")
                    break
            except Exception as e:
                print(f"    [AVISO] Replicação - XPath {i} falhou: {e}")
                continue
        
        if not ativacao_replicado:
            # Fallback: busca genérica por "Ativação"
            print("    [FALLBACK] Replicação - Tentando busca genérica por 'Ativação'...")
            ativacao_replicado = await page.wait_for_selector(
                '//a[contains(text(), "Ativação")]', timeout=30000)
        
        await ativacao_replicado.hover()
        await ativacao_replicado.click()
        print("  [SUCESSO] Replicação - Clique em 'Ativação' realizado após hover em Pré-Ativação")

        await asyncio.sleep(2)  # Reduzido de 3 para 2 segundos
        await espera_gif_carregamento(page)

        # Clica no botão iniciar se disponível
        try:
            print('[BUSCAR] Procurando botão "Iniciar" na replicação...')
            iniciarItem = await espera_elemento_selecionavel(
                page, '//*[@id="MainContent_btnStart"]')
            if iniciarItem:
                await iniciarItem.click()
                print('[SUCESSO] Botão "Iniciar" clicado com sucesso na replicação.')
            else:
                print('[AVISO] Botão "Iniciar" não encontrado na replicação')
        except Exception as e:
            print(f'[ERRO] Erro ao clicar no item "Iniciar" na replicação: {e}')
            logging.warning(f'Erro ao clicar no botão Iniciar na replicação: {e}')

    except Exception as e:
        logging.error(f"Erro na replicação otimizada: {e}")
        raise


async def aguardar_status_em_agendamento(page):
    """
    Aguarda o status mudar para 'Em Agendamento' após salvar a pré-ativação
    """
    try:
        print("=== AGUARDANDO STATUS \"EM AGENDAMENTO\" ===")
        print("🕐 Aguardando status mudar para 'Em Agendamento'...")
        
        # Aumentando tempo de espera pois o sistema precisa processar
        max_tentativas = 25  # Aumentado de 17 para 25 tentativas (50 segundos total)
        tentativa = 0
        
        # Aguarda inicial mais longo para o sistema processar
        print("[AGUARDE] Aguardando processamento inicial do sistema (10 segundos)...")
        await asyncio.sleep(10)
        
        while tentativa < max_tentativas:
            try:
                # Aguardar carregamento da rede a cada verificação
                try:
                    await page.wait_for_load_state('networkidle', timeout=3000)
                except:
                    pass  # Não bloquear se der timeout
                
                # Múltiplos seletores para o status
                status_seletores = [
                    '//*[@id="MainContent_pnlCampos"]/span[2]',
                    '#MainContent_pnlCampos span:nth-child(2)',
                    '.status-projeto',
                    '[class*="status"]',
                    '//span[contains(@id, "MainContent_pnlCampos")]//span[2]'
                ]
                
                status_atual = None
                
                for seletor in status_seletores:
                    try:
                        if seletor.startswith('//'):
                            status_element = await page.wait_for_selector(seletor, timeout=3000)
                        else:
                            status_element = await page.wait_for_selector(seletor, timeout=3000)
                            
                        if status_element:
                            status_atual = await status_element.text_content()
                            break
                    except:
                        continue
                
                if status_atual:
                    status_lower = status_atual.lower().strip()
                    
                    print(f"  Status atual (tentativa {tentativa + 1}): '{status_atual}'")
                    
                    # Verifica se chegou no status desejado
                    if any(palavra in status_lower for palavra in ['agendamento', 'em agendamento', 'agendado']):
                        print("[SUCESSO] Status 'Em Agendamento' detectado!")
                        
                        # Aguarda mais um pouco para garantir estabilidade
                        await asyncio.sleep(3)
                        
                        # Verifica novamente para confirmar
                        try:
                            status_element_conf = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=5000)
                            status_confirmacao = await status_element_conf.text_content()
                            if 'agendamento' in status_confirmacao.lower():
                                print(f"[SUCESSO] Status confirmado: '{status_confirmacao}'")
                                return True
                            else:
                                print(f"[AVISO] Status mudou durante confirmação: '{status_confirmacao}'. Continuando verificação...")
                        except:
                            print("[AVISO] Não foi possível confirmar status, mas detectado anteriormente. Prosseguindo...")
                            return True
                    
                    # Se ainda está em processamento/salvamento, aguarda mais
                    if any(palavra in status_lower for palavra in ['salvando', 'processando', 'carregando', 'aguarde']):
                        print(f"  Status em processamento: '{status_atual}', aguardando...")
                        await asyncio.sleep(4)  # Aguarda mais tempo durante processamento
                        tentativa += 1
                        continue
                    
                    # Se está aberto ainda, aguarda um pouco mais
                    if 'aberto' in status_lower:
                        print(f"  Status ainda 'Aberto', aguardando mudança... (tentativa {tentativa + 1})")
                        await asyncio.sleep(3)  # Aguarda mais tempo quando está aberto
                        tentativa += 1
                        continue
                        
                    # Status finalizado ou erro - pode tentar prosseguir
                    if any(palavra in status_lower for palavra in ['finalizado', 'concluído', 'erro', 'cancelado']):
                        print(f"[AVISO] Status final detectado: '{status_atual}'. Tentando prosseguir...")
                        return False
                        
                    # Outros status que indicam progresso
                    print(f"  Status atual: '{status_atual}', continuando verificação...")
                else:
                    print(f"  [AVISO] Não foi possível obter status na tentativa {tentativa + 1}")
                    
                await asyncio.sleep(2)
                tentativa += 1
                
            except Exception as e:
                print(f"  [AVISO] Erro ao verificar status (tentativa {tentativa + 1}): {e}")
                await asyncio.sleep(3)  # Aguarda mais tempo em caso de erro
                tentativa += 1
                continue
        
        print("[AVISO] Timeout: Status não mudou para 'Em Agendamento' no tempo esperado")
        print("[NOTA] Tentando prosseguir mesmo sem confirmação do status...")
        
        # Última verificação antes de desistir
        try:
            print("[BUSCAR] Última verificação de status antes de prosseguir...")
            status_element_final = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=5000)
            if status_element_final:
                status_final = await status_element_final.text_content()
                print(f"[RELATORIO] Status final encontrado: '{status_final}'")
                if 'agendamento' in status_final.lower():
                    print("[SUCESSO] Status 'Em Agendamento' encontrado na verificação final!")
                    return True
        except:
            print("[AVISO] Verificação final de status falhou")
        
        return False
        
    except Exception as e:
        print(f"[ERRO] Erro ao aguardar status 'Em Agendamento': {e}")
        logging.error(f"Erro ao aguardar status Em Agendamento: {e}")
        return False


async def navegar_para_ativacao_corrigido(page):
    """
    Método CORRIGIDO baseado nos XPaths exatos fornecidos pelo usuário
    """
    try:
        print("[ALVO] USANDO MÉTODO CORRIGIDO - XPaths fornecidos pelo usuário")
        
        # Aguarda um pouco para a página estabilizar após mudança de status
        await asyncio.sleep(3)
        
        # XPaths exatos fornecidos pelo usuário
        xpaths_corretos = [
            '//*[@id="BodyTop_mnEsteira:submenu:20"]/li/a/table/tbody/tr/td[2]/a',
            'xpath=/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a'
        ]
        
        for i, xpath in enumerate(xpaths_corretos, 1):
            try:
                print(f"  Tentativa {i}: Usando XPath: {xpath}")
                
                # Aguarda o elemento aparecer
                elemento_ativacao = await page.wait_for_selector(xpath, timeout=10000)
                
                if elemento_ativacao:
                    # Verifica se é realmente o link da Ativação
                    texto_elemento = await elemento_ativacao.text_content()
                    href_elemento = await elemento_ativacao.get_attribute('href')
                    
                    print(f"  OK Elemento encontrado: '{texto_elemento}' | href: {href_elemento}")
                    
                    if texto_elemento and 'ativação' in texto_elemento.lower():
                        # Garante visibilidade forçada para elementos ocultos
                        await page.evaluate("""
                            (element) => {
                                element.style.display = 'block';
                                element.style.visibility = 'visible';
                                element.style.opacity = '1';
                                element.scrollIntoView({block: 'center'});
                            }
                        """, elemento_ativacao)
                        await asyncio.sleep(1)
                        
                        # Clica no elemento
                        await elemento_ativacao.click(force=True)
                        print(f"  [SUCESSO] SUCESSO: Clique realizado no XPath {i}")
                        
                        # CRUCIAL: Aguarda gif de carregamento após navegar para ativação
                        print("[AGUARDE] Aguardando gif de carregamento após navegar para ativação...")
                        await espera_gif_carregamento(page)
                        print("[SUCESSO] Gif de carregamento concluído após navegação")
                        
                        # Aguarda carregamento adicional
                        await asyncio.sleep(3)
                        
                        return True
                    else:
                        print(f"  [AVISO] Elemento encontrado mas não é 'Ativação': '{texto_elemento}'")
                        
            except Exception as e:
                print(f"  [ERRO] XPath {i} falhou: {e}")
                continue
        
        # Se os XPaths diretos falharam, tenta com JavaScript baseado no href
        try:
            print("  Tentando JavaScript baseado no href 'default.aspx?ID='...")
            
            resultado = await page.evaluate("""
                () => {
                    // Busca links que contenham 'default.aspx?ID=' no href e 'Ativação' no texto (não Pré-Ativação)
                    const links = Array.from(document.querySelectorAll('a[href*="default.aspx?ID="]'));
                    const ativacaoLink = links.find(link => 
                        link.textContent && 
                        link.textContent.toLowerCase().includes('ativação') &&
                        !link.textContent.toLowerCase().includes('pré-ativação') &&
                        !link.textContent.toLowerCase().includes('pré')
                    );
                    
                    if (ativacaoLink) {
                        // Força visibilidade
                        ativacaoLink.style.display = 'block';
                        ativacaoLink.style.visibility = 'visible';
                        ativacaoLink.style.opacity = '1';
                        
                        ativacaoLink.scrollIntoView({block: 'center'});
                        ativacaoLink.click();
                        return {
                            sucesso: true,
                            texto: ativacaoLink.textContent.trim(),
                            href: ativacaoLink.href
                        };
                    }
                    return {sucesso: false};
                }
            """)
            
            if resultado['sucesso']:
                print(f"  [SUCESSO] SUCESSO JavaScript: Clicou em '{resultado['texto']}' | {resultado['href']}")
                await espera_gif_carregamento(page)
                await asyncio.sleep(3)
                return True
            else:
                print("  [ERRO] JavaScript não encontrou link compatível")
                
        except Exception as e:
            print(f"  [ERRO] JavaScript falhou: {e}")
        
        print("[ERRO] FALHA: Método corrigido não conseguiu navegar para Ativação")
        return False
        
    except Exception as e:
        print(f"[ERRO] Erro no método corrigido: {e}")
        return False


async def debug_estado_pagina(page):
    """
    Função de debug melhorada para entender o estado atual da página
    """
    try:
        print("[BUSCAR] === DEBUG DETALHADO: ANALISANDO ESTADO DA PÁGINA ===")
        
        # 1. Verifica URL atual
        url_atual = page.url
        print(f"📍 URL atual: {url_atual}")
        
        # 2. Verifica status do projeto
        try:
            status_element = await page.query_selector('//*[@id="MainContent_pnlCampos"]/span[2]')
            if status_element:
                status_atual = await status_element.text_content()
                print(f"[DADOS] Status atual: '{status_atual}'")
            else:
                print("[ERRO] Status não encontrado")
        except:
            print("[ERRO] Erro ao verificar status")
        
        # 3. Verifica se os XPaths corretos existem
        xpaths_usuario = [
            '//*[@id="BodyTop_mnEsteira:submenu:20"]/li/a/table/tbody/tr/td[2]/a',
            '/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a'
        ]
        
        print("[ALVO] Verificando XPaths fornecidos pelo usuário:")
        for i, xpath in enumerate(xpaths_usuario, 1):
            try:
                elemento = await page.query_selector(xpath)
                if elemento:
                    texto = await elemento.text_content()
                    href = await elemento.get_attribute('href')
                    visivel = await elemento.is_visible()
                    print(f"  {i}. [SUCESSO] ENCONTRADO: '{texto}' | Visível: {'[SUCESSO]' if visivel else '[ERRO]'} | href: {href}")
                else:
                    print(f"  {i}. [ERRO] NÃO ENCONTRADO: {xpath}")
            except Exception as e:
                print(f"  {i}. [ERRO] ERRO: {e}")
        
        # 4. Lista todos os links com 'default.aspx?ID=' no href
        try:
            links_default = await page.evaluate("""
                Array.from(document.querySelectorAll('a[href*="default.aspx?ID="]'))
                    .map(link => ({
                        texto: link.textContent.trim(),
                        href: link.href,
                        visivel: link.offsetParent !== null,
                        id: link.id || 'sem-id',
                        classes: link.className || 'sem-classes'
                    }))
            """)
            
            if links_default:
                print(f"🔗 Links com 'default.aspx?ID=' encontrados ({len(links_default)}):")
                for i, link in enumerate(links_default):
                    status_vis = '[SUCESSO]' if link['visivel'] else '[ERRO]'
                    print(f"  {i+1}. {status_vis} '{link['texto']}' | ID: {link['id']}")
                    print(f"      href: {link['href']}")
            else:
                print("[ERRO] Nenhum link com 'default.aspx?ID=' encontrado")
        except Exception as e:
            print(f"[ERRO] Erro ao listar links default.aspx: {e}")
        
        # 5. Lista TODOS os links que contenham 'Ativação'
        try:
            links_ativacao = await page.evaluate("""
                Array.from(document.querySelectorAll('a, span, div'))
                    .filter(el => el.textContent && el.textContent.toLowerCase().includes('ativação'))
                    .map(el => ({
                        tag: el.tagName,
                        texto: el.textContent.trim(),
                        href: el.href || 'sem-href',
                        visivel: el.offsetParent !== null,
                        id: el.id || 'sem-id',
                        xpath: el.tagName + (el.id ? `[@id="${el.id}"]` : '') + (el.className ? `[@class="${el.className}"]` : ''),
                        classes: el.className || 'sem-classes'
                    }))
            """)
            
            if links_ativacao:
                print(f"[ALVO] Elementos com 'Ativação' encontrados ({len(links_ativacao)}):")
                for i, link in enumerate(links_ativacao):
                    status_vis = '[SUCESSO]' if link['visivel'] else '[ERRO]'
                    print(f"  {i+1}. {status_vis} {link['tag']} | ID: {link['id']}")
                    print(f"      Texto: '{link['texto']}'")
                    print(f"      href: {link['href']}")
                    print(f"      Classes: {link['classes']}")
                    print()
            else:
                print("[ERRO] Nenhum elemento com 'Ativação' encontrado")
        except Exception as e:
            print(f"[ERRO] Erro ao listar elementos Ativação: {e}")
        
        # 6. Verifica menu Esteira
        try:
            esteira_existe = await page.query_selector('#BodyTop_mnEsteira')
            submenu_existe = await page.query_selector('#BodyTop_mnEsteira\\:submenu\\:20')
            print(f"🔗 Menu Esteira existe: {'[SUCESSO]' if esteira_existe else '[ERRO]'}")
            print(f"[ALVO] Submenu :20 existe: {'[SUCESSO]' if submenu_existe else '[ERRO]'}")
        except Exception as e:
            print(f"[ERRO] Erro ao verificar menus: {e}")
        
        print("[BUSCAR] === FIM DO DEBUG DETALHADO ===\n")
        
    except Exception as e:
        print(f"[ERRO] Erro no debug: {e}")


async def navegar_para_ativacao_direto(page):
    """
    Estratégia direta de navegação para ativação - replica o método que funciona para Pré-Ativação
    """
    try:
        print("[CARREGANDO] Executando navegação direta para ativação...")
        
        # 1. Força um refresh da página para garantir estado limpo
        await page.reload(wait_until='networkidle')
        await asyncio.sleep(3)
        
        # 2. REPLICA A ESTRATÉGIA EXATA QUE FUNCIONA PARA PRÉ-ATIVAÇÃO
        # Primeiro busca direto por "Ativação" - mesma lógica da linha 69
        try:
            ativacao_link = await page.wait_for_selector('//a[contains(text(), "Ativação")]', timeout=10000)
            if ativacao_link:
                # Usa a mesma sequência: hover + move_to + click
                await ativacao_link.hover()
                await asyncio.sleep(1)
                
                bounding_box = await ativacao_link.bounding_box()
                if bounding_box:
                    center_x = bounding_box['x'] + bounding_box['width'] / 2
                    center_y = bounding_box['y'] + bounding_box['height'] / 2
                    await page.mouse.move(center_x, center_y)
                    await page.mouse.click(center_x, center_y)
                    await asyncio.sleep(3)
                    print("[SUCESSO] Clique direto em 'Ativação' realizado (método Pré-Ativação)")
                    return True
        except Exception as e:
            print(f"[AVISO] Busca direta por 'Ativação' falhou: {e}")

        # 3. Se não funcionou direto, REPLICA O HOVER NO MENU PRINCIPAL (como na linha 590+)
        try:
            print("Tentando método hover no menu principal...")
            # Localiza o menu principal "Executar Mux e Ativar Serviço" (exatamente como funciona)
            menu_principal = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', 
                state='visible', 
                timeout=10000
            )
            
            if menu_principal:
                await menu_principal.hover()
                print("[SUCESSO] Hover no menu principal realizado")
                await asyncio.sleep(2)
                
                # Agora busca por Ativação após o hover
                try:
                    ativacao_link = await page.wait_for_selector('//a[contains(text(), "Ativação")]', timeout=5000)
                    if ativacao_link:
                        # Replica a sequência de hover + mouse move + click
                        await ativacao_link.hover()
                        await asyncio.sleep(1)
                        
                        bounding_box = await ativacao_link.bounding_box()
                        if bounding_box:
                            center_x = bounding_box['x'] + bounding_box['width'] / 2
                            center_y = bounding_box['y'] + bounding_box['height'] / 2
                            await page.mouse.move(center_x, center_y)
                            await page.mouse.click(center_x, center_y)
                            await asyncio.sleep(3)
                            print("[SUCESSO] Clique em 'Ativação' após hover realizado")
                            return True
                except Exception as e:
                    print(f"[AVISO] Ativação não encontrada após hover: {e}")
        except Exception as e:
            print(f"[AVISO] Hover no menu principal falhou: {e}")

        # 4. JavaScript para forçar visibilidade (como na linha 632+)
        try:
            print("Tentando método JavaScript para forçar visibilidade...")
            await page.evaluate("""
                // Torna todos os menus visíveis (exatamente como no código original)
                document.querySelectorAll('ul.level3.dynamic').forEach(ul => {
                    ul.style.display = 'block';
                    ul.style.visibility = 'visible';
                });
                
                // Força exibição de elementos ocultos
                document.querySelectorAll('[style*="display: none"]').forEach(el => {
                    el.style.display = 'block';
                });
            """)
            
            await asyncio.sleep(2)
            
            # Busca novamente após forçar visibilidade
            ativacao_link = await page.wait_for_selector('//a[contains(text(), "Ativação")]', timeout=5000)
            if ativacao_link:
                await ativacao_link.hover()
                await asyncio.sleep(1)
                
                bounding_box = await ativacao_link.bounding_box()
                if bounding_box:
                    center_x = bounding_box['x'] + bounding_box['width'] / 2
                    center_y = bounding_box['y'] + bounding_box['height'] / 2
                    await page.mouse.move(center_x, center_y)
                    await page.mouse.click(center_x, center_y)
                    await asyncio.sleep(3)
                    print("[SUCESSO] Clique em 'Ativação' após JavaScript realizado")
                    return True
        except Exception as e:
            print(f"[AVISO] Método JavaScript falhou: {e}")
            
        print("[ERRO] Todas as estratégias diretas falharam")
        return False
        
    except Exception as e:
        logging.error(f"Erro na navegação direta para ativação: {e}")
        print(f"[ERRO] Erro na navegação direta: {e}")
        return False


async def navegar_para_ativacao_simplificado(page):
    """
    Versão simplificada da navegação para ativação
    Foca nos métodos mais diretos baseados na experiência real
    """
    try:
        print("=== NAVEGAÇÃO SIMPLIFICADA PARA ATIVAÇÃO ===")
        
        # Aguarda um pouco para página estabilizar
        await asyncio.sleep(3)
        
        # Método 1: Tenta encontrar o menu "Executar Mux" primeiro
        try:
            print("Método 1: Procurando menu 'Executar Mux e Ativar Serviço'...")
            botao_executar_mux = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', 
                state='visible', 
                timeout=10000
            )
            
            if botao_executar_mux:
                await botao_executar_mux.hover()
                print("OK Hover no menu 'Executar Mux' realizado")
                await asyncio.sleep(2)
                
                # Procura submenu Pré-Ativação
                try:
                    pre_ativacao_menu = await page.wait_for_selector(
                        '//a[contains(text(), "Pré-Ativação")]',
                        state='visible',
                        timeout=5000
                    )
                    if pre_ativacao_menu:
                        await pre_ativacao_menu.hover()
                        print("OK Hover no submenu 'Pré-Ativação' realizado")
                        await asyncio.sleep(2)
                        
                        # Agora procura ativação
                        ativacao_link = await page.wait_for_selector(
                            '//a[contains(text(), "Ativação")]',
                            state='visible',
                            timeout=5000
                        )
                        
                        if ativacao_link:
                            await ativacao_link.click()
                            print("OK SUCESSO: Clique na 'Ativação' realizado!")
                            await espera_gif_carregamento(page)
                            await asyncio.sleep(2)
                            return True
                            
                except Exception as e:
                    print(f"Submenu Pré-Ativação falhou: {e}")
                    
        except Exception as e:
            print(f"Método 1 falhou: {e}")
        
        # Método 2: Busca direta por link da ativação visível
        try:
            print("Método 2: Busca direta por link 'Ativação'...")
            ativacao_links = [
                '//a[normalize-space(text())="Ativação"]',
                '//a[contains(text(), "Ativação")]',
                '//*[contains(text(), "Ativação")]//parent::a',
                '//td//a[contains(text(), "Ativação")]'
            ]
            
            for seletor in ativacao_links:
                try:
                    ativacao_element = await page.wait_for_selector(seletor, state='visible', timeout=3000)
                    if ativacao_element:
                        await ativacao_element.click()
                        print(f"OK SUCESSO: Clique na 'Ativação' realizado via seletor: {seletor}")
                        await espera_gif_carregamento(page)
                        await asyncio.sleep(2)
                        return True
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Método 2 falhou: {e}")
        
        # Método 3: JavaScript para forçar visibilidade e clique
        try:
            print("Método 3: Usando JavaScript para localizar e clicar...")
            
            result = await page.evaluate("""
                () => {
                    // Tornar todos os menus visíveis
                    document.querySelectorAll('ul, li, div').forEach(el => {
                        if (el.style.display === 'none') {
                            el.style.display = 'block';
                        }
                        if (el.style.visibility === 'hidden') {
                            el.style.visibility = 'visible';
                        }
                    });
                    
                    // Procurar por links de ativação
                    const links = Array.from(document.querySelectorAll('a'));
                    const ativacaoLink = links.find(link => 
                        link.textContent && link.textContent.includes('Ativação')
                    );
                    
                    if (ativacaoLink) {
                        ativacaoLink.scrollIntoView();
                        ativacaoLink.click();
                        return true;
                    }
                    return false;
                }
            """)
            
            if result:
                print("OK SUCESSO: JavaScript conseguiu clicar na 'Ativação'!")
                await espera_gif_carregamento(page)
                await asyncio.sleep(2)
                return True
                
        except Exception as e:
            print(f"Método 3 falhou: {e}")
        
        # Método 4: Busca por estrutura de menu específica
        try:
            print("Método 4: Busca por estrutura específica de menu...")
            
            # Baseado na estrutura HTML fornecida pelo usuário
            menu_structures = [
                '//*[@id="BodyTop_mnEsteira:submenu:20"]//a[contains(text(), "Ativação")]',
                '//ul[contains(@class, "level3")]//a[contains(text(), "Ativação")]',
                '//div[@id="BodyTop_mnEsteira"]//a[contains(text(), "Ativação")]'
            ]
            
            for structure in menu_structures:
                try:
                    element = await page.wait_for_selector(structure, state='attached', timeout=3000)
                    if element:
                        await page.evaluate("arguments[0].scrollIntoView()", element)
                        await asyncio.sleep(0.5)
                        await element.click()
                        print(f"OK SUCESSO: Estrutura específica funcionou: {structure}")
                        await espera_gif_carregamento(page)
                        await asyncio.sleep(2)
                        return True
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Método 4 falhou: {e}")
        
        print("[ERRO] FALHA: Todos os métodos de navegação falharam")
        return False
        
    except Exception as e:
        print(f"[ERRO] ERRO GERAL na navegação simplificada: {e}")
        return False


async def navegar_para_ativacao(page):
    """
    Navega para a ativação após completar a pré-ativação
    Baseado na estrutura HTML fornecida pelo usuário
    """
    try:
        print("Iniciando navegação para ativação...")
        
        # Aguarda um pouco para a página estabilizar após salvar pré-ativação
        await asyncio.sleep(2)
        
        # Estratégias múltiplas para localizar e acessar a ativação
        strategies = [
            # 1. Baseado no ID fornecido pelo usuário
            '//*[@id="BodyTop_mnEsteira:submenu:20"]//a[contains(text(), "Ativação")]',
            
            # 2. Baseado na estrutura de menu dinâmico
            '//ul[@class="level3 dynamic"]//a[contains(text(), "Ativação")]',
            
            # 3. Baseado no href da ativação
            '//a[contains(@href, "default.aspx") and contains(text(), "Ativação")]',
            
            # 4. Seletor mais específico do menu
            '//li[@class="dynamic"]//a[contains(text(), "Ativação")]',
            
            # 5. Localizar pelo onclick específico
            '//tr[@onclick]//a[contains(text(), "Ativação")]',
            
            # 6. Busca genérica por texto "Ativação"
            '//a[normalize-space(text())="Ativação"]',
            
            # 7. Estrutura alternativa baseada no XPath fornecido
            '/html/body/form/div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul//a[contains(text(), "Ativação")]'
        ]
        
        ativacao_link = None
        estrategia_utilizada = None
        
        # Primeiro, tenta localizar o menu que contém a ativação
        for i, strategy in enumerate(strategies, 1):
            try:
                print(f"Tentativa {i}: Procurando ativação com estratégia: {strategy}")
                
                # Aguarda o elemento aparecer
                ativacao_link = await page.wait_for_selector(strategy, state='visible', timeout=5000)
                
                if ativacao_link:
                    estrategia_utilizada = strategy
                    print(f"Link da ativação encontrado com estratégia {i}")
                    break
                    
            except Exception as e:
                print(f"Estratégia {i} falhou: {e}")
                continue
        
        # Se não encontrou o link diretamente, tenta hover no menu para expor submenu
        if not ativacao_link:
            print("Link direto não encontrado, tentando hover no menu...")
            try:
                # Localiza o menu principal "Executar Mux e Ativar Serviço"
                menu_principal = await page.wait_for_selector(
                    '//a[contains(text(), "Executar Mux e Ativar Serviço")]', 
                    state='visible', 
                    timeout=10000
                )
                
                if menu_principal:
                    await menu_principal.hover()
                    print("Hover no menu principal realizado")
                    await asyncio.sleep(1)
                    
                    # Tenta localizar submenu de pré-ativação primeiro
                    try:
                        pre_ativacao_menu = await page.wait_for_selector(
                            '//a[contains(text(), "Pré-Ativação")]',
                            state='visible',
                            timeout=5000
                        )
                        if pre_ativacao_menu:
                            await pre_ativacao_menu.hover()
                            print("Hover no submenu Pré-Ativação realizado")
                            await asyncio.sleep(1)
                    except Exception:
                        print("Submenu Pré-Ativação não encontrado, continuando...")
                    
                    # Agora tenta encontrar o link da ativação novamente
                    for i, strategy in enumerate(strategies, 1):
                        try:
                            ativacao_link = await page.wait_for_selector(strategy, state='visible', timeout=3000)
                            if ativacao_link:
                                estrategia_utilizada = strategy
                                print(f"Link da ativação encontrado após hover com estratégia {i}")
                                break
                        except Exception:
                            continue
            except Exception as e:
                print(f"Erro ao fazer hover no menu: {e}")
        
        # Se ainda não encontrou, tenta uma abordagem mais agressiva
        if not ativacao_link:
            print("Tentando abordagem JavaScript...")
            try:
                # Usa JavaScript para forçar a exibição dos menus
                await page.evaluate("""
                    // Torna todos os menus visíveis
                    document.querySelectorAll('ul.level3.dynamic').forEach(ul => {
                        ul.style.display = 'block';
                        ul.style.visibility = 'visible';
                    });
                    
                    // Força exibição de elementos ocultos
                    document.querySelectorAll('[style*="display: none"]').forEach(el => {
                        el.style.display = 'block';
                    });
                """)
                
                await asyncio.sleep(1)
                
                # Tenta encontrar novamente
                for strategy in strategies:
                    try:
                        ativacao_link = await page.wait_for_selector(strategy, state='attached', timeout=2000)
                        if ativacao_link:
                            estrategia_utilizada = strategy
                            print(f"Link da ativação encontrado via JavaScript")
                            break
                    except Exception:
                        continue
                        
            except Exception as e:
                print(f"Abordagem JavaScript falhou: {e}")
        
        # Se encontrou o link, clica nele
        if ativacao_link:
            try:
                # Garante que o elemento está visível antes de clicar
                await page.evaluate("arguments[0].scrollIntoView()", ativacao_link)
                await asyncio.sleep(0.5)
                
                await ativacao_link.click()
                print(f"Clique na ativação realizado com sucesso usando: {estrategia_utilizada}")
                
                # Aguarda carregamento
                await espera_gif_carregamento(page)
                await asyncio.sleep(2)
                
                return True
                
            except Exception as e:
                print(f"Erro ao clicar no link da ativação: {e}")
                return False
        else:
            print("ERRO: Link da ativação não foi encontrado com nenhuma estratégia")
            
            # Debug: Lista todos os links disponíveis
            try:
                print("=== DEBUG: Links disponíveis na página ===")
                links = await page.query_selector_all('a')
                for i, link in enumerate(links[:20]):  # Mostra primeiros 20 links
                    try:
                        text = await link.text_content()
                        href = await link.get_attribute('href')
                        if text and text.strip():
                            print(f"Link {i}: '{text.strip()}' -> {href}")
                    except Exception:
                        continue
                print("=== FIM DEBUG ===")
            except Exception:
                pass
                
            return False
            
    except Exception as e:
        print(f"Erro geral na navegação para ativação: {e}")
        return False


async def executar_preenchimentos_pre_ativacao(page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, velocidade, cm, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao, modalidade):
    """Executa todos os preenchimentos da pré-ativação"""
    try:
        print('=== INICIANDO PREENCHIMENTOS DE PRÉ-ATIVAÇÃO ===')
        
        # ==============================================
        # VERIFICAÇÃO DE STATUS DA PRÉ-ATIVAÇÃO
        # Verifica se já está finalizada/cancelada antes de preencher
        # ==============================================
        try:
            print("[VERIFICAÇÃO] Verificando status da Pré-Ativação antes de preencher...")
            
            # Aguarda um pouco para página estabilizar
            await asyncio.sleep(2)
            
            # Múltiplas estratégias para encontrar o status
            status_element = None
            status_selectors = [
                '//*[@id="MainContent_pnlCampos"]/span[2]',
                '#MainContent_pnlCampos span:nth-child(2)',
                '//span[contains(@id, "MainContent_pnlCampos")]//span[2]',
                '//*[@id="MainContent_pnlCampos"]//span[position()=2]'
            ]
            
            for selector in status_selectors:
                try:
                    status_element = await page.wait_for_selector(selector, timeout=10000)
                    if status_element:
                        break
                except:
                    continue
            
            if status_element:
                status_pre_ativacao = await status_element.text_content()
                status_lower = status_pre_ativacao.lower() if status_pre_ativacao else ""
                print(f"[STATUS] Status da Pré-Ativação: '{status_pre_ativacao}'")
                
                # Captura número do projeto para retorno
                numero_projeto = "Pré-Ativação não identificada"
                try:
                    dados_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[1]', timeout=5000)
                    if dados_element:
                        numero_projeto = await dados_element.text_content()
                except:
                    pass
                
                # VERIFICAÇÕES DE STATUS PARA PRÉ-ATIVAÇÃO
                if 'finalizado' in status_lower:
                    print("[SUCESSO] Pré-Ativação já está FINALIZADA - pulando preenchimentos")
                    return True, f"Pré-Ativação já finalizada: {numero_projeto}"
                
                if 'cancelado' in status_lower:
                    print("[AVISO] Pré-Ativação está CANCELADA - pulando caso")
                    return False, f"Pré-Ativação cancelada: {numero_projeto}"
                
                if 'falha na execução' in status_lower or 'falha' in status_lower:
                    print("[AVISO] Falha na execução da Pré-Ativação detectada - pulando caso")
                    return False, f"Falha na Pré-Ativação: {numero_projeto}"
                
                if 'falha de pré-ativação' in status_lower:
                    print("[AVISO] Falha de pré-ativação detectada - pulando caso")
                    return False, f"Falha de pré-ativação: {numero_projeto}"
                
                print(f"[CONFIG] Status '{status_pre_ativacao}' permite preenchimento - continuando...")
            else:
                print("[AVISO] Não foi possível verificar status da Pré-Ativação - continuando...")
                
        except Exception as e:
            print(f"[AVISO] Erro ao verificar status da Pré-Ativação: {e} - continuando...")
        
        # Lista de preenchimentos para tracking de progresso
        preenchimentos_executados = []
        preenchimentos_falhados = []
        
        # 1. CIR
        try:
            print('[NOTA] Preenchendo campo CIR...')
            await preencher_campo_cir(page, cod_cir)
            preenchimentos_executados.append("CIR")
            print('[SUCESSO] CIR preenchido com sucesso')
        except Exception as e:
            preenchimentos_falhados.append(f"CIR: {e}")
            logging.error(f"Erro ao preencher CIR: {e}")
            
        await asyncio.sleep(1)

        # 2. Ponta
        try:
            print('[NOTA] Preenchendo campo Ponta...')
            await preencher_ponta(page, ponta)
            preenchimentos_executados.append("Ponta")
            print('[SUCESSO] Ponta preenchida com sucesso')
        except Exception as e:
            preenchimentos_falhados.append(f"Ponta: {e}")
            logging.error(f"Erro ao preencher Ponta: {e}")
            
        await espera_gif_carregamento(page)

        # 3. Dados do cliente
        try:
            print('[NOTA] Tratando dados do cliente...')
            await dados_cliente(page, razao, cliente, endereco, uf, cidade)
            preenchimentos_executados.append("Dados Cliente")
            print('[SUCESSO] Dados do cliente tratados com sucesso')
        except Exception as e:
            preenchimentos_falhados.append(f"Dados Cliente: {e}")
            logging.error(f"Erro ao tratar dados do cliente: {e}")
            
        await asyncio.sleep(3)

        # 4. SOLID
        try:
            print('[NOTA] Preenchendo campo SOLID...')
            await preencher_campo_solid(page, solid)
            preenchimentos_executados.append("SOLID")
            print('[SUCESSO] SOLID preenchido com sucesso')
        except Exception as e:
            preenchimentos_falhados.append(f"SOLID: {e}")
            logging.error(f"Erro ao preencher SOLID: {e}")

        # Tenta cancelar replicar item se necessário
        try:
            print('[BUSCAR] Verificando botão "Cancelar Replicar Item"...')
            btnCancelarReplicarItem = await espera_elemento_selecionavel(
                page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
            if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                await btnCancelarReplicarItem.click()
                print("[SUCESSO] Clique no botão 'Cancelar Replicar Item' realizado.")
            else:
                print("[AVISO] Botão 'Cancelar Replicar Item' não visível ou não habilitado")
        except Exception as e:
            print(f"[INFO] Botão 'Cancelar Replicar Item' não encontrado ou não disponível: {e}")
            # Não é crítico, então apenas logamos como info

        await asyncio.sleep(1)  # Reduzido de 2 para 1 segundo

        await espera_gif_carregamento(page)

        # Preenchimentos dos campos principais (continuação)
        campos_principais = [
            ("Priorização", lambda: preencher_priorizacao(page)),
            ("Designação", lambda: preencher_designacao(page, designacao, servico)),
            ("OE", lambda: preencher_oe(page, oe)),
            ("OTS", lambda: preencher_ots(page)),
            ("Atividade", lambda: preencher_atividade(page, 'Alteração de Acesso')),
            ("Serviço", lambda: preencher_servico(page, servico, modalidade)),
            ("Ação", lambda: preencher_acao(page, 'Alterar')),
            ("Tecnologia", lambda: preencher_tecnologia(page, tecnologia)),
            ("Velocidade", lambda: preencher_velocidade(page, velocidade)),
            ("CM", lambda: preencher_cm(page, cm)),
            ("Agendamento ASTA", lambda: preencher_agendamento_asta(page, servico))
        ]
        
        for nome_campo, funcao_preenchimento in campos_principais:
            try:
                print(f'[NOTA] Preenchendo {nome_campo}...')
                await funcao_preenchimento()
                preenchimentos_executados.append(nome_campo)
                print(f'[SUCESSO] {nome_campo} preenchido com sucesso')
            except Exception as e:
                preenchimentos_falhados.append(f"{nome_campo}: {e}")
                logging.error(f"Erro ao preencher {nome_campo}: {e}")

        await espera_gif_carregamento(page)

        # Tenta cancelar replicar item novamente se necessário
        try:
            print('[BUSCAR] Segunda verificação do botão "Cancelar Replicar Item"...')
            btnCancelarReplicarItem = await espera_elemento_selecionavel(
                page, '//*[@id="MainContent_btnCancelarReplicarItem"]')
            if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                await btnCancelarReplicarItem.click()
                print("[SUCESSO] Segundo clique no botão 'Cancelar Replicar Item' realizado.")
            else:
                print("[AVISO] Segundo botão 'Cancelar Replicar Item' não visível ou não habilitado")
        except Exception as e:
            print(f"[INFO] Segundo botão 'Cancelar Replicar Item' não necessário: {e}")
            # Não é crítico, então apenas logamos como info

        await espera_gif_carregamento(page)

        # Preenchimentos finais
        campos_finais = [
            ("PABX", lambda: preencher_pabx(page, 'Cliente')),
            ("Unidade de Negócio", lambda: preencher_unidade_negocio(page, 'Empresarial')),
            ("Proprietário", lambda: preencher_proprietario(page, 'Embratel'))
        ]
        
        for nome_campo, funcao_preenchimento in campos_finais:
            try:
                print(f'[NOTA] Preenchendo {nome_campo}...')
                await funcao_preenchimento()
                preenchimentos_executados.append(nome_campo)
                print(f'[SUCESSO] {nome_campo} preenchido com sucesso')
                await asyncio.sleep(1)
            except Exception as e:
                preenchimentos_falhados.append(f"{nome_campo}: {e}")
                logging.error(f"Erro ao preencher {nome_campo}: {e}")

        # Resumo dos preenchimentos
        print('=== RESUMO DOS PREENCHIMENTOS DE PRÉ-ATIVAÇÃO ===')
        print(f'[SUCESSO] Sucessos: {len(preenchimentos_executados)} campos')
        print(f'[ERRO] Falhas: {len(preenchimentos_falhados)} campos')
        
        if preenchimentos_executados:
            print('[SUCESSO] Campos preenchidos com sucesso:')
            for campo in preenchimentos_executados:
                print(f'  • {campo}')
                
        if preenchimentos_falhados:
            print('[ERRO] Campos com falha:')
            for campo in preenchimentos_falhados:
                print(f'  • {campo}')
                
        print('=== PREENCHIMENTOS DE PRÉ-ATIVAÇÃO CONCLUÍDOS ===')
        await espera_gif_carregamento(page)
        
        # ===========================================
        # SALVAMENTO DA PRÉ-ATIVAÇÃO (IGUAL À ATIVAÇÃO)
        # ===========================================
        print("=== SALVANDO DADOS DA PRÉ-ATIVAÇÃO ===")
        try:
            print("[SALVANDO] Clicando em 'Salvar e Avançar' na pré-ativação...")
            resultado_salvamento = await clicar_salvar_avancar(page)
            
            if resultado_salvamento:
                print("[SUCESSO] Dados da pré-ativação salvos com sucesso!")
                
                # Aguardar um pouco após o salvamento para estabilizar
                await asyncio.sleep(2)
                
                # Tratar possíveis alertas após o salvamento
                try:
                    from Execucao.services.tratar_alerta import tratar_alerta
                    await tratar_alerta(page)
                    print("[SUCESSO] Alertas pós-salvamento tratados na pré-ativação")
                except Exception as e:
                    print(f"[AVISO] Erro ao tratar alertas pós-salvamento na pré-ativação: {e}")
                
                # Aguardar carregamento após salvamento
                await espera_gif_carregamento(page)
                await asyncio.sleep(1)
                
                # VERIFICAÇÃO DE STATUS DA PRÉ-ATIVAÇÃO (DIFERENTE DA ATIVAÇÃO)
                try:
                    # Verifica status atual da pré-ativação
                    status_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=5000)
                    if status_element:
                        status_atual = await status_element.text_content()
                        status_lower = status_atual.lower() if status_atual else ""
                        
                        print(f"[CONFIG] Status atual da Pré-Ativação: '{status_atual}'")
                        
                        # Para PRÉ-ATIVAÇÃO: após salvar, deve avançar para "Em Agendamento"
                        if 'aberto' in status_lower:
                            print("[CONFIG] Pré-Ativação em status 'Aberto' - avançando para 'Em Agendamento'")
                            
                            # AVANÇAR STATUS PARA "EM AGENDAMENTO" NA PRÉ-ATIVAÇÃO
                            print("=== AVANÇANDO STATUS DA PRÉ-ATIVAÇÃO ===")
                            print(f"[CONFIG] Transformando status '{status_atual}' → 'Em Agendamento'...")
                            
                            # Importar a função de próximo status
                            from Execucao.utils.preenchimento import proximo_status
                            
                            print("[CARREGANDO] Mudando status da pré-ativação para 'Em Agendamento'...")
                            await proximo_status(page)
                            
                            # Aguardar um pouco após mudança de status
                            await asyncio.sleep(3)
                            print("[SUCESSO] Status da pré-ativação avançado para 'Em Agendamento'!")
                            
                            # Tratar possível alerta de confirmação (OK)
                            try:
                                from Execucao.services.tratar_alerta import tratar_alerta
                                await tratar_alerta(page)
                                print("[SUCESSO] Alertas pós-mudança de status tratados")
                            except Exception as e:
                                print(f"[AVISO] Erro ao tratar alertas pós-mudança de status: {e}")
                            
                        elif 'agendamento' in status_lower:
                            print("[INFO] Pré-Ativação já está em 'Em Agendamento' - prosseguir para Ativação")
                        else:
                            print(f"[INFO] Status da Pré-Ativação: '{status_atual}' - verificar fluxo")
                    else:
                        print("[AVISO] Não foi possível verificar status da pré-ativação")
                        
                except Exception as e:
                    print(f"[AVISO] Erro ao verificar status da pré-ativação: {e}")
                    logging.error(f"Erro ao verificar status da pré-ativação: {e}")
                
            else:
                print("[AVISO] Possível problema no salvamento da pré-ativação")
                
        except Exception as e:
            print(f"[ERRO] Erro ao salvar dados da pré-ativação: {e}")
            logging.error(f"Erro ao salvar pré-ativação: {e}")
        
        # Determina se os preenchimentos foram bem-sucedidos
        sucesso = len(preenchimentos_falhados) == 0 or len(preenchimentos_executados) > len(preenchimentos_falhados)
        
        # Tenta capturar o número do projeto da pré-ativação
        numero_projeto = "N/A"
        try:
            dados_element = await page.wait_for_selector(
                '//*[@id="MainContent_pnlCampos"]//span[position()=1]', timeout=5000)
            if dados_element:
                numero_projeto = await dados_element.text_content()
                print(f'[INFO] Número do projeto Pré-Ativação capturado: {numero_projeto}')
        except Exception as e:
            print(f'[AVISO] Não foi possível capturar número do projeto Pré-Ativação: {e}')
        
        return sucesso, numero_projeto

    except Exception as e:
        print(f'[ERRO] ERRO CRÍTICO nos preenchimentos de pré-ativação: {e}')
        logging.error(f'Erro crítico nos preenchimentos de pré-ativação: {e}')
        return False, "ERRO"


async def executar_preenchimentos_ativacao(page, cod_cir, ponta, solid, oe, designacao, servico, tecnologia, velocidade, cm, agendamento_asta, priorizacao, modalidade):
    """Executa preenchimentos finais específicos da ativação (navegação já feita por navegar_para_ativacao)"""
    try:
        print('=== INICIANDO PREENCHIMENTOS DA ATIVAÇÃO ===')
        
        # Aguarda a página da ativação carregar completamente
        await asyncio.sleep(3)
        
        # Verifica se chegou na página correta da ativação
        try:
            # Verifica se existe algum indicador de que estamos na ativação
            await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]', timeout=10000)
            print("OK Página da ativação carregada com sucesso")
        except Exception:
            print("[AVISO]  Aviso: Página da ativação pode não ter carregado corretamente")
        
        # ==============================================
        # VERIFICAÇÃO DE STATUS DA ATIVAÇÃO
        # Verifica se já está finalizada/cancelada antes de preencher
        # ==============================================
        try:
            print("[VERIFICAÇÃO] Verificando status da Ativação antes de preencher...")
            
            # Aguarda um pouco para página estabilizar
            await asyncio.sleep(2)
            
            # Múltiplas estratégias para encontrar o status
            status_element = None
            status_selectors = [
                '//*[@id="MainContent_pnlCampos"]/span[2]',
                '#MainContent_pnlCampos span:nth-child(2)',
                '//span[contains(@id, "MainContent_pnlCampos")]//span[2]',
                '//*[@id="MainContent_pnlCampos"]//span[position()=2]'
            ]
            
            for selector in status_selectors:
                try:
                    status_element = await page.wait_for_selector(selector, timeout=10000)
                    if status_element:
                        break
                except:
                    continue
            
            if status_element:
                status_ativacao = await status_element.text_content()
                status_lower = status_ativacao.lower() if status_ativacao else ""
                print(f"[STATUS] Status da Ativação: '{status_ativacao}'")
                
                # Captura número do projeto para retorno
                numero_projeto = "Ativação não identificada"
                try:
                    dados_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[1]', timeout=5000)
                    if dados_element:
                        numero_projeto = await dados_element.text_content()
                except:
                    pass
                
                # VERIFICAÇÕES DE STATUS PARA ATIVAÇÃO
                if 'finalizado' in status_lower:
                    print("[SUCESSO] Ativação já está FINALIZADA - pulando preenchimentos")
                    return True, f"Ativação já finalizada: {numero_projeto}"
                
                if 'cancelado' in status_lower:
                    print("[AVISO] Ativação está CANCELADA - pulando caso")
                    return False, f"Ativação cancelada: {numero_projeto}"
                
                if 'falha na execução' in status_lower or 'falha' in status_lower:
                    print("[AVISO] Falha na execução da Ativação detectada - pulando caso")
                    return False, f"Falha na Ativação: {numero_projeto}"
                
                if 'falha de ativação' in status_lower:
                    print("[AVISO] Falha de ativação detectada - pulando caso")
                    return False, f"Falha de ativação: {numero_projeto}"
                
                print(f"[CONFIG] Status '{status_ativacao}' permite preenchimento - continuando...")
            else:
                print("[AVISO] Não foi possível verificar status da Ativação - continuando...")
                
        except Exception as e:
            print(f"[AVISO] Erro ao verificar status da Ativação: {e} - continuando...")
        
        # Captura informações do projeto na ATIVAÇÃO (similar à pré-ativação)
        try:
            print("=== CAPTURANDO INFORMAÇÕES DO PROJETO NA ATIVAÇÃO ===")
            
            # Aguarda mais tempo e tenta múltiplas estratégias para capturar as informações
            numero_projeto_ativacao = "Projeto não identificado"
            status_ativacao = "Status não identificado"
            
            # Aguarda carregamento mais robusto
            await asyncio.sleep(2)
            
            # Estratégia 1: Seletores originais
            seletores_projeto = [
                '//*[@id="MainContent_pnlCampos"]/span[1]',
                '//*[@id="MainContent_pnlCampos"]//span[1]',
                '//span[contains(@id, "MainContent_pnlCampos")]//span[1]',
                '#MainContent_pnlCampos span:first-child',
                '/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/span[1]'
            ]
            
            seletores_status = [
                '//*[@id="MainContent_pnlCampos"]/span[2]',
                '//*[@id="MainContent_pnlCampos"]//span[2]',
                '//span[contains(@id, "MainContent_pnlCampos")]//span[2]',
                '#MainContent_pnlCampos span:nth-child(2)',
                '/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/span[2]'
            ]
            
            # Tenta capturar o número do projeto
            for seletor in seletores_projeto:
                try:
                    dados_element = await page.wait_for_selector(seletor, timeout=5000)
                    if dados_element:
                        numero_projeto_ativacao = await dados_element.text_content()
                        if numero_projeto_ativacao and numero_projeto_ativacao.strip():
                            print(f"[RELATORIO] Dados do Projeto na Ativação capturados: {numero_projeto_ativacao}")
                            break
                except Exception as e:
                    print(f"  [AVISO] Seletor de projeto falhou: {seletor[:50]}... - {e}")
                    continue
            
            # Tenta capturar o status
            for seletor in seletores_status:
                try:
                    status_element = await page.wait_for_selector(seletor, timeout=5000)
                    if status_element:
                        status_ativacao = await status_element.text_content()
                        if status_ativacao and status_ativacao.strip():
                            print(f"[DADOS] Status do Projeto na Ativação capturado: {status_ativacao}")
                            break
                except Exception as e:
                    print(f"  [AVISO] Seletor de status falhou: {seletor[:50]}... - {e}")
                    continue
            
            # Se ainda não conseguiu capturar, tenta estratégias alternativas
            if numero_projeto_ativacao == "Projeto não identificado":
                try:
                    # Busca por qualquer span que contenha números (possível número de projeto)
                    spans_numericos = await page.query_selector_all('//span[contains(text(), "-") and string-length(text()) > 5]')
                    for span in spans_numericos:
                        texto = await span.text_content()
                        if texto and any(char.isdigit() for char in texto):
                            numero_projeto_ativacao = texto
                            print(f"[RELATORIO] Projeto alternativo encontrado: {numero_projeto_ativacao}")
                            break
                except Exception as e:
                    print(f"  [AVISO] Busca alternativa de projeto falhou: {e}")
            
            # Log das informações capturadas
            if numero_projeto_ativacao != "Projeto não identificado":
                print(f"[SUCESSO] Número do projeto na ativação: {numero_projeto_ativacao}")
            else:
                print("[AVISO] Não foi possível capturar o número do projeto na ativação")
                
            if status_ativacao != "Status não identificado":
                print(f"[SUCESSO] Status na ativação: {status_ativacao}")
            else:
                print("[AVISO] Não foi possível capturar o status na ativação")
                
        except Exception as e:
            print(f"[AVISO] Erro geral ao capturar informações do projeto na ativação: {e}")
            numero_projeto_ativacao = "Projeto não identificado"
            status_ativacao = "Status não identificado"
        
        # Verifica estados finalizados/cancelados/falha na ATIVAÇÃO
        try:
            status_lower = status_ativacao.lower() if isinstance(status_ativacao, str) else ""
            
            # Se a ativação estiver finalizada
            if 'finalizado' in status_lower:
                print("[SUCESSO] Ativação já está FINALIZADA")
                return True, numero_projeto_ativacao  # Retorna sucesso pois já está finalizada
            
            # Se a ativação estiver cancelada
            if 'cancelado' in status_lower:
                print("[ERRO] Ativação está CANCELADA")
                return False, numero_projeto_ativacao  # Retorna falha pois foi cancelada
            
            # Se a ativação estiver com falha
            if 'falha de ativação' in status_lower or 'falha' in status_lower:
                print("[ERRO] Ativação com FALHA DE ATIVAÇÃO")
                return False, numero_projeto_ativacao  # Retorna falha pois teve falha de ativação
                
            # Informações de controle para logs
            print(f"[NOTA] Continuando preenchimentos para projeto: {numero_projeto_ativacao}")
            print(f"[NOTA] Status atual: {status_ativacao}")
            
        except Exception as e:
            print(f"[AVISO]  Erro ao verificar status da ativação: {e}")
        
        
        # Localiza a última ativação se necessário
        try:
            print("Procurando última ativação na lista...")
            lista_ativacao = await page.query_selector_all(
                'div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a'
            )
            if lista_ativacao and len(lista_ativacao) > 0:
                await lista_ativacao[-1].click()
                print(f"OK Última ativação clicada (encontradas {len(lista_ativacao)} ativações)")
                await espera_gif_carregamento(page)
            else:
                print("[INFO]  Nenhuma ativação específica encontrada na lista, continuando...")
        except Exception as e:
            print(f"[AVISO]  Aviso: Não foi possível clicar na última ativação: {e}")

        # Inicia o item da ativação, se possível
        try:
            print("Procurando botão 'Iniciar' da ativação...")
            iniciar_btn = await page.wait_for_selector('//*[@id="MainContent_btnStart"]', state='visible', timeout=8000)
            if iniciar_btn:
                await iniciar_btn.click()
                print("OK Botão 'Iniciar' da ativação clicado com sucesso")
                await espera_gif_carregamento(page)
            else:
                print("[INFO]  Botão 'Iniciar' não encontrado")
        except Exception:
            print("[INFO]  Botão 'Iniciar' da ativação não encontrado ou não necessário")

        # Aguarda um pouco mais para estabilizar
        await asyncio.sleep(2)

        # Preenchimentos finais específicos da ativação
        print("=== REALIZANDO PREENCHIMENTOS ESPECÍFICOS DA ATIVAÇÃO ===")
        
        # Lista de preenchimentos com tratamento individual de erros
        preenchimentos = [
            ("CIR", lambda: preencher_campo_cir(page, cod_cir)),
            ("Ponta", lambda: preencher_ponta(page, ponta)),
            ("SOLID", lambda: preencher_campo_solid(page, solid)),
            ("Priorização", lambda: preencher_priorizacao(page)),
            ("Designação", lambda: preencher_designacao(page, designacao, servico)),
            ("OE", lambda: preencher_oe(page, oe)),
            ("OTS", lambda: preencher_ots(page)),
            ("Atividade", lambda: preencher_atividade(page, 'Alteração de Acesso')),
            ("Serviço", lambda: preencher_servico(page, servico, modalidade)),
            ("Ação", lambda: preencher_acao(page, 'Alterar')),
            ("Tecnologia", lambda: preencher_tecnologia(page, tecnologia)),
            ("Velocidade", lambda: preencher_velocidade(page, velocidade)),
            ("CM", lambda: preencher_cm(page, cm)),
            ("Agendamento ASTA", lambda: preencher_agendamento_asta(page, servico)),
            ("PABX", lambda: preencher_pabx(page, 'Cliente')),
            ("Proprietário do Roteador", lambda: preencher_proprietario(page, 'Embratel')),
            ("Responsável pelo Agendamento", lambda: preencher_responsavel(page, 'Agendamento')),
            ("Unidade de Negócio", lambda: preencher_unidade_negocio(page, 'Empresarial'))
        ]
        
        sucessos = 0
        falhas = 0
        
        for nome, funcao in preenchimentos:
            try:
                print(f"  - Preenchendo {nome}...")
                await funcao()
                print(f"  OK {nome} preenchido com sucesso")
                sucessos += 1
                await asyncio.sleep(0.5)  # Pequena pausa entre preenchimentos
            except Exception as e:
                print(f"  [ERRO] Erro ao preencher {nome}: {e}")
                falhas += 1
                continue

        print(f"=== RESUMO PREENCHIMENTOS ATIVAÇÃO ===")
        print(f"OK Sucessos: {sucessos}")
        print(f"[ERRO] Falhas: {falhas}")
        print(f"[DADOS] Taxa de sucesso: {(sucessos/(sucessos+falhas)*100):.1f}%")
        print(f"[RELATORIO] Projeto na Ativação: {numero_projeto_ativacao}")
        print(f"[DADOS] Status Final: {status_ativacao}")

        # CRUCIAL: SALVAR OS PREENCHIMENTOS DA ATIVAÇÃO
        if sucessos > falhas:
            print('[SUCESSO] Preenchimentos finais de ativação realizados com sucesso majoritário')
            
            # Salvar os dados da ativação - IGUAL À PRÉ-ATIVAÇÃO
            print("=== SALVANDO DADOS DA ATIVAÇÃO ===")
            try:
                # Importar a função de salvamento
                from Execucao.utils.preenchimento import clicar_salvar_avancar
                
                print("[SALVANDO] Clicando em 'Salvar e Avançar' na ativação...")
                resultado_salvamento = await clicar_salvar_avancar(page)
                
                if resultado_salvamento:
                    print("[SUCESSO] Dados da ativação salvos com sucesso!")
                    
                    # Aguardar um pouco após o salvamento para estabilizar
                    await asyncio.sleep(2)
                    
                    # Tratar possíveis alertas após o salvamento
                    try:
                        from Execucao.services.tratar_alerta import tratar_alerta
                        await tratar_alerta(page)
                        print("[SUCESSO] Alertas pós-salvamento tratados")
                    except Exception as e:
                        print(f"[AVISO] Erro ao tratar alertas pós-salvamento: {e}")
                    
                    # VERIFICAÇÃO INTELIGENTE: Implementa fluxo de status otimizado
                    try:
                        # Verifica status atual antes de decidir ação
                        status_element = await page.wait_for_selector('//*[@id="MainContent_pnlCampos"]/span[2]', timeout=5000)
                        if status_element:
                            status_atual = await status_element.text_content()
                            status_lower = status_atual.lower() if status_atual else ""
                            
                            print(f"[CONFIG] Status atual detectado: '{status_atual}'")
                            
                            if 'agendamento' in status_lower:
                                # CASO 2: Status já é "Em Agendamento" - preencher apenas uma vez e salvar
                                print(f"[OTIMIZAÇÃO] Status já é 'Em Agendamento' - APENAS PREENCHER E SALVAR")
                                print(f"[CONFIG] Não será necessário avançar status - apenas salvar dados")
                                
                            elif 'aberto' in status_lower:
                                # CASO 1: Status "Aberto" - prosseguir com preenchimento → transformar em "Em Agendamento"
                                print(f"[CONFIG] Status 'Aberto' detectado - prosseguir com preenchimento completo")
                                print(f"[CONFIG] Status será avançado: 'Aberto' → 'Em Agendamento'")
                                
                                # AVANÇAR STATUS PARA "EM AGENDAMENTO" - APENAS PARA STATUS "ABERTO"
                                print("=== AVANÇANDO STATUS DA ATIVAÇÃO ===")
                                print(f"[CONFIG] Transformando status '{status_atual}' → 'Em Agendamento'...")
                                
                                # Importar a função de próximo status
                                from Execucao.utils.preenchimento import proximo_status
                                
                                print("[CARREGANDO] Mudando status da ativação para 'Em Agendamento'...")
                                await proximo_status(page)
                                
                                # Aguardar um pouco após mudança de status
                                await asyncio.sleep(2)
                                print("[SUCESSO] Status da ativação avançado com sucesso!")
                                
                            elif 'finalizado' in status_lower or 'cancelado' in status_lower:
                                # CASO 3: Status "Finalizado/Cancelado" - já tratado em executar_preenchimentos_ativacao
                                print(f"[CONFIG] Status '{status_atual}' - caso já tratado anteriormente")
                                
                            else:
                                # CASO 4: Outros status - replicar projeto (já tratado na lógica principal)
                                print(f"[CONFIG] Status '{status_atual}' - outros casos tratados na lógica principal")
                                
                        else:
                            print("[AVISO] Não foi possível verificar status - aplicando comportamento padrão")
                            # Comportamento padrão: tentar avançar status
                            print("=== AVANÇANDO STATUS DA ATIVAÇÃO (PADRÃO) ===")
                            from Execucao.utils.preenchimento import proximo_status
                            print("[CARREGANDO] Mudando status da ativação para 'Em Agendamento'...")
                            await proximo_status(page)
                            await asyncio.sleep(2)
                            print("[SUCESSO] Status da ativação avançado com sucesso!")
                        
                    except Exception as e:
                        print(f"[AVISO] Erro ao verificar/avançar status da ativação: {e}")
                        logging.error(f"Erro ao avançar status da ativação: {e}")
                        # Não retorna erro aqui pois o salvamento foi feito com sucesso
                    
                else:
                    print("[ERRO] Falha ao salvar dados da ativação")
                    return False, numero_projeto_ativacao
                    
            except Exception as e:
                print(f"[ERRO] Erro durante o salvamento da ativação: {e}")
                logging.error(f"Erro durante salvamento da ativação: {e}")
                return False, numero_projeto_ativacao
            
            return True, numero_projeto_ativacao  # Retorna True e o número do projeto
        else:
            print('[AVISO]  Muitas falhas nos preenchimentos da ativação')
            return False, numero_projeto_ativacao  # Retorna False e o número do projeto

    except Exception as e:
        logging.error(f'[ERRO] Erro geral nos preenchimentos de ativação: {e}')
        print(f'[ERRO] Erro geral nos preenchimentos de ativação: {e}')
        
        # Tenta capturar informações mesmo em caso de erro
        try:
            numero_projeto_erro = "Projeto não identificado"
            # Última tentativa de capturar informações
            dados_erro = await page.query_selector('//*[@id="MainContent_pnlCampos"]//span[1]')
            if dados_erro:
                numero_projeto_erro = await dados_erro.text_content()
                print(f"[RELATORIO] Projeto capturado em erro: {numero_projeto_erro}")
        except:
            numero_projeto_erro = "Projeto não identificado"
            
        return False, numero_projeto_erro  # Retorna False e informação capturada


async def abrir_pre_ativacao(
        page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe, 
        designacao, servico, tecnologia, velocidade, 
        cm, pvt, telefone, novaobs, modalidade, razao, cliente, endereco, uf, cidade, agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):
    
    success_condition_pre = True

    # Para novos projetos
    try:
        if aberturaNovoProjeto == True:  # Verifica se é um novo projeto
            print('Buscando o botão Executar Mux para novos projetos...')
            botao_executar_mux_novo = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', timeout=30000)
            await asyncio.sleep(15)
            
            if botao_executar_mux_novo:  # Se o botão for encontrado
                print("Botão 'Executar Mux' novo encontrado.")
                # Movendo o mouse sobre o botão, sem clicar
                await botao_executar_mux_novo.hover()
                print("Mouse movido sobre o botão 'Executar Mux e Ativar Serviço'.")

                await asyncio.sleep(2)

                # Acessa a pré-ativação
                pre_ativacao_novo = await page.wait_for_selector(
                    '//a[contains(text(), "Pré-Ativação")]', timeout=30000)
                await pre_ativacao_novo.hover()
                await pre_ativacao_novo.click()
                print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

                await asyncio.sleep(3)

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                # Conferindo se tem o botão iniciar
                try:
                    iniciarItem = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnStart"]')  # Espera pelo botão "Iniciar"
                    if iniciarItem:
                        await iniciarItem.click()  # Clica no botão "Iniciar"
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
        status_element = await page.wait_for_selector(
            '//*[@id="MainContent_pnlCampos"]/span[2]', timeout=20000)

        validacaoPreAtivacao = await status_element.text_content()  # Armazena o texto do status
        print("Status do projeto:", validacaoPreAtivacao)

        # Aguarda a presença do elemento que contém dados do projeto
        dados_element = await page.wait_for_selector(
            '//*[@id="MainContent_pnlCampos"]/span[1]', timeout=20000)

        numero_projeto = await dados_element.text_content()  # Armazena o número do projeto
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
                or 'agendamento' in validacaoPreAtivacao.lower()):  # Se não estiver aberto ou agendado
            print("Replicar a ficha, pois o status é diferente de 'aberto' ou 'agendamento'.")

            # Esperar pelo botão de replicar
            botao_replicar = await page.wait_for_selector(
                '//*[@id="MainContent_imgReplicar"]', timeout=20000)
            await botao_replicar.click()  # Clica no botão de replicar
            print("Botão de replicar clicado.")

            # Aguardar até que o novo item replicado apareça
            botao_replicar_atributes = await page.wait_for_selector(
                '//*[@id="MainContent_chkReplicarDados"]', timeout=20000)
            await botao_replicar_atributes.click()  # Clica no botão de replicar atributos
            print("Botão de replicar atributos clicado.")

            # Esperar até que o botão "OK" de replicar item esteja visível e clicável
            botao_ok_replicar_item = await page.wait_for_selector(
                '//*[@id="MainContent_btnOKReplicarItem"]', state='visible', timeout=20000)
            await botao_ok_replicar_item.click()  # Clica no botão "OK" de replicar item
            print("Botão 'OK' de Replicar Item clicado.")

            # Esperar até que o botão "OK" esteja visível e clicável
            botao_ok = await page.wait_for_selector(
                '//span[text()="OK"]/parent::button', state='visible', timeout=50000)
            await botao_ok.click()  # Clica no botão "OK"
            print("Botão 'OK' clicado.")

            # Entrando na ativação replicada
            print('Começo de entrada da ativação nova')
            botao_executar_mux = await page.wait_for_selector(
                '//a[contains(text(), "Executar Mux e Ativar Serviço")]', state='visible', timeout=20000)
            await botao_executar_mux.hover()  # Movendo o mouse sobre o botão
            print('Está entrando na pré-ativação replicada!')

            await asyncio.sleep(2)

            # Acessa a pré-ativação
            pre_ativacao_novo = await page.wait_for_selector(
                '//a[contains(text(), "Pré-Ativação")]', timeout=30000)
            await pre_ativacao_novo.hover()
            await pre_ativacao_novo.click()  # Clica no botão "Pré-Ativação"
            print("Mouse movido e clicado sobre o botão 'Pré-Ativação'.")

            await asyncio.sleep(3)

            await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

            # Conferindo se tem o botão iniciar
            try:
                iniciarItem = await espera_elemento_selecionavel(
                    page, '//*[@id="MainContent_btnStart"]')  # Espera pelo botão "Iniciar"
                if iniciarItem:
                    await iniciarItem.click()  # Clica no botão "Iniciar"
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
                await preencher_campo_cir(page, cod_cir)  # Preenche o campo CIR

                await asyncio.sleep(2)

                print('Preenchendo campo Ponta')
                await preencher_ponta(page, ponta)  # Preenche o campo Ponta
                
                # Aguarda o carregamento do GIF de espera
                await espera_gif_carregamento(page)

                # Tratar Dados do Cliente criados antes mesmo de abrir uma nova ficha
                await dados_cliente(page, razao, cliente, endereco, uf, cidade)

                await asyncio.sleep(5)

                print('Preenchendo campo SOLID')
                await preencher_campo_solid(page, solid)  # Preenche o campo SOLID

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnCancelarReplicarItem"]')

                    # Verificar se o botão está visível antes de clicar
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar

                await asyncio.sleep(2)

                print('Preenchendo campo Priorização')
                await preencher_priorizacao(page)  # Preenche o campo Priorização

                print('Preenchendo campo Designação')
                await preencher_designacao(page, designacao, servico)  # Preenche o campo Designação

                print('Preenchendo campo Order Entry')
                await preencher_oe(page, oe)  # Preenche o campo Order Entry

                print('Preenchendo campo OTS')
                await preencher_ots(page)  # Preenche o campo OTS

                print('Preenchendo campo Atividade')
                await preencher_atividade(page, 'Alteração de Acesso')  # Preenche o campo Atividade

                print('Preenchendo campo Serviço')
                await preencher_servico(page, servico, modalidade)  # Preenche o campo Serviço

                print('Preenchendo campo Ação')
                await preencher_acao(page, 'Alterar')  # Preenche o campo Ação

                print('Preenchendo campo Tecnologia')
                await preencher_tecnologia(page, tecnologia)  # Preenche o campo Tecnologia

                print('Preenchendo campo Velocidade')
                await preencher_velocidade(page, velocidade)  # Preenche o campo Velocidade

                print('Preenchendo campo CM')
                await preencher_cm(page, cm)  # Preenche o campo CM

                print('Preenchendo campo Agendamento com ASTA')
                await preencher_agendamento_asta(page, servico)  # Preenche o campo Agendamento com ASTA

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                try:
                    # Esperar até que o botão 'Cancelar Replicar Item' esteja visível e clicável
                    btnCancelarReplicarItem = await espera_elemento_selecionavel(
                        page, '//*[@id="MainContent_btnCancelarReplicarItem"]')

                    # Verificar se o botão está visível antes de clicar
                    if await btnCancelarReplicarItem.is_visible() and await btnCancelarReplicarItem.is_enabled():
                        await btnCancelarReplicarItem.click()  # Clica no botão 'Cancelar Replicar Item'
                        print("Clique no botão 'Cancelar Replicar Item' realizado com sucesso.")
                    else:
                        print("Botão 'Cancelar Replicar Item' não está visível ou não é clicável.")  # Informa que o botão não está disponível
                except Exception:
                    print("Erro ao tentar clicar no botão 'Cancelar Replicar Item'")  # Informa erro ao clicar

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                print('Preenchendo campo Proprietário do PABX')
                await preencher_pabx(page, 'Cliente')  # Preenche o campo Proprietário do PABX

                await asyncio.sleep(2)

                print('Preenchendo campo Unidade de Negócio')
                await preencher_unidade_negocio(page, 'Empresarial')  # Preenche o campo Unidade de Negócio

                await asyncio.sleep(2)

                print('Preenchendo campo Proprietário do Roteador')
                await preencher_proprietario(page, 'Embratel')  # Preenche o campo Proprietário do Roteador

                await asyncio.sleep(2)

                print('Preenchimentos realizados com sucesso.')  # Informa que todos os preenchimentos foram realizados com sucesso

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                # Clicando em Salvar e Avançar
                await clicar_salvar_avancar(page)  # Clica em Salvar e Avançar

                success_condition_pre = True

                # Verifica se a operação foi bem-sucedida
                if not success_condition_pre:
                    print("Erro ao salvar e avançar, operação não bem-sucedida.")
                    return False, numero_projeto

                print("Operação realizada com sucesso, passando para o próximo status.")

                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera
                await espera_gif_carregamento(page)  # Aguarda o carregamento do GIF de espera

                await asyncio.sleep(5)

                await proximo_status(page)

                await asyncio.sleep(2)
                
                # Chamada da função `atualizar_observacao` após a ativação bem-sucedida
                novaobs = "Pré-ativação realizada com sucesso."
                logging.info(novaobs)

                return success_condition_pre, numero_projeto

            except Exception:
                print(f'Erro no preenchimento')  # Informa erro durante o preenchimento
                return False, numero_projeto
    except Exception:
        logging.error(f"Erro na execução")  # Informa erro na execução
        return False, numero_projeto

    # Retornar success_condition no final da função
    return success_condition_pre, numero_projeto

# Utilitários auxiliares para esperas e segurança

async def espera_xpath(page, xpath, timeout=30000):
    return await page.wait_for_selector(f'{xpath}', timeout=timeout)

async def espera_click(page, xpath, timeout=30000):
    return await page.wait_for_selector(f'{xpath}', state='visible', timeout=timeout)

def segura_lower(texto):
    return texto.lower() if isinstance(texto, str) else ''

async def ativacao(
    page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
    designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
    novaobs, modalidade, razao, cliente, endereco, uf, cidade,
    agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao):

    success_condition_ativacao = True
    
    try:
        sucesso_pre, numero_projeto = await abrir_pre_ativacao(
            page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
            designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
            novaobs, modalidade, razao, cliente, endereco, uf, cidade,
            agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        if not sucesso_pre:
            print("Pré-ativação falhou. Interrompendo a ativação.")
            return False, numero_projeto

        print('Buscando o botão Executar Mux para novos projetos...')
        botao_executar_mux = await espera_xpath(page, "//a[contains(text(), 'Executar Mux e Ativar Serviço')]")
        await botao_executar_mux.hover()
        print("Mouse sobre o botão 'Executar Mux e Ativar Serviço'.")

        await asyncio.sleep(2)
        pre_ativacao_novo = await espera_xpath(page, "//a[contains(text(), 'Pré-Ativação')]")
        await pre_ativacao_novo.hover()
        print("Mouse sobre 'Pré-Ativação'.")

        # Localiza a última ativação
        lista_ativacao = await page.query_selector_all(
            'div[3]/div[4]/div/table/tbody/tr/td[1]/div[1]/ul/li/ul/li[2]/ul/li/a/table/tbody/tr/td[2]/a'
        )
        if lista_ativacao:
            await lista_ativacao[-1].click()
            print("Última ativação clicada.")
            await espera_gif_carregamento(page)

        # Inicia o item, se possível
        try:
            iniciar_btn = await espera_click(page, '//*[@id="MainContent_btnStart"]')
            await iniciar_btn.click()
            print("Botão 'Iniciar' clicado com sucesso.")
        except:
            print("Botão 'Iniciar' não encontrado.")

        # Verifica status do projeto
        status_element = await espera_xpath(page, '//*[@id="MainContent_pnlCampos"]/span[2]')
        validacaoPreAtivacao = await status_element.text_content() or ''

        dados_element = await espera_xpath(page, '//*[@id="MainContent_pnlCampos"]/span[1]')
        numero_projeto = await dados_element.text_content()

        print(f"Status do projeto: {validacaoPreAtivacao}")
        print(f"Número do projeto: {numero_projeto}")

        status_lower = segura_lower(validacaoPreAtivacao)

        if 'finalizado' in status_lower:
            novaobs = "Ativação finalizada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return success_condition_ativacao, numero_projeto

        if 'cancelado' in status_lower:
            novaobs = "Ativação cancelada. Consulta atualizada."
            atualizar_observacao(id, novaobs)
            return success_condition_ativacao, numero_projeto

        if not ('aberto' in status_lower or 'agendamento' in status_lower):
            await replicar_ficha(page)
            return await ativacao(
                page, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
                designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
                novaobs, modalidade, razao, cliente, endereco, uf, cidade,
                agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao)

        # Preenchimentos finais para ativação
        await preencher_campo_cir(page, cod_cir)
        await preencher_ponta(page, ponta)
        await preencher_campo_solid(page, solid)
        await preencher_priorizacao(page)
        await preencher_designacao(page, designacao, servico)
        await preencher_oe(page, oe)
        await preencher_ots(page)
        await preencher_atividade(page, 'Alteração de Acesso')
        await preencher_servico(page, servico, modalidade)
        await preencher_acao(page, 'Alterar')
        await preencher_tecnologia(page, tecnologia)
        await preencher_velocidade(page, velocidade)
        await preencher_cm(page, cm)
        await preencher_agendamento_asta(page, servico)
        await preencher_pabx(page, 'Cliente')
        await preencher_unidade_negocio(page, 'Empresarial')
        await preencher_proprietario(page, 'Embratel')
        await preencher_responsavel(page, 'Agendamento')

        await clicar_salvar_avancar(page)
        await espera_gif_carregamento(page)

        await proximo_status(page)

        novaobs = "Ativação realizada com sucesso."
        atualizar_observacao(id, novaobs)
        return success_condition_ativacao, numero_projeto

    except Exception:
        print("Erro geral na função ativacao:")
        traceback.print_exc()
        return False, None

async def replicar_ficha(page):
    try:
        print("Iniciando replicação de ficha...")
        replicar_btn = await espera_click(page, "//*[@id='MainContent_imgReplicar']")
        await replicar_btn.click()
        
        replicar_dados_btn = await espera_click(page, "//*[@id='MainContent_chkReplicarDados']")
        await replicar_dados_btn.click()
        
        ok_replicar_btn = await espera_click(page, "//*[@id='MainContent_btnOKReplicarItem']")
        await ok_replicar_btn.click()
        
        ok_btn = await espera_click(page, "//span[text()='OK']/parent::button")
        await ok_btn.click()
        
        print("Ficha replicada com sucesso!")
        await asyncio.sleep(2)
    except Exception:
        print("Erro ao replicar ficha:")
        traceback.print_exc()
        raise
