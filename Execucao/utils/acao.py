import asyncio
import logging

async def selecionar_acao(page, xpath, acao):
    """
    Seleciona uma ação em um campo de formulário via Playwright.

    Parâmetros:
    - page: Page do Playwright.
    - xpath (str): XPath do campo de ação.
    - acao (str): Ação a ser selecionada. Deve ser uma das: 'Alterar', 'Ativar', 'Desativar', 'Migrar'.

    Retorno:
    - True se a ação foi selecionada com sucesso, False caso contrário.
    """
    acoes_disponiveis = {
        "Alterar": "Alterar",
        "Ativar": "Ativar",
        "Desativar": "Desativar",
        "Migrar": "Migrar"
    }

    if acao not in acoes_disponiveis:
        logging.error(f"Ação '{acao}' não é válida.")
        return False

    descricao_acao = acoes_disponiveis[acao]

    try:
        campo_input = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=20000)
        await campo_input.fill("")
        logging.info(f"Preenchendo o campo com o valor: {descricao_acao}")
        await campo_input.fill(descricao_acao)
        await campo_input.press("Enter")
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para ação '{acao}'")
        return False

async def selecionar_acao_dropdown(page, dropdown_xpath, acao):
    """
    Seleciona uma ação em um dropdown via Playwright.

    Parâmetros:
    - page: Page do Playwright.
    - dropdown_xpath (str): XPath do dropdown de ação.
    - acao (str): Ação a ser selecionada.

    Retorno:
    - True se a ação foi selecionada com sucesso, False caso contrário.
    """
    acoes_disponiveis = {
        "Alterar": "Alterar",
        "Ativar": "Ativar",
        "Desativar": "Desativar",
        "Migrar": "Migrar"
    }

    if acao not in acoes_disponiveis:
        logging.error(f"Ação '{acao}' não é válida.")
        return False

    try:
        # Clica no dropdown
        dropdown = await page.wait_for_selector(f'xpath={dropdown_xpath}', state='visible', timeout=20000)
        await dropdown.click()
        logging.info(f"Dropdown de ação aberto.")

        # Aguarda um pouco para o dropdown carregar
        await asyncio.sleep(0.5)

        # Seleciona a opção
        opcao_xpath = f'{dropdown_xpath}//option[text()="{acao}"]'
        try:
            opcao = await page.wait_for_selector(f'xpath={opcao_xpath}', state='visible', timeout=5000)
            await opcao.click()
            logging.info(f"Ação '{acao}' selecionada com sucesso.")
            return True
        except:
            # Se não encontrar a opção exata, tenta usar select_option
            await page.select_option(f'xpath={dropdown_xpath}', label=acao)
            logging.info(f"Ação '{acao}' selecionada com sucesso via select_option.")
            return True

    except Exception:
        logging.exception(f"Erro ao selecionar ação '{acao}' no dropdown")
        return False

async def selecionar_acao_combobox(page, combobox_xpath, acao):
    """
    Seleciona uma ação em um combobox (campo de texto com dropdown) via Playwright.

    Parâmetros:
    - page: Page do Playwright.
    - combobox_xpath (str): XPath do combobox de ação.
    - acao (str): Ação a ser selecionada.

    Retorno:
    - True se a ação foi selecionada com sucesso, False caso contrário.
    """
    acoes_disponiveis = {
        "Alterar": "Alterar",
        "Ativar": "Ativar",
        "Desativar": "Desativar",
        "Migrar": "Migrar"
    }

    if acao not in acoes_disponiveis:
        logging.error(f"Ação '{acao}' não é válida.")
        return False

    try:
        # Clica no combobox
        combobox = await page.wait_for_selector(f'xpath={combobox_xpath}', state='visible', timeout=20000)
        await combobox.click()
        logging.info(f"Combobox de ação aberto.")

        # Limpa o campo e digita a ação
        await combobox.fill("")
        await combobox.fill(acao)
        
        # Aguarda um pouco para carregar as opções
        await asyncio.sleep(0.5)

        # Pressiona Enter ou seta para baixo + Enter
        await combobox.press("ArrowDown")
        await asyncio.sleep(0.2)
        await combobox.press("Enter")
        
        logging.info(f"Ação '{acao}' selecionada com sucesso no combobox.")
        return True

    except Exception:
        logging.exception(f"Erro ao selecionar ação '{acao}' no combobox")
        return False
