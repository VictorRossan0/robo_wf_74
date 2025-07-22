import logging
import asyncio

async def selecionar_tecnologia(page, xpath, tecnologia):
    """
    Seleciona uma tecnologia em um campo de formulário via Playwright.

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
        campo_input = await page.wait_for_selector(f"xpath={xpath}")
        await campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_tecnologia}")
        await campo_input.fill(descricao_tecnologia)
        await campo_input.press("Enter")
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para tecnologia '{tecnologia}'")
        return False
