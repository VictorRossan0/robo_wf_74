import logging
import asyncio

async def selecionar_tecnologia(page, xpath, tecnologia):
    """
    Seleciona uma tecnologia em um campo de formulário via Playwright.
    Usa múltiplas estratégias para garantir compatibilidade com diferentes tipos de dropdown.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de tecnologia.
    - tecnologia (str): Tecnologia a ser selecionada.

    Retorno:
    - True se a tecnologia foi selecionada com sucesso, False caso contrário.
    """
    # Mapeamento baseado no HTML real do sistema
    tecnologias_disponiveis = {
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

    if tecnologia not in tecnologias_disponiveis:
        logging.error(f"Tecnologia '{tecnologia}' não é válida.")
        return False

    descricao_tecnologia = tecnologias_disponiveis[tecnologia]

    try:
        # Estratégia 1: Select2 - Verificar se é um select com Select2
        try:
            campo_select = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            if campo_select:
                # Verificar se tem a classe select2-hidden-accessible (indicativo de Select2)
                classes = await campo_select.get_attribute("class") or ""
                if "select2-hidden-accessible" in classes:
                    logging.info(f"Detectado Select2 para tecnologia. Usando estratégia específica.")
                    
                    # Para Select2, precisamos usar o valor exato da option
                    await campo_select.select_option(value=descricao_tecnologia)
                    logging.info(f"Select2 preenchido com sucesso via value: {descricao_tecnologia}")
                    return True
                    
                # Se não for Select2, tentar como select normal
                elif await campo_select.evaluate("el => el.tagName.toLowerCase()") == 'select':
                    await campo_select.select_option(label=descricao_tecnologia)
                    logging.info(f"Campo select tradicional preenchido com sucesso: {descricao_tecnologia}")
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 1 (Select2/Select) falhou: {e}")

        # Estratégia 2: Select2 via JavaScript direto
        try:
            # Usar JavaScript para interagir diretamente com Select2
            campo_id = await page.get_attribute(xpath, "id")
            if campo_id:
                js_code = f"""
                    // Tentar encontrar o Select2 associado
                    const select = document.getElementById('{campo_id}');
                    if (select && $(select).hasClass('select2-hidden-accessible')) {{
                        // Usar Select2 API para definir o valor
                        $(select).val('{descricao_tecnologia}').trigger('change');
                        return true;
                    }}
                    return false;
                """
                resultado = await page.evaluate(js_code)
                if resultado:
                    logging.info(f"Select2 via JavaScript preenchido com sucesso: {descricao_tecnologia}")
                    await asyncio.sleep(0.5)  # Aguarda o Select2 processar
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 2 (JavaScript Select2) falhou: {e}")

        # Estratégia 3: Simular clique no Select2 container
        try:
            campo_select = await page.wait_for_selector(f"{xpath}", state='visible', timeout=5000)
            
            # Buscar o container do Select2 (geralmente tem id terminado com _chosen)
            campo_id = await campo_select.get_attribute("id")
            if campo_id:
                # Tentar encontrar o container Select2
                select2_containers = [
                    f"#{campo_id}_chosen",
                    f"[data-select2-id='{campo_id}']",
                    f".select2-container[aria-labelledby='select2-{campo_id}-container']"
                ]
                
                for container_selector in select2_containers:
                    try:
                        container = await page.query_selector(container_selector)
                        if container:
                            await container.click()
                            await asyncio.sleep(0.3)
                            
                            # Buscar a opção no dropdown aberto
                            opcao_seletores = [
                                f"//li[@role='option'][contains(text(), '{descricao_tecnologia}')]",
                                f".select2-results__option[data-select2-id*='{descricao_tecnologia}']",
                                f".select2-results__option:has-text('{descricao_tecnologia}')"
                            ]
                            
                            for opcao_selector in opcao_seletores:
                                try:
                                    opcao = await page.wait_for_selector(opcao_selector, state='visible', timeout=2000)
                                    if opcao:
                                        await opcao.click()
                                        logging.info(f"Select2 container clicado com sucesso: {descricao_tecnologia}")
                                        return True
                                except:
                                    continue
                    except:
                        continue
        except Exception as e:
            logging.debug(f"Estratégia 3 (Select2 container) falhou: {e}")

        # Estratégia 4: Campo de input com autocomplete/dropdown tradicional
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=5000)
            await campo_input.click()
            await campo_input.fill("")  # Limpa o campo
            await campo_input.fill(descricao_tecnologia)
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            await campo_input.press("Enter")
            await asyncio.sleep(1)  # Aguarda a seleção ser processada
            logging.info(f"Campo input preenchido com sucesso: {descricao_tecnologia}")
            return True
        except Exception as e:
            logging.debug(f"Estratégia 4 (Input tradicional) falhou: {e}")

        # Estratégia 5: Campo com dropdown customizado (buscar opções na lista)
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=5000)
            await campo_input.click()
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            
            # Tentar localizar a opção na lista dropdown
            opcao_xpath = f"//li[contains(text(), '{descricao_tecnologia}')]"
            opcao_elemento = await page.wait_for_selector(opcao_xpath, state='visible', timeout=5000)
            if opcao_elemento:
                await opcao_elemento.click()
                logging.info(f"Opção dropdown customizado selecionada com sucesso: {descricao_tecnologia}")
                return True
        except Exception as e:
            logging.debug(f"Estratégia 5 (Dropdown customizado) falhou: {e}")

        logging.error(f"Todas as estratégias falharam para selecionar Tecnologia: {tecnologia}")
        return False

    except Exception:
        logging.exception(f"Erro ao preencher o campo para tecnologia '{tecnologia}'")
        return False
