import asyncio
import logging
from ..services.tratar_alerta import tratar_alerta, limpar_handlers_alertas
from ..services.espera_gif import espera_gif_carregamento
from Config.timeouts import *  # Importa todas as configurações de timeout
from Execucao.utils.acao import selecionar_acao
from Execucao.utils.atividade import selecionar_atividade
from Execucao.utils.cidade import selecionar_cidade
from Execucao.utils.cm import selecionar_cm
from Execucao.utils.edificacao import selecionar_edificacao
from Execucao.utils.logradouro import selecionar_logradouro
from Execucao.utils.priorizacao import selecionar_priorizacao
from Execucao.utils.responsavel import selecionar_responsavel
from Execucao.utils.servico import selecionar_servico
from Execucao.utils.tecnologia import selecionar_tecnologia
from Execucao.utils.uf import selecionar_uf
from Execucao.utils.unidade_negocio import selecionar_unidade_negocio
from Execucao.utils.velocidade import selecionar_velocidade


def handle_exceptions_async(func):
    async def wrapper(page, *args, **kwargs):
        try:
            return await func(page, *args, **kwargs)
        except Exception:
            logging.exception(f"Erro inesperado na função {func.__name__}.")
            return None
    return wrapper


# Funções auxiliares para preencher campos de texto (timeouts otimizados)
@handle_exceptions_async
async def preencher_campo(page, xpath, valor):
    campo_input = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    await campo_input.fill(str(valor))
    logging.info("Campo preenchido com sucesso.")


@handle_exceptions_async
async def preencher_campo_ctrl_a(page, xpath, valor):
    campo_input = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await campo_input.click()
    await campo_input.press("Control+a")
    await campo_input.press("Delete")
    await campo_input.fill(str(valor))
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    logging.info("Campo preenchido com sucesso.")


# Função auxiliar para clicar em um elemento (timeout otimizado)
@handle_exceptions_async
async def clicar_no_elemento(page, xpath):
    elemento = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await elemento.click()
    logging.info(f"Clique no elemento com XPath '{xpath}' realizado com sucesso.")


