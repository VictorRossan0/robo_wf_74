import logging
import asyncio

async def selecionar_priorizacao(page, xpath, priorizacao):
    """
    Seleciona uma priorização em um campo de formulário via Playwright.
    Usa múltiplas estratégias para garantir compatibilidade com diferentes tipos de dropdown.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de priorização.
    - priorizacao (str): Prioridade a ser selecionada.

    Retorno:
    - True se a priorização foi selecionada com sucesso, False caso contrário.
    """
    priorizacoes_disponiveis = {
        "Normal": "Normal",
        "Atendimento Anatel": "Atendimento Anatel",
        "EILD Normal": "EILD Normal",
        "EILD Especial": "EILD Especial",
        "Interligação": "Interligação",
        "P0": "P0",
        "P-1": "P-1"
    }

    if priorizacao not in priorizacoes_disponiveis:
        logging.error(f"Prioridade '{priorizacao}' não é válida.")
        return False

    descricao_priorizacao = priorizacoes_disponiveis[priorizacao]

    try:
        # Estratégia 1: Tentar como campo select tradicional
        try:
            campo_select = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            if campo_select:
                tag_name = await campo_select.evaluate("el => el.tagName.toLowerCase()")
                if tag_name == 'select':
                    await campo_select.select_option(label=descricao_priorizacao)
                    logging.info(f"Campo select preenchido com sucesso: {descricao_priorizacao}")
                    return True
        except Exception as e:
            logging.debug(f"Estratégia 1 falhou: {e}")

        # Estratégia 2: Campo de input com autocomplete/dropdown
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            await campo_input.click()
            await campo_input.fill("")  # Limpa o campo
            await campo_input.fill(descricao_priorizacao)
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            await campo_input.press("Enter")
            await asyncio.sleep(1)  # Aguarda a seleção ser processada
            logging.info(f"Campo input preenchido com sucesso: {descricao_priorizacao}")
            return True
        except Exception as e:
            logging.debug(f"Estratégia 2 falhou: {e}")

        # Estratégia 3: Campo com dropdown customizado (buscar opções na lista)
        try:
            campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=10000)
            await campo_input.click()
            await asyncio.sleep(0.5)  # Aguarda o dropdown aparecer
            
            # Tentar localizar a opção na lista dropdown
            opcao_xpath = f"//li[contains(text(), '{descricao_priorizacao}')]"
            opcao_elemento = await page.wait_for_selector(opcao_xpath, state='visible', timeout=5000)
            if opcao_elemento:
                await opcao_elemento.click()
                logging.info(f"Opção selecionada com sucesso: {descricao_priorizacao}")
                return True
        except Exception as e:
            logging.debug(f"Estratégia 3 falhou: {e}")

        logging.error(f"Todas as estratégias falharam para selecionar: {descricao_priorizacao}")
        return False

    except Exception:
        logging.exception(f"Erro ao preencher o campo de priorização")
        return False
