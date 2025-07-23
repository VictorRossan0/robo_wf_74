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
    tecnologias_disponiveis = {
        "3G/4G": "3G/4G",
        "ACESSO TERCEIROS": "Acesso Terceiro",
        "ADE": "ADE",
        "Banda KA": "Banda KA",
        "Banda KA CPE": "Banda KA CPE",
        "BLC": "BLC",
        "BLM 4G": "BLM 4G",
        "BLM 5G": "BLM 5G",
        "BSOD": "BSOD",
        "BSOW 4G": "BSOW 4G",
        "BSOW 5G": "BSOW 5G",
        "Cabo Interno": "Cabo Interno",
        "Coaxial HFC": "Coaxial HFC",
        "GPON": "Fibra GPON",
        "Fibra TELMEX": "Fibra TELMEX",
        "FO ALTA VELOCIDADE": "FO Alta Velocidade",
        "FO EBT Acesso": "FO EBT Acesso",
        "FO EDD": "FO EDD",
        "FO EDD DIRETO CLARO": "FO EDD Direto Claro",
        "GPON_RESID": "FO GPON_RESID Pré-Viável",
        "FO NET": "FO NET",
        "FO PTP (SDH)": "FO PTP (SDH)",
        "RADIO": "Rádio",
        "RD EDD DIRETO CLARO": "RD EDD Direto Claro",
        "FO EDD PRE VIAVEL": "RD EDD Pré-Viável",
        "Rede Cliente": "Rede Cliente",
        "SATELITE": "Satélite",
        "ACESSO CLIENTE": "Cabo Interno"
    }

    if tecnologia not in tecnologias_disponiveis:
        logging.error(f"Tecnologia '{tecnologia}' não é válida.")
        return False

    descricao_tecnologia = tecnologias_disponiveis[tecnologia]

    try:
        # Estratégia 1: Tentar como campo select tradicional
        try:
            campo_select = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            if campo_select:
                tag_name = await campo_select.evaluate("el => el.tagName.toLowerCase()")
                if tag_name == 'select':
                    await campo_select.select_option(label=descricao_tecnologia)
                    logging.info(f"Campo select preenchido com sucesso: {descricao_tecnologia}")
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 1 falhou: {e}")

        # Estratégia 2: Campo de input com autocomplete/dropdown
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            await campo_input.click()
            await campo_input.fill("")  # Limpa o campo
            await campo_input.fill(descricao_tecnologia)
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            await campo_input.press("Enter")
            await asyncio.sleep(1)  # Aguarda a seleção ser processada
            logging.info(f"Campo input preenchido com sucesso: {descricao_tecnologia}")
            return True
        except Exception as e:
            logging.debug(f"Estratégia 2 falhou: {e}")

        # Estratégia 3: Campo com dropdown customizado (buscar opções na lista)
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            await campo_input.click()
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            
            # Tentar localizar a opção na lista dropdown
            opcao_xpath = f"//li[contains(text(), '{descricao_tecnologia}')]"
            opcao_elemento = await page.wait_for_selector(opcao_xpath, state='visible', timeout=5000)
            if opcao_elemento:
                await opcao_elemento.click()
                logging.info(f"Opção selecionada com sucesso: {descricao_tecnologia}")
                return True
        except Exception as e:
            logging.debug(f"Estratégia 3 falhou: {e}")

        logging.error(f"Todas as estratégias falharam para selecionar: {descricao_tecnologia}")
        return False

    except Exception:
        logging.exception(f"Erro ao preencher o campo para tecnologia '{tecnologia}'")
        return False