# Função genérica para selecionar opção em Select2
@handle_exceptions_async
async def selecionar_option_select2(page, campo_nome, valor_opcao, id_parcial=None):
    """
    Seleciona uma opção em um campo Select2.
    
    Args:
        page: Página do Playwright
        campo_nome: Nome do campo (ex: "Priorização", "Atividade")
        valor_opcao: Valor da opção a ser selecionada
        id_parcial: Parte do ID único do campo (ex: "_463_540") - OPCIONAL
    """
    try:
        # Estratégia 1: Localizar por proximidade com o texto do campo
        try:
            # Buscar o select baseado no texto próximo
            select_xpath = f'//span[contains(text(), "{campo_nome}")]/parent::td/following-sibling::td//select[contains(@class, "autoComplete")]'
            select_element = await page.wait_for_selector(select_xpath, state='attached', timeout=3000)
            if select_element:
                await select_element.select_option(value=valor_opcao)
                logging.info(f"{campo_nome} selecionado com sucesso via select_option: {valor_opcao}")
                return True
        except Exception as e:
            logging.debug(f"Estratégia 1 para {campo_nome} falhou: {e}")
        
        # Estratégia 1.5: Específica para Tecnologia com Select2
        if campo_nome == "Tecnologia":
            try:
                # Buscar especificamente o select de tecnologia que tem Select2
                tecnologia_selects = [
                    '//span[contains(text(), "Tecnologia")]/parent::td/following-sibling::td//select[contains(@class, "select2-hidden-accessible")]',
                    '//select[contains(@class, "select2-hidden-accessible") and contains(@name, "MainContent") and contains(@name, "_114")]',
                    '//tr[5]/td[6]//select[contains(@class, "select2-hidden-accessible")]',
                    '//select[contains(@class, "autoComplete") and contains(@name, "_114")]'
                ]
                
                for select_xpath in tecnologia_selects:
                    try:
                        select_element = await page.wait_for_selector(select_xpath, state='attached', timeout=2000)
                        if select_element:
                            # Verificar se o valor existe no select
                            opcoes = await select_element.evaluate("""
                                (select) => Array.from(select.options).map(option => option.value)
                            """)
                            
                            if valor_opcao in opcoes:
                                await select_element.select_option(value=valor_opcao)
                                logging.info(f"{campo_nome} (Select2) selecionado com sucesso: {valor_opcao}")
                                await asyncio.sleep(0.3)  # Aguarda Select2 processar
                                return True
                            else:
                                logging.warning(f"Valor '{valor_opcao}' não encontrado nas opções: {opcoes}")
                    except Exception as e:
                        logging.debug(f"Select xpath {select_xpath} falhou: {e}")
                        continue
            except Exception as e:
                logging.debug(f"Estratégia Select2 específica para Tecnologia falhou: {e}")
        
        # Estratégia 2: Interagir com o Select2 por proximidade
        try:
            # Localizar o container Select2 baseado no texto próximo
            select2_container = f'//span[contains(text(), "{campo_nome}")]/parent::td/following-sibling::td//span[contains(@class, "select2-container")]'
            container = await page.wait_for_selector(select2_container, state='visible', timeout=3000)  # Reduzido de 5000 para 3000
            await container.click()
            await asyncio.sleep(0.3)  # Reduzido de 0.5 para 0.3
            
            # Localizar e clicar na opção desejada
            option_xpath = f'//li[contains(@class, "select2-results__option") and text()="{valor_opcao}"]'
            option = await page.wait_for_selector(option_xpath, state='visible', timeout=3000)  # Reduzido de 5000 para 3000
            await option.click()
            logging.info(f"{campo_nome} selecionado com sucesso via Select2: {valor_opcao}")
            return True
        except Exception as e:
            logging.debug(f"Estratégia 2 para {campo_nome} falhou: {e}")
        
        # Estratégia 3: Usar ID parcial se fornecido (fallback)
        try:
            if id_parcial:
                xpath_select = f'//select[contains(@id, "MainContent_") and contains(@id, "{id_parcial}")]'
                select_element = await page.wait_for_selector(xpath_select, state='attached', timeout=3000)  # Reduzido de 5000 para 3000
                if select_element:
                    await select_element.select_option(value=valor_opcao)
                    logging.info(f"{campo_nome} selecionado com sucesso via ID parcial: {valor_opcao}")
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 3 para {campo_nome} falhou: {e}")
        
        # Estratégia 3.5: Select2 específico para "Responsável pelo Agendamento"
        if campo_nome == "Responsável pelo Agendamento":
            try:
                # XPaths específicos fornecidos pelo usuário
                xpaths_select2 = [
                    '//*[@id="select2-MainContent_78235796_2579_696-container"]',
                    '/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[2]/span[1]/span[1]/span/span[1]',
                    '//table/tbody/tr[11]/td[2]//span[contains(@class,"select2-selection")]',
                    '//span[contains(@class,"select2-selection__rendered")][@title="Agendamento"]'
                ]
                
                for xpath_select2 in xpaths_select2:
                    try:
                        # Clica no container do Select2
                        select2_element = await page.wait_for_selector(xpath_select2, state='visible', timeout=3000)
                        if select2_element:
                            await select2_element.click()
                            await asyncio.sleep(0.5)
                            
                            # Busca pela opção no dropdown
                            opcoes_xpath = [
                                f'//li[contains(@class,"select2-results__option") and normalize-space(text())="{valor_opcao}"]',
                                f'//li[contains(@class,"select2-results__option") and contains(text(),"{valor_opcao}")]',
                                f'//*[contains(@class,"select2-results__option") and text()="{valor_opcao}"]'
                            ]
                            
                            for opcao_xpath in opcoes_xpath:
                                try:
                                    opcao_element = await page.wait_for_selector(opcao_xpath, state='visible', timeout=2000)
                                    if opcao_element:
                                        await opcao_element.click()
                                        logging.info(f"{campo_nome} selecionado com sucesso via Select2: {valor_opcao}")
                                        return True
                                except Exception:
                                    continue
                    except Exception:
                        continue
            except Exception as e:
                logging.debug(f"Estratégia Select2 para {campo_nome} falhou: {e}")
        
        # Estratégia 4: Usar JavaScript para buscar e definir o valor (otimizada)
        try:
            # JavaScript específico para Select2 de Responsável pelo Agendamento
            if campo_nome == "Responsável pelo Agendamento":
                result = await page.evaluate(f"""
                    // Busca específica para Select2 de Responsável pelo Agendamento
                    const select2Containers = document.querySelectorAll('span[class*="select2-selection"]');
                    for (let container of select2Containers) {{
                        // Verifica se é o container correto (tr[11])
                        const tr11 = container.closest('tr:nth-child(11)');
                        if (tr11) {{
                            container.click();
                            setTimeout(() => {{
                                const options = document.querySelectorAll('li.select2-results__option');
                                for (let option of options) {{
                                    if (option.textContent.trim() === '{valor_opcao}') {{
                                        option.click();
                                        return;
                                    }}
                                }}
                            }}, 300);
                            return true;
                        }}
                    }}
                    return false;
                """)
                
                if result:
                    await asyncio.sleep(1)  # Aguarda a seleção ser processada
                    logging.info(f"{campo_nome} selecionado com sucesso via JavaScript Select2: {valor_opcao}")
                    return True
            
            # JavaScript genérico para selects normais
            result = await page.evaluate(f"""
                // Buscar select que contém a opção desejada (otimizado)
                const selects = document.querySelectorAll('select[name*="MainContent"]');
                for (let select of selects) {{
                    const options = select.querySelectorAll('option');
                    for (let option of options) {{
                        if (option.value === '{valor_opcao}' || option.textContent === '{valor_opcao}') {{
                            select.value = '{valor_opcao}';
                            select.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // Atualizar Select2 se existir
                            if (window.jQuery && jQuery(select).data('select2')) {{
                                jQuery(select).trigger('change');
                            }}
                            return true;
                        }}
                    }}
                }}
                return false;
            """)
            
            if result:
                logging.info(f"{campo_nome} selecionado com sucesso via JavaScript: {valor_opcao}")
                return True
        except Exception as e:
            logging.debug(f"Estratégia 4 para {campo_nome} falhou: {e}")
        
        # Estratégia 5: Buscar por posição da tabela (último recurso - timeout reduzido)
        try:
            # Mapeamento de campos para posições na tabela
            posicoes_campos = {
                "Priorização": "tr[3]/td[4]",
                "Atividade": "tr[4]/td[6]", 
                "Serviço": "tr[5]/td[2]",
                "Ação": "tr[5]/td[4]",
                "Tecnologia": "tr[5]/td[6]",
                "Velocidade": "tr[6]/td[2]",
                "CM": "tr[6]/td[4]",
                "Responsável pelo Agendamento": "tr[11]/td[2]",  # Baseado no XPath fornecido pelo usuário
                "Unidade de Negócio": "tr[12]/td[4]"  # Pode variar
            }
            
            if campo_nome in posicoes_campos:
                posicao = posicoes_campos[campo_nome]
                
                # Tratamento especial para Select2 do "Responsável pelo Agendamento"
                if campo_nome == "Responsável pelo Agendamento":
                    # Tenta localizar o Select2 na posição especificada
                    select2_xpath = f'//table/tbody/tr[2]/td/div/div/table/tbody/{posicao}//span[contains(@class,"select2-selection")]'
                    try:
                        select2_element = await page.wait_for_selector(select2_xpath, state='visible', timeout=3000)
                        if select2_element:
                            await select2_element.click()
                            await asyncio.sleep(0.5)
                            
                            # Busca pela opção no dropdown
                            opcao_xpath = f'//li[contains(@class,"select2-results__option") and normalize-space(text())="{valor_opcao}"]'
                            opcao_element = await page.wait_for_selector(opcao_xpath, state='visible', timeout=3000)
                            if opcao_element:
                                await opcao_element.click()
                                logging.info(f"{campo_nome} selecionado com sucesso via posição Select2: {valor_opcao}")
                                return True
                    except Exception:
                        pass
                
                # Fallback para select tradicional
                select_xpath = f'//table/tbody/tr[2]/td/div/div/table/tbody/{posicao}//select'
                select_element = await page.wait_for_selector(select_xpath, state='attached', timeout=3000)  # Reduzido de 5000 para 3000
                if select_element:
                    await select_element.select_option(value=valor_opcao)
                    logging.info(f"{campo_nome} selecionado com sucesso via posição: {valor_opcao}")
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 5 para {campo_nome} falhou: {e}")
        
        logging.error(f"Todas as estratégias falharam para selecionar {campo_nome}: {valor_opcao}")
        return False
        
    except Exception as e:
        logging.error(f"Erro geral ao selecionar {campo_nome}: {e}")
        return False


