"""
SISTEMA SUPER ROBUSTO PARA DROPDOWN "UNIDADE DE NEGÓCIO: EMPRESARIAL"
Resolve falhas de seleção com estratégias múltiplas específicas para Select2
"""
import asyncio
import logging

async def verificar_status_em_agendamento(page):
    """
    Verifica se o projeto está com status "Em Agendamento"
    Quando está "Em Agendamento", o campo Unidade de Negócio fica bloqueado
    
    Returns:
        bool: True se status é "Em Agendamento"
    """
    try:
        # Estratégia 1: Verificar na interface se há indicação de "Em Agendamento"
        indicadores_agendamento = [
            '//span[contains(text(), "Em Agendamento")]',
            '//*[contains(text(), "Em Agendamento")]',
            '//td[contains(text(), "Em Agendamento")]',
            '//*[@class="status" and contains(text(), "Em Agendamento")]'
        ]
        
        for indicador in indicadores_agendamento:
            try:
                elemento = await page.query_selector(indicador)
                if elemento and await elemento.is_visible():
                    texto = await elemento.text_content()
                    if "Em Agendamento" in texto:
                        logging.info(f"📋 Status 'Em Agendamento' confirmado via elemento: {texto}")
                        return True
            except:
                continue
        
        # Estratégia 2: Verificar se o campo Unidade de Negócio está desabilitado
        campos_unidade_negocio = [
            '//span[contains(text(), "Unidade de Negócio")]/parent::td/following-sibling::td//select',
            '//select[contains(@name, "UnidadeNegocio")]',
            '//input[contains(@name, "UnidadeNegocio")]'
        ]
        
        for campo in campos_unidade_negocio:
            try:
                elemento = await page.query_selector(campo)
                if elemento:
                    is_disabled = await elemento.is_disabled()
                    if is_disabled:
                        logging.info("📋 Campo Unidade de Negócio está DESABILITADO - indicativo de 'Em Agendamento'")
                        return True
            except:
                continue
        
        # Estratégia 3: JavaScript para verificar status na página
        try:
            resultado = await page.evaluate("""
                () => {
                    // Buscar por qualquer texto que indique "Em Agendamento"
                    const textos = document.body.innerText.toLowerCase();
                    if (textos.includes('em agendamento')) {
                        return true;
                    }
                    
                    // Verificar se há campos desabilitados relacionados a Unidade de Negócio
                    const selects = document.querySelectorAll('select');
                    for (let select of selects) {
                        if (select.disabled && (
                            select.name.includes('UnidadeNegocio') || 
                            select.name.includes('Unidade')
                        )) {
                            return true;
                        }
                    }
                    
                    return false;
                }
            """)
            
            if resultado:
                logging.info("📋 Status 'Em Agendamento' detectado via JavaScript")
                return True
                
        except Exception as e:
            logging.debug(f"Erro na verificação JavaScript: {e}")
        
        return False
        
    except Exception as e:
        logging.error(f"Erro ao verificar status Em Agendamento: {e}")
        return False

