import logging
import asyncio

async def selecionar_priorizacao(page, xpath, priorizacao):
    """
    Seleciona uma priorização em um campo de formulário via Playwright.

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
        campo_input = await page.wait_for_selector(f"xpath={xpath}")
        await campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_priorizacao}")
        await campo_input.fill(descricao_priorizacao)
        await campo_input.press("Enter")
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo de priorização")
        return False