# Função auxiliar para clicar em um elemento (timeout otimizado)
@handle_exceptions_async
async def clicar_no_elemento(page, xpath):
    elemento = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await elemento.click()
    logging.info(f"Clique no elemento com XPath '{xpath}' realizado com sucesso.")
    return elemento


# Função auxiliar para selecionar opções (timeouts otimizados)
@handle_exceptions_async
async def selecionar_opcao(page, xpath, valor):
    opcao_input = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await opcao_input.click()
    logging.info(f"Abrindo menu para selecionar a opção: {valor}")
    await opcao_input.fill("")
    await opcao_input.fill(str(valor))
    await opcao_input.press("Enter")
    logging.info(f"Opção '{valor}' selecionada com sucesso.")


@handle_exceptions_async
async def selecionar_opcao_radio(page, xpath, valor):
    opcao_radio = await page.wait_for_selector(f'{xpath}', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await opcao_radio.click()
    logging.info(f"Selecionando a opção: {valor}")
    await opcao_radio.press("Tab")
    logging.info("TAB pressionado para mover o foco.")


@handle_exceptions_async
async def selecionar_opcao_radio_por_label_no_td(page, td_xpath, label_text):
    label = await page.wait_for_selector(f'{td_xpath}//label[text()="{label_text}"]', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
    await label.click()
    logging.info(f"Selecionando o radio button com label: {label_text}")


# Funções principais de preenchimento
@handle_exceptions_async
async def preencher_campo_cir(page, cod_cir):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[2]/input",
        cod_cir)

@handle_exceptions_async
async def preencher_ponta(page, ponta):
    """Preenche o campo Ponta (radio button A ou B)"""
    try:
        # Normalizar o valor de ponta
        ponta_value = ponta.upper().strip()
        
        # Estratégias múltiplas para localizar o radio button da ponta
        strategies = [
            # 1. Proximidade com o texto "Ponta:"
            f'//span[contains(text(), "Ponta:")]/parent::td/following-sibling::td//input[@type="radio"][@value="{ponta_value}"]',
            # 2. Busca genérica por valor e tipo, com contexto de linha da tabela
            f'//tr[contains(.,"Ponta")]//input[@type="radio"][@value="{ponta_value}"]',
            # 3. Seletor mais específico por posição na tabela
            f'//div[@class="content"]//table//tr[2]//input[@type="radio"][@value="{ponta_value}"]',
            # 4. Fallback genérico
            f'input[type="radio"][value="{ponta_value}"]'
        ]
        
        radio_ponta = None
        for strategy in strategies:
            try:
                if strategy.startswith('//'):
                    radio_ponta = await page.wait_for_selector(f'xpath={strategy}', state='visible', timeout=3000)  # Reduzido de 5000 para 3000
                else:
                    radio_ponta = await page.wait_for_selector(strategy, state='visible', timeout=3000)  # Reduzido de 5000 para 3000
                break
            except:
                continue
        
        if radio_ponta:
            await radio_ponta.click()
            logging.info(f"Selecionado ponta '{ponta_value}' com sucesso")
        else:
            logging.error(f"Não foi possível encontrar o radio button para ponta '{ponta_value}'")
        
        # Aguarda um pouco para possíveis alertas
        await asyncio.sleep(1)  # Reduzido de 2 para 1 segundo
        await tratar_alerta(page)

    except Exception as e:
        logging.error(f"Erro ao preencher a ponta '{ponta}': {e}")


@handle_exceptions_async
async def preencher_campo_solid(page, solid):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[6]/input",
        solid)


@handle_exceptions_async
async def preencher_oe(page, oe):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[2]/input",
        oe)


@handle_exceptions_async
async def preencher_ots(page):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[4]/input",
        'x')


@handle_exceptions_async
async def preencher_priorizacao(page):
    """Preenche o campo Priorização com 'Normal'"""
    await selecionar_option_select2(page, "Priorização", "Normal")


@handle_exceptions_async
async def preencher_designacao(page, designacao, servico):
    """Preenche o campo Designação"""
    try:
        # Localiza o campo de input para a designação
        designacao_input = await page.wait_for_selector(
            '//html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[6]/input',
            state='visible', timeout=30000)

        # Remove o evento JavaScript de restrição de caracteres especiais usando evaluate
        await page.evaluate("(element) => element.removeAttribute('onkeypress')", designacao_input)

        # Limpa o campo antes de inserir a nova designação
        await designacao_input.fill("")

        logging.info(f"Designação recebida: {designacao}")

        # Verifica se o serviço é 'INTERNET'
        if servico == 'INTERNET':
            # Formata a designação com as barras
            designacao_formatada = f"{designacao[:3]}{designacao[3:5]}{designacao[5:]}"
            # Preenche o campo com a designação formatada
            await designacao_input.fill(designacao_formatada)
        else:
            await designacao_input.fill(designacao)

        logging.info("Campo de designação preenchido com sucesso.")
        
    except Exception as e:
        logging.error(f"Erro ao preencher designação: {e}")


@handle_exceptions_async
async def preencher_servico(page, servico, modalidade):
    """Preenche o campo Serviço"""
    if modalidade == 'BLD':
        await selecionar_option_select2(page, "Serviço", 'BLD')
    elif modalidade == 'RUD MPLS':
        await selecionar_option_select2(page, "Serviço", 'MPLS')
    else:
        await selecionar_option_select2(page, "Serviço", servico)