async def selecionar_unidade_negocio_robusto(page, unidade_negocio="Empresarial"):
    """
    Sistema ULTRA ROBUSTO para selecionar "Unidade de Negócio: Empresarial"
    
    Args:
        page: Página Playwright
        unidade_negocio: Valor a selecionar (padrão: "Empresarial")
    
    Returns:
        bool: True se conseguiu selecionar, False caso contrário
    """
    logging.info(f"🎯 Iniciando seleção robusta de Unidade de Negócio: {unidade_negocio}")
    
    # ⚠️ VERIFICAÇÃO CRÍTICA: Status "Em Agendamento" bloqueia Unidade de Negócio
    status_em_agendamento = await verificar_status_em_agendamento(page)
    if status_em_agendamento:
        logging.info("📋 Status 'Em Agendamento' detectado - Unidade de Negócio está BLOQUEADA")
        logging.info("✅ Pulando seleção de Unidade de Negócio (campo desabilitado em 'Em Agendamento')")
        return True  # Retorna sucesso pois é comportamento esperado
    
    # Estratégia 1: Select2 por proximidade de texto
    try:
        logging.info("📋 Estratégia 1: Select2 por proximidade")
        
        # Localizar container Select2 próximo ao texto "Unidade de Negócio"
        select2_xpath = '//span[contains(text(), "Unidade de Negócio")]/parent::td/following-sibling::td//span[contains(@class, "select2-selection")]'
        
        container = await page.wait_for_selector(select2_xpath, timeout=10000)
        if container:
            await container.click()
            await asyncio.sleep(0.5)
            
            # Buscar a opção "Empresarial"
            opcao_xpath = f'//li[contains(@class, "select2-results__option") and normalize-space(text())="{unidade_negocio}"]'
            opcao = await page.wait_for_selector(opcao_xpath, timeout=5000)
            
            if opcao:
                await opcao.click()
                logging.info("✅ Estratégia 1 - Sucesso!")
                return True
                
    except Exception as e:
        logging.debug(f"Estratégia 1 falhou: {e}")
    
    # Estratégia 2: Select tradicional por posição
    try:
        logging.info("📋 Estratégia 2: Select por posição na tabela")
        
        # Posição específica para Unidade de Negócio (tr[12]/td[4])
        select_xpath = '//table/tbody/tr[12]/td[4]//select'
        
        select_element = await page.wait_for_selector(select_xpath, timeout=10000)
        if select_element:
            await select_element.select_option(value=unidade_negocio)
            logging.info("✅ Estratégia 2 - Sucesso!")
            return True
            
    except Exception as e:
        logging.debug(f"Estratégia 2 falhou: {e}")
    
    # Estratégia 3: JavaScript Select2 direto
    try:
        logging.info("📋 Estratégia 3: JavaScript Select2 direto")
        
        resultado = await page.evaluate(f"""
            () => {{
                // Procurar todos os selects que podem ser Unidade de Negócio
                const selects = document.querySelectorAll('select[name*="MainContent"]');
                
                for (let select of selects) {{
                    // Verificar se tem a opção "Empresarial"
                    const option = select.querySelector('option[value="{unidade_negocio}"]');
                    if (option) {{
                        select.value = "{unidade_negocio}";
                        
                        // Trigger events para Select2
                        select.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        
                        // Se é Select2, trigger também no jQuery
                        if (window.jQuery && jQuery(select).data('select2')) {{
                            jQuery(select).trigger('change');
                        }}
                        
                        return true;
                    }}
                }}
                return false;
            }}
        """)
        
        if resultado:
            logging.info("✅ Estratégia 3 - Sucesso!")
            await asyncio.sleep(0.5)  # Aguarda Select2 processar
            return True
            
    except Exception as e:
        logging.debug(f"Estratégia 3 falhou: {e}")
    
    # Estratégia 4: Input com autocomplete
    try:
        logging.info("📋 Estratégia 4: Input com autocomplete")
        
        # Buscar input que pode ser de Unidade de Negócio
        input_xpaths = [
            '//span[contains(text(), "Unidade de Negócio")]/parent::td/following-sibling::td//input',
            '//input[contains(@name, "UnidadeNegocio")]',
            '//input[contains(@id, "UnidadeNegocio")]'
        ]
        
        for xpath in input_xpaths:
            try:
                input_element = await page.wait_for_selector(xpath, timeout=5000)
                if input_element:
                    await input_element.click()
                    await input_element.fill("")
                    await input_element.fill(unidade_negocio)
                    await input_element.press("Enter")
                    
                    logging.info("✅ Estratégia 4 - Sucesso!")
                    return True
            except:
                continue
                
    except Exception as e:
        logging.debug(f"Estratégia 4 falhou: {e}")
    
    # Estratégia 5: Busca abrangente por texto
    try:
        logging.info("📋 Estratégia 5: Busca abrangente")
        
        resultado = await page.evaluate(f"""
            () => {{
                // Buscar qualquer elemento que tenha a ver com Unidade de Negócio
                const elementos = document.querySelectorAll('*');
                
                for (let elemento of elementos) {{
                    const texto = elemento.textContent || '';
                    if (texto.includes('Unidade de Negócio') || texto.includes('Unidade de Negocio')) {{
                        // Buscar select próximo
                        const select = elemento.closest('tr')?.querySelector('select') ||
                                     elemento.parentElement?.querySelector('select') ||
                                     elemento.nextElementSibling?.querySelector('select');
                        
                        if (select) {{
                            const option = select.querySelector('option[value="{unidade_negocio}"]') ||
                                         select.querySelector('option[text()="{unidade_negocio}"]');
                            
                            if (option) {{
                                select.value = "{unidade_negocio}";
                                select.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                return true;
                            }}
                        }}
                        
                        // Buscar input próximo
                        const input = elemento.closest('tr')?.querySelector('input[type="text"]') ||
                                    elemento.parentElement?.querySelector('input[type="text"]');
                        
                        if (input) {{
                            input.value = "{unidade_negocio}";
                            input.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            return true;
                        }}
                    }}
                }}
                return false;
            }}
        """)
        
        if resultado:
            logging.info("✅ Estratégia 5 - Sucesso!")
            return True
            
    except Exception as e:
        logging.debug(f"Estratégia 5 falhou: {e}")
    
    # Estratégia 6: Força bruta - procurar em todos os selects
    try:
        logging.info("📋 Estratégia 6: Força bruta em todos os selects")
        
        resultado = await page.evaluate(f"""
            () => {{
                const selects = document.querySelectorAll('select');
                
                for (let select of selects) {{
                    // Verifica todas as opções
                    for (let option of select.options) {{
                        if (option.value === "{unidade_negocio}" || 
                            option.textContent.trim() === "{unidade_negocio}") {{
                            
                            select.value = option.value;
                            select.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // Para Select2
                            if (window.jQuery && jQuery(select).data('select2')) {{
                                jQuery(select).trigger('change');
                            }}
                            
                            return true;
                        }}
                    }}
                }}
                return false;
            }}
        """)
        
        if resultado:
            logging.info("✅ Estratégia 6 - Sucesso!")
            return True
            
    except Exception as e:
        logging.debug(f"Estratégia 6 falhou: {e}")
    
    logging.error(f"❌ TODAS as estratégias falharam para Unidade de Negócio: {unidade_negocio}")
    return False

