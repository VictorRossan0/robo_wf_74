import logging
import asyncio

async def selecionar_responsavel(page, xpath, responsavel):
    """
    Seleciona o responsável em um campo de formulário via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de responsável.
    - responsavel (str): Responsável a ser selecionado.

    Retorno:
    - True se o responsável foi selecionado com sucesso, False caso contrário.
    """
    responsaveis_disponiveis = {
        "Agendamento": "Agendamento",
        "Coordenação": "Coordenação",
        "Outros": "Outros"
    }
    
    if responsavel not in responsaveis_disponiveis:
        logging.error(f"Responsável '{responsavel}' não é válido.")
        return False

    descricao_responsavel = responsaveis_disponiveis[responsavel]

    try:
        campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=30000)
        await campo_input.click()
        await campo_input.fill("")  # Limpa o campo
        logging.info(f"Preenchendo o campo com o valor: {descricao_responsavel}")
        await campo_input.fill(descricao_responsavel)
        await campo_input.press("Enter")
        await asyncio.sleep(1)  # Aguarda a seleção ser processada
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para responsável '{responsavel}'")
        return False