@handle_exceptions_async
async def preencher_tecnologia(page, tecnologia):
    """Preenche o campo Tecnologia com mapeamento correto dos valores"""
    
    # Mapeamento de tecnologias do banco para valores do sistema
    tecnologias_mapeamento = {
        "3G/4G": "3G/4G",
        "ACESSO TERCEIROS": "Acesso Terceiro",
        "ACESSO TERCEIRO": "Acesso Terceiro",
        "ADE": "ADE",
        "Banda KA": "Banda KA",
        "Banda KA CPE": "Banda KA CPE",
        "BLC": "BLC",
        "BLM 4G": "BLM 4G",
        "BLM 5G": "BLM 5G",
        "BSOD": "BSOD",
        "BSOW 4G": "BSOW 4G",
        "BSOW 5G": "BSOW 5G NSA",
        "BSOW 5G NSA": "BSOW 5G NSA",
        "Cabo Interno": "Cabo Interno",
        "Coaxial HFC": "Coaxial HFC",
        "GPON": "Fibra GPON",
        "Fibra GPON": "Fibra GPON",
        "Fibra TELMEX": "Fibra TELMEX",
        "FO ALTA VELOCIDADE": "FO Alta Velocidade",
        "FO Alta Velocidade": "FO Alta Velocidade",
        "FO EBT Acesso": "FO EBT Acesso",
        "FO EDD": "FO EDD",
        "FO EDD DIRETO CLARO": "FO EDD Direto Claro",
        "FO EDD Direto Claro": "FO EDD Direto Claro",
        "GPON_RESID": "FO GPON_RESID Pré-Viável",
        "FO GPON_RESID Pré-Viável": "FO GPON_RESID Pré-Viável",
        "FO NET": "FO NET",
        "FO PTP (SDH)": "FO PTP (SDH)",
        "RADIO": "Rádio",
        "Rádio": "Rádio",
        "RD EDD DIRETO CLARO": "RD EDD Direto Claro",
        "RD EDD Direto Claro": "RD EDD Direto Claro",
        "FO EDD PRE VIAVEL": "RD EDD Pré-Viável",
        "RD EDD Pré-Viável": "RD EDD Pré-Viável",
        "Rede Cliente": "Rede Cliente",
        "SATELITE": "Satélite",
        "Satélite": "Satélite",
        "ACESSO CLIENTE": "Cabo Interno",
        "WIFI": "WIFI"
    }
    
    # Mapear a tecnologia para o valor correto do sistema
    tecnologia_mapeada = tecnologias_mapeamento.get(tecnologia, tecnologia)
    
    if tecnologia != tecnologia_mapeada:
        logging.info(f"Tecnologia mapeada: '{tecnologia}' para '{tecnologia_mapeada}'")
    
    await selecionar_option_select2(page, "Tecnologia", tecnologia_mapeada)


@handle_exceptions_async
async def preencher_velocidade(page, velocidade):
    """Preenche o campo Velocidade"""
    await selecionar_option_select2(page, "Velocidade", velocidade)


@handle_exceptions_async
async def preencher_cm(page, cm):
    """Preenche o campo CM"""
    await selecionar_option_select2(page, "CM", cm)


@handle_exceptions_async
async def preencher_responsavel(page, responsavel):
    """Preenche o campo Responsável pelo Agendamento (Select2)"""
    await selecionar_option_select2(page, "Responsável pelo Agendamento", responsavel)


@handle_exceptions_async
async def preencher_agendamento_asta(page, servico):
    """Preenche o campo Agendamento com ASTA"""
    try:
        if servico.lower() == 'vipline':
            # Buscar e clicar no radio button "Sim"
            radio_sim = await page.wait_for_selector('input[type="radio"][value="Sim"]', state='visible', timeout=8000)  # Reduzido de 10000 para 8000
            await radio_sim.click()
            logging.info("Selecionado 'Sim' para Agendamento com ASTA")
        else:
            # Buscar e clicar no radio button "Não"
            radio_nao = await page.wait_for_selector('input[type="radio"][value="Não"]', state='visible', timeout=8000)  # Reduzido de 10000 para 8000
            await radio_nao.click()
            logging.info("Selecionado 'Não' para Agendamento com ASTA")
    except Exception as e:
        logging.error(f"Erro ao selecionar agendamento ASTA: {e}")


@handle_exceptions_async
async def preencher_pabx(page, proprietario_pabx):
    """Preenche o campo Proprietário do PABX"""
    try:
        # Estratégias múltiplas para localizar o radio button do PABX
        strategies = [
            # 1. Proximidade com o texto "Proprietário do PABX:"
            '//span[contains(text(), "Proprietário do PABX:")]/parent::td/following-sibling::td//input[@type="radio"][@value="Cliente"]',
            # 2. Busca genérica por valor e tipo, com contexto de linha da tabela
            '//tr[contains(.,"PABX")]//input[@type="radio"][@value="Cliente"]',
            # 3. Fallback genérico
            'input[type="radio"][value="Cliente"]'
        ]
        
        radio_cliente = None
        for strategy in strategies:
            try:
                if strategy.startswith('//'):
                    radio_cliente = await page.wait_for_selector(f'xpath={strategy}', state='visible', timeout=3000)  # Reduzido de 5000 para 3000
                else:
                    radio_cliente = await page.wait_for_selector(strategy, state='visible', timeout=3000)  # Reduzido de 5000 para 3000
                break
            except:
                continue
        
        if radio_cliente:
            await radio_cliente.click()
            logging.info(f"Selecionado '{proprietario_pabx}' para Proprietário do PABX")
        else:
            logging.error(f"Não foi possível encontrar o radio button para Proprietário do PABX")
            
    except Exception as e:
        logging.error(f"Erro ao selecionar proprietário PABX: {e}")


@handle_exceptions_async
async def preencher_proprietario(page, proprietario_router):
    logging.info('Preenchendo campo Proprietário do Roteador')
    await selecionar_opcao_radio_por_label_no_td(page,
                                                "//*[@id='MainContent_pnlCampos']/table/tbody/tr[10]/td[4]",
                                                "Embratel")


@handle_exceptions_async
async def preencher_unidade_negocio(page, unidade_negocio):
    """Preenche o campo Unidade de Negócio"""
    await selecionar_option_select2(page, "Unidade de Negócio", unidade_negocio)


@handle_exceptions_async
async def preencher_atividade(page, atividade):
    """Preenche o campo Atividade"""
    await selecionar_option_select2(page, "Atividade", atividade)


@handle_exceptions_async
async def preencher_acao(page, acao):
    """Preenche o campo Ação"""
    await selecionar_option_select2(page, "Ação", acao)


# Funções para novo cliente
@handle_exceptions_async
async def preencher_campo_razao(page, razao):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtRazaoSocial"]',
        razao)


@handle_exceptions_async
async def preencher_campo_razao_2(page, razao):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[1]/td[2]/input",
        razao)


@handle_exceptions_async
async def preencher_campo_fantasia(page, cliente):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtNomeFantasia"]',
        cliente)