async def verificar_e_selecionar_unidade_negocio_inteligente(page, unidade_negocio="Empresarial"):
    """
    Função inteligente que verifica o contexto antes de tentar selecionar Unidade de Negócio
    
    LÓGICA:
    - Se status = "Em Agendamento" → Campo está BLOQUEADO → Pula seleção
    - Se status ≠ "Em Agendamento" → Campo está HABILITADO → Tenta seleção
    
    Args:
        page: Página Playwright
        unidade_negocio: Valor a selecionar
        
    Returns:
        dict: {"sucesso": bool, "motivo": str, "status_detectado": str}
    """
    try:
        # Verificar status do projeto
        em_agendamento = await verificar_status_em_agendamento(page)
        
        if em_agendamento:
            return {
                "sucesso": True,
                "motivo": "Campo Unidade de Negócio está bloqueado em projetos 'Em Agendamento' - seleção pulada corretamente",
                "status_detectado": "Em Agendamento"
            }
        else:
            # Status não é "Em Agendamento", tentar seleção normal
            logging.info("📋 Status não é 'Em Agendamento' - tentando seleção de Unidade de Negócio")
            sucesso = await selecionar_unidade_negocio_robusto(page, unidade_negocio)
            
            return {
                "sucesso": sucesso,
                "motivo": "Seleção tentada em projeto não 'Em Agendamento'" if sucesso else "Falha na seleção mesmo não sendo 'Em Agendamento'",
                "status_detectado": "Não Em Agendamento"
            }
            
    except Exception as e:
        return {
            "sucesso": False,
            "motivo": f"Erro na verificação inteligente: {e}",
            "status_detectado": "Erro"
        }

# Função de compatibilidade para integração fácil no código existente
async def preencher_unidade_negocio_com_deteccao_status(page, unidade_negocio="Empresarial"):
    """
    Função de compatibilidade para substituir chamadas antigas de preencher_unidade_negocio
    
    Args:
        page: Página Playwright
        unidade_negocio: Unidade a selecionar
        
    Returns:
        bool: True se sucesso (incluindo casos onde é pulado por estar em agendamento)
    """
    resultado = await verificar_e_selecionar_unidade_negocio_inteligente(page, unidade_negocio)
    
    # Log para compatibilidade com código existente
    if resultado['status_detectado'] == "Em Agendamento":
        logging.info(f"📋 Unidade de Negócio: {unidade_negocio} - PULADA (Em Agendamento)")
    elif resultado['sucesso']:
        logging.info(f"📋 Unidade de Negócio: {unidade_negocio} - SELECIONADA")
    else:
        logging.error(f"📋 Unidade de Negócio: {unidade_negocio} - FALHA: {resultado['motivo']}")
    
    return resultado['sucesso']

async def verificar_selecao_unidade_negocio(page, valor_esperado="Empresarial"):
    """
    Verifica se a Unidade de Negócio foi selecionada corretamente
    
    Returns:
        bool: True se a seleção está correta
    """
    try:
        # Verifica em Select2
        resultado_select2 = await page.evaluate(f"""
            () => {{
                const spans = document.querySelectorAll('.select2-selection__rendered');
                for (let span of spans) {{
                    if (span.textContent.includes('{valor_esperado}')) {{
                        return true;
                    }}
                }}
                return false;
            }}
        """)
        
        if resultado_select2:
            return True
        
        # Verifica em selects normais
        resultado_select = await page.evaluate(f"""
            () => {{
                const selects = document.querySelectorAll('select');
                for (let select of selects) {{
                    if (select.value === '{valor_esperado}') {{
                        return true;
                    }}
                }}
                return false;
            }}
        """)
        
        return resultado_select
        
    except Exception as e:
        logging.error(f"Erro ao verificar seleção: {e}")
        return False
