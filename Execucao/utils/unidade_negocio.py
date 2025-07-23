import logging
import asyncio

async def selecionar_unidade_negocio(page, xpath, unidade_negocio):
    """
    Seleciona a unidade de negócio em um campo de formulário via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de unidade de negócio.
    - unidade_negocio (str): Unidade de negócio a ser selecionada.

    Retorno:
    - True se a unidade foi selecionada com sucesso, False caso contrário.
    """
    unidade_negocios_disponiveis = {
        "Empresarial": "Empresarial",
        "Pessoal": "Pessoal",
        "TELMEX": "TELMEX"
    }

    if unidade_negocio not in unidade_negocios_disponiveis:
        logging.error(f"Unidade de Negócio '{unidade_negocio}' não é válida.")
        return False

    descricao_unidade = unidade_negocios_disponiveis[unidade_negocio]

    try:
        campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=30000)
        await campo_input.click()
        await campo_input.fill("")  # Limpa o campo
        logging.info(f"Preenchendo o campo com o valor: {descricao_unidade}")
        await campo_input.fill(descricao_unidade)
        await campo_input.press("Enter")
        await asyncio.sleep(1)  # Aguarda a seleção ser processada
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para unidade de negócio '{unidade_negocio}'")
        return False