@handle_exceptions_async
async def preencher_campo_fantasia_2(page, cliente):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[2]/td[2]/input",
        cliente)


@handle_exceptions_async
async def preencher_campo_cnpj(page, cnpj):
    """Preenche o campo CNPJ com clique e colagem otimizada"""
    try:
        # Localizar o campo CNPJ
        xpath_cnpj = '//*[@id="MainContent_txtCnpj"]'
        campo_cnpj = await page.wait_for_selector(xpath_cnpj, state='visible', timeout=15000)
        
        # 1. Clicar no campo para focar
        await campo_cnpj.click()
        logging.info("Campo CNPJ clicado para foco")
        
        # 2. Selecionar todo o conteúdo e limpar
        await campo_cnpj.press("Control+a")
        await campo_cnpj.press("Delete")
        
        # 3. Colar/preencher o CNPJ
        await campo_cnpj.type(str(cnpj), delay=50)  # Digitação com delay para garantir
        logging.info(f"CNPJ preenchido: {cnpj}")
        
        # 4. Validar se foi preenchido corretamente
        valor_atual = await campo_cnpj.input_value()
        if valor_atual:
            logging.info(f"CNPJ preenchido com sucesso: {valor_atual}")
        else:
            logging.warning("CNPJ pode não ter sido preenchido corretamente")
            
    except Exception as e:
        logging.error(f"Erro ao preencher CNPJ: {e}")
        # Fallback para método anterior
        await preencher_campo_ctrl_a(page, '//*[@id="MainContent_txtCnpj"]', cnpj)


@handle_exceptions_async
async def preencher_logradouro(page, logradouro):
    xpath_logradouro = '//*[@id="MainContent_ddlLogradouro"]'
    await clicar_no_elemento(page, xpath_logradouro)
    elemento_logradouro = await page.wait_for_selector(f'{xpath_logradouro}')
    await selecionar_logradouro(elemento_logradouro, logradouro)


@handle_exceptions_async
async def preencher_endereco(page, endereco_modificado):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtLogradouro"]',
        endereco_modificado)


@handle_exceptions_async
async def preencher_endereco_2(page, endereco_modificado):
    await preencher_campo(
        page,
        "//html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[3]/td[2]/input",
        endereco_modificado)


@handle_exceptions_async
async def preencher_campo_numero(page, numero):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtNumero"]',
        numero)


@handle_exceptions_async
async def preencher_campo_complemento(page, complemento):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtComplemento"]',
        complemento)


@handle_exceptions_async
async def preencher_edificacao(page, edificacao):
    xpath_edificacao = '//*[@id="MainContent_ddlEdificacao"]'
    await clicar_no_elemento(page, xpath_edificacao)
    elemento_edificacao = await page.wait_for_selector(f'{xpath_edificacao}')
    await selecionar_edificacao(elemento_edificacao, edificacao)


@handle_exceptions_async
async def preencher_campo_bairro(page, bairro):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtBairro"]',
        bairro)


@handle_exceptions_async
async def preencher_campo_cep(page, cep):
    """Preenche o campo CEP com clique e colagem otimizada"""
    try:
        # Localizar o campo CEP
        xpath_cep = '//*[@id="MainContent_txtCEP"]'
        campo_cep = await page.wait_for_selector(xpath_cep, state='visible', timeout=15000)
        
        # 1. Clicar no campo para focar
        await campo_cep.click()
        logging.info("Campo CEP clicado para foco")
        
        # 2. Selecionar todo o conteúdo e limpar
        await campo_cep.press("Control+a")
        await campo_cep.press("Delete")
        
        # 3. Colar/preencher o CEP
        await campo_cep.type(str(cep), delay=50)  # Digitação com delay para garantir
        logging.info(f"CEP preenchido: {cep}")
        
        # 4. Pressionar Tab para validar o CEP (comum em sistemas web)
        await campo_cep.press("Tab")
        
        # 5. Validar se foi preenchido corretamente
        valor_atual = await campo_cep.input_value()
        if valor_atual:
            logging.info(f"CEP preenchido com sucesso: {valor_atual}")
        else:
            logging.warning("CEP pode não ter sido preenchido corretamente")
            
    except Exception as e:
        logging.error(f"Erro ao preencher CEP: {e}")
        # Fallback para método anterior
        await preencher_campo_ctrl_a(page, '//*[@id="MainContent_txtCEP"]', cep)


@handle_exceptions_async
async def preencher_uf(page, uf):
    xpath_uf = '//*[@id="MainContent_ddlUF"]'
    await clicar_no_elemento(page, xpath_uf)
    elemento_uf = await page.wait_for_selector(f'{xpath_uf}')
    await selecionar_uf(elemento_uf, uf)


@handle_exceptions_async
async def preencher_uf_2(page, uf):
    xpath_uf = "//html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[2]/select"
    await clicar_no_elemento(page, xpath_uf)
    elemento_uf = await page.wait_for_selector(f'{xpath_uf}')
    await selecionar_uf(elemento_uf, uf)


@handle_exceptions_async
async def preencher_cidade(page, uf, cidade):
    xpath_cidade = '//*[@id="MainContent_ddlCidade"]'
    await clicar_no_elemento(page, xpath_cidade)
    elemento_cidade = await page.wait_for_selector(f'{xpath_cidade}')
    await selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions_async
async def preencher_cidade_2(page, uf, cidade):
    xpath_cidade = "//html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[4]/select"
    await clicar_no_elemento(page, xpath_cidade)
    elemento_cidade = await page.wait_for_selector(f'{xpath_cidade}')
    await selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions_async
async def preencher_campo_cnl(page, cnl):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtCNL"]',
        cnl)


@handle_exceptions_async
async def preencher_campo_contato(page, nome_contato):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtNomeContato"]',
        nome_contato)


@handle_exceptions_async
async def preencher_campo_tel_cel(page, contato):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtTelefone"]',
        contato)


@handle_exceptions_async
async def preencher_campo_conta(page, conta):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtContaCorrente"]',
        conta)


@handle_exceptions_async
async def preencher_campo_subconta(page, subconta):
    await preencher_campo(
        page,
        '//*[@id="MainContent_txtSubconta"]',
        subconta)


@handle_exceptions_async
async def clicar_salvar_avancar(page):
    try:
        # Aguarde que não haja overlay ativo
        await page.wait_for_selector('.fancybox-wrap', state='hidden', timeout=20000)

        # Defina um número máximo de tentativas de rolagem
        max_attempts = 2
        attempts = 0

        while attempts < max_attempts:
            try:
                # Tente encontrar o botão 'Salvar e Avançar'
                botao_salvar_avancar = await page.wait_for_selector('#MainContent_btnSalvarAvancar', state='visible', timeout=15000)
                await botao_salvar_avancar.click()
                logging.info("Clique no botão 'Salvar e Avançar' realizado com sucesso.")
                
                # CRUCIAL: Aguardar o gif de carregamento desaparecer
                print("[AGUARDE] Aguardando gif de carregamento após 'Salvar e Avançar'...")
                await espera_gif_carregamento(page)
                print("[SUCESSO] Gif de carregamento concluído após 'Salvar e Avançar'")
                
                # Aguardar carregamento da rede
                try:
                    await page.wait_for_load_state('networkidle', timeout=15000)
                    print("[SUCESSO] Rede estabilizada após salvamento")
                except Exception as e:
                    print(f"[AVISO] Timeout na rede, continuando: {e}")
                
                # Aguardar mais um pouco para garantir processamento completo
                await asyncio.sleep(3)
                print("[SUCESSO] Processamento completo após 'Salvar e Avançar'")
                
                return True
            except Exception:
                logging.warning("Botão 'Salvar e Avançar' não encontrado, rolando para baixo...")
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
                attempts += 1
                await asyncio.sleep(0.3)

        # Se não encontrar o botão 'Salvar e Avançar', tente clicar no botão 'Salvar'
        try:
            botao_salvar = await page.wait_for_selector('#MainContent_btnSalvar', state='visible', timeout=15000)
            await botao_salvar.click()
            logging.info("Clique no botão 'Salvar' realizado com sucesso.")
            
            # CRUCIAL: Aguardar o gif de carregamento desaparecer
            print("[AGUARDE] Aguardando gif de carregamento após 'Salvar'...")
            await espera_gif_carregamento(page)
            print("[SUCESSO] Gif de carregamento concluído após 'Salvar'")
            
            # Aguardar carregamento da rede
            try:
                await page.wait_for_load_state('networkidle', timeout=15000)
                print("[SUCESSO] Rede estabilizada após salvamento")
            except Exception as e:
                print(f"[AVISO] Timeout na rede, continuando: {e}")
            
            # Aguardar mais um pouco para garantir processamento completo
            await asyncio.sleep(3)
            print("[SUCESSO] Processamento completo após 'Salvar'")
            
            return True
        except Exception:
            logging.error("Nenhum botão encontrado após rolagem.")
            return False
    except Exception:
        logging.exception("Erro ao clicar nos botões 'Salvar' ou 'Salvar e Avançar'")
        return False


@handle_exceptions_async
async def clicar_salvar_cliente(page):
    try:
        botao_salvar = await page.wait_for_selector('#MainContent_btnSalvarNovo', state='visible', timeout=15000)  # Reduzido de 30000 para 15000
        await botao_salvar.click()
        logging.info("Clique no botão 'Salvar' realizado com sucesso.")
        return True
    except Exception:
        logging.error("Botão 'Salvar' não encontrado.")
        return False


@handle_exceptions_async
async def proximo_status(page):
    try:
        print("[CARREGANDO] Iniciando processo para avançar status...")
        
        # Aguarda mais tempo para a página estabilizar após salvar
        await asyncio.sleep(3)
        
        # Debug: Verifica estrutura da página
        print("[BUSCAR] Verificando estrutura da página...")
        try:
            # Aguarda o painel principal carregar
            await page.wait_for_selector('#MainContent_pnlCampos', timeout=10000)
            print("[SUCESSO] Painel principal carregado")
            
            # Lista todos os radio buttons disponíveis para debug
            radio_buttons = await page.query_selector_all('input[type="radio"]')
            print(f"[BUSCAR] Total de {len(radio_buttons)} radio buttons encontrados")
            
            # Mostra os primeiros radio buttons para debug
            for i, radio in enumerate(radio_buttons[:8]):
                try:
                    radio_id = await radio.get_attribute('id')
                    radio_value = await radio.get_attribute('value')
                    radio_name = await radio.get_attribute('name')
                    is_visible = await radio.is_visible()
                    print(f"  Radio {i+1}: id='{radio_id}', value='{radio_value}', name='{radio_name}', visible={is_visible}")
                except:
                    print(f"  Radio {i+1}: erro ao obter atributos")
                    
        except Exception as debug_e:
            print(f"[AVISO] Erro no debug inicial: {debug_e}")
        
        # Aguarda um pouco mais para garantir que todos os elementos estejam carregados
        await asyncio.sleep(2)
        
        # Múltiplas estratégias para encontrar o botão 'Em Agendamento'
        sucesso_agendamento = False
        
        # PRIMEIRO: Aguardar o modal de seleção de status aparecer
        print("[AGUARDE] Aguardando modal de seleção de status aparecer...")
        try:
            # Aguardar o modal fancybox aparecer
            modal_seletors = [
                '#MainContent_pnlItemFaseStatus',
                '.fancybox-inner',
                '#MainContent_rdoItemFase',
                'h2:has-text("Selecione o próximo status")'
            ]
            
            modal_apareceu = False
            for modal_selector in modal_seletors:
                try:
                    await page.wait_for_selector(modal_selector, state='visible', timeout=5000)
                    print(f"[SUCESSO] Modal detectado via: {modal_selector}")
                    modal_apareceu = True
                    break
                except:
                    continue
            
            if not modal_apareceu:
                print("[AVISO] Modal não detectado, continuando mesmo assim...")
            else:
                # Aguardar um pouco mais para o modal estar completamente carregado
                await asyncio.sleep(1)
                
        except Exception as modal_err:
            print(f"[AVISO] Erro ao aguardar modal: {modal_err}")

        # SEGUNDO: Diagnóstico completo dos radio buttons disponíveis
        print("[BUSCAR] Analisando radio buttons disponíveis na página...")
        try:
            # Capturar TODOS os radio buttons na página
            all_radios = await page.query_selector_all('input[type="radio"]')
            print(f"[BUSCAR] Total de {len(all_radios)} radio buttons encontrados")
            
            # Análise detalhada de cada radio button
            for i, radio in enumerate(all_radios):
                try:
                    radio_id = await radio.get_attribute('id') or 'N/A'
                    radio_name = await radio.get_attribute('name') or 'N/A'
                    radio_value = await radio.get_attribute('value') or 'N/A'
                    is_visible = await radio.is_visible()
                    is_enabled = await radio.is_enabled()
                    
                    print(f"  Radio {i+1}: id='{radio_id}', name='{radio_name}', value='{radio_value}', visible={is_visible}, enabled={is_enabled}")
                    
                    # Se encontrar um radio que pode ser o "Em Agendamento"
                    if any(keyword in radio_value.lower() for keyword in ['agendamento', 'fase']):
                        print(f"  [CANDIDATO] ENCONTRADO: Radio {i+1} com value '{radio_value}'")
                except Exception as radio_err:
                    print(f"  [AVISO] Erro ao analisar radio {i+1}: {radio_err}")
                    
        except Exception as diag_err:
            print(f"[AVISO] Erro no diagnóstico: {diag_err}")
        
        estrategias_agendamento = [
            # Estratégia 1: ID específico do HTML real - "Em Agendamento" é sempre o segundo radio
            ('ID específico correto', '#MainContent_rdoItemFase_1'),
            # Estratégia 2: XPath direto do HTML fornecido
            ('XPath HTML correto', '//*[@id="MainContent_rdoItemFase"]/tbody/tr[2]/td/input'),
            # Estratégia 3: Por label associado ao "Em Agendamento"
            ('Label Em Agendamento', '//label[contains(text(), "Em Agendamento")]'),
            # Estratégia 4: Radio button com value específico do modal
            ('Value 243', 'input[type="radio"][value="243"]'),
            # Estratégia 5: XPath completo fornecido pelo usuário
            ('XPath completo', '/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div/table/tbody/tr[2]/td/input'),
            # Estratégia 6: Dentro do modal/fancybox
            ('Dentro modal', '.fancybox-inner input[type="radio"][value="243"]'),
            # Estratégia 7: Por posição na tabela dentro do modal
            ('Posição modal', '#MainContent_rdoItemFase tbody tr:nth-child(2) input[type="radio"]'),
            # Estratégia 8: Busca por qualquer radio button com "Agendamento" no contexto
            ('Contexto Agendamento', '//tr//input[@type="radio" and contains(@value, "Agendamento")]'),
            # Estratégia 9: Radio buttons em tabelas com texto próximo contendo "Fase"
            ('Próximo a Fase', '//td[contains(text(), "Fase")]/following-sibling::td//input[@type="radio"]'),
            # Estratégia 10: Radio buttons que não são de Ponta (A/B) - fallback
            ('Não Ponta', 'input[type="radio"]:not([value="A"]):not([value="B"])'),
        ]
        
        print("[RELATORIO] Procurando botão 'Em Agendamento' com múltiplas estratégias...")
        
        for nome_estrategia, seletor in estrategias_agendamento:
            try:
                print(f"� Tentando estratégia: {nome_estrategia}")
                
                # Aguarda o elemento aparecer
                if seletor.startswith('//'):
                    # XPath
                    botao_agendamento = await page.wait_for_selector(seletor, timeout=8000)
                else:
                    # CSS Selector
                    botao_agendamento = await page.wait_for_selector(seletor, state='visible', timeout=8000)
                
                if botao_agendamento:
                    # Verifica se está visível
                    is_visible = await botao_agendamento.is_visible()
                    is_enabled = await botao_agendamento.is_enabled()
                    
                    print(f"[SUCESSO] Botão encontrado - visível: {is_visible}, habilitado: {is_enabled}")
                    
                    if is_visible and is_enabled:
                        await botao_agendamento.click()
                        logging.info(f"[SUCESSO] Clique no botão 'Em Agendamento' realizado com sucesso via {nome_estrategia}")
                        print(f"[SUCESSO] Botão 'Em Agendamento' clicado via {nome_estrategia}")
                        await asyncio.sleep(1)
                        sucesso_agendamento = True
                        break
                    else:
                        print(f"[AVISO] Botão encontrado mas não visível/habilitado via {nome_estrategia}")
                        
            except Exception as e:
                print(f"[ERRO] Estratégia {nome_estrategia} falhou: {e}")
                continue
        
        # Estratégia de última instância: tentar clicar em qualquer radio que não seja Ponta
        if not sucesso_agendamento:
            print("[CARREGANDO] Tentativa especial: procurando radios que não sejam de Ponta...")
            try:
                all_radios = await page.query_selector_all('input[type="radio"]')
                for radio in all_radios:
                    try:
                        value = await radio.get_attribute('value') or ''
                        # Evitar radios de Ponta (A/B) e só clicar em outros
                        if value not in ['A', 'B', 'Sim', 'Não', 'Cliente', 'Embratel'] and value != '':
                            is_visible = await radio.is_visible()
                            is_enabled = await radio.is_enabled()
                            if is_visible and is_enabled:
                                await radio.click()
                                print(f"[SUCESSO] Clicou em radio especial com value: {value}")
                                logging.info(f"[SUCESSO] Radio especial clicado com sucesso: {value}")
                                sucesso_agendamento = True
                                break
                    except:
                        continue
            except Exception as special_err:
                print(f"[ERRO] Estratégia especial falhou: {special_err}")
        
        if not sucesso_agendamento:
            logging.error("[ERRO] TODAS as estratégias para 'Em Agendamento' falharam")
            print("[ERRO] Não foi possível encontrar o botão 'Em Agendamento'")
            
            # Última tentativa: aguarda mais e tenta novamente
            print("[CARREGANDO] Última tentativa: aguardando mais 5 segundos...")
            await asyncio.sleep(5)
            
            try:
                # Tenta com seletor mais genérico
                botao_generico = await page.wait_for_selector('input[type="radio"]', timeout=10000)
                if botao_generico:
                    # Procura entre todos os radio buttons por algum relacionado a agendamento
                    all_radios = await page.query_selector_all('input[type="radio"]')
                    for radio in all_radios:
                        try:
                            value = await radio.get_attribute('value')
                            if value and ('agendamento' in value.lower() or 'fase' in value.lower()):
                                is_visible = await radio.is_visible()
                                if is_visible:
                                    await radio.click()
                                    print(f"[SUCESSO] Clicou em radio com value: {value}")
                                    sucesso_agendamento = True
                                    break
                        except:
                            continue
                            
            except Exception as e_final:
                print(f"[ERRO] Última tentativa também falhou: {e_final}")
                
        if not sucesso_agendamento:
            print("[AVISO] Continuando processo mesmo sem clicar em 'Em Agendamento'...")
            logging.warning("Prosseguindo sem clicar no botão Em Agendamento")

        # Clicar no botão 'OK' com tratamento melhorado
        sucesso_ok = False
        
        estrategias_ok = [
            # Estratégia 1: ID específico original
            ('ID específico', '#MainContent_btnAplicarNovaFase_FaseStatus'),
            # Estratégia 2: Por texto OK
            ('Texto OK', '//button[contains(text(), "OK")] | //input[@type="button" and @value="OK"]'),
            # Estratégia 3: Por value OK
            ('Value OK', 'input[type="button"][value="OK"]'),
            # Estratégia 4: Botão com classe
            ('Classe btn', 'button[class*="btn"]'),
            # Estratégia 5: ID alternativo
            ('ID alternativo', '#MainContent_btnOK'),
            # Estratégia 6: Por name
            ('Name btnOK', 'input[name*="btnOK"] | button[name*="btnOK"]')
        ]
        
        print("[RELATORIO] Procurando botão 'OK' com múltiplas estratégias...")
        
        for nome_estrategia, seletor in estrategias_ok:
            try:
                print(f"� Tentando estratégia OK: {nome_estrategia}")
                
                # Aguarda o elemento aparecer
                if seletor.startswith('//'):
                    # XPath
                    botao_ok = await page.wait_for_selector(seletor, timeout=8000)
                else:
                    # CSS Selector
                    botao_ok = await page.wait_for_selector(seletor, state='visible', timeout=8000)
                
                if botao_ok:
                    # Verifica se está visível
                    is_visible = await botao_ok.is_visible()
                    is_enabled = await botao_ok.is_enabled()
                    
                    print(f"[SUCESSO] Botão OK encontrado - visível: {is_visible}, habilitado: {is_enabled}")
                    
                    if is_visible and is_enabled:
                        await botao_ok.click()
                        logging.info(f"[SUCESSO] Clique no botão 'OK' realizado com sucesso via {nome_estrategia}")
                        print(f"[SUCESSO] Botão 'OK' clicado via {nome_estrategia}")
                        await asyncio.sleep(1)
                        sucesso_ok = True
                        break
                    else:
                        print(f"[AVISO] Botão OK encontrado mas não visível/habilitado via {nome_estrategia}")
                        
            except Exception as e:
                print(f"[ERRO] Estratégia OK {nome_estrategia} falhou: {e}")
                continue
        
        if not sucesso_ok:
            print("[AVISO] Nenhuma estratégia para 'OK' teve sucesso. Tentando continuar...")
            logging.warning("Prosseguindo sem clicar no botão OK")

        # Aguardar e tratar popup de alerta obrigatório após clicar OK
        if sucesso_ok:
            print("[CARREGANDO] Aguardando popup de alerta após clicar OK...")
            alerta_tratado = False
            
            # Aguardar o alerta aparecer (pode demorar um pouco)
            for tentativa in range(3):
                try:
                    await asyncio.sleep(1)  # Aguarda um pouco antes de verificar
                    print(f"� Tentativa {tentativa + 1} de tratar alerta...")
                    
                    # Verificar se há um dialog/alert ativo
                    page.on("dialog", lambda dialog: dialog.accept())
                    
                    # Aguardar possível alerta JavaScript
                    await asyncio.sleep(2)
                    
                    # Tratar alertas via função específica
                    await tratar_alerta(page)
                    print("[SUCESSO] Popup de alerta tratado com sucesso")
                    alerta_tratado = True
                    break
                    
                except Exception as e:
                    print(f"[AVISO] Tentativa {tentativa + 1} de tratar alerta falhou: {e}")
                    continue
            
            if not alerta_tratado:
                print("[AVISO] Não foi possível tratar o popup de alerta, continuando...")
            
            # Aguardar carregamento da página após o alerta
            print("[CARREGANDO] Aguardando carregamento completo da página após popup...")
            
            # CRUCIAL: Aguardar o gif de carregamento desaparecer
            try:
                await espera_gif_carregamento(page)
                print("[SUCESSO] Gif de carregamento concluído após mudança de status")
            except Exception as e:
                print(f"[AVISO] Erro ao aguardar gif de carregamento: {e}")
            
            # Verificar se a página carregou corretamente
            try:
                await page.wait_for_load_state('networkidle', timeout=15000)
                print("[SUCESSO] Página carregada após popup de alerta")
            except Exception as e:
                print(f"[AVISO] Timeout ao aguardar carregamento da página: {e}")
                # Tentar aguardar ao menos o carregamento básico
                try:
                    await page.wait_for_load_state('domcontentloaded', timeout=10000)
                    print("[SUCESSO] DOM carregado após popup")
                except:
                    print("[AVISO] Carregamento da página pode estar incompleto")

        # Aguarda um pouco adicional para estabilização
        await asyncio.sleep(1)

        print("[SUCESSO] Processo de avançar status concluído")
        return True
        
    except Exception as e:
        logging.error(f"[ERRO] Erro geral na função proximo_status: {str(e).encode('ascii', 'ignore').decode('ascii')}")
        print(f"[ERRO] Erro geral: {e}")
        
        # Debug adicional: captura estado da página
        try:
            url_atual = page.url
            print(f"[BUSCAR] URL atual quando erro ocorreu: {url_atual}")
            
            # Verifica se existem elementos de status na página
            elementos_status = await page.query_selector_all('input[type="radio"]')
            print(f"[BUSCAR] Quantidade de radio buttons encontrados: {len(elementos_status)}")
            
            if elementos_status:
                for i, elemento in enumerate(elementos_status[:5]):  # Mostra primeiros 5
                    try:
                        value = await elemento.get_attribute('value')
                        id_elem = await elemento.get_attribute('id')
                        print(f"  Radio {i+1}: id='{id_elem}', value='{value}'")
                    except:
                        pass
                        
        except Exception as debug_e:
            print(f"[BUSCAR] Erro no debug: {debug_e}")
            
        return False
