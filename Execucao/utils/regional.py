import logging
import asyncio

async def selecionar_regional(elemento_regional, regional_obtida):
    """
    Seleciona a regional no dropdown do Playwright.

    Parâmetros:
    - elemento_regional: elemento Playwright.
    - regional_obtida (str): Código da regional a ser selecionada.

    Retorno:
    - True se a regional foi selecionada com sucesso, False caso contrário.
    """

    regional_mapping = {
        "RSC": "2",  # São Paulo Metro
        "RSI": "1",  # São Paulo Interior
        "RMG": "3",
        "RPS": "4",
        "RRS": "5",
        "RRE": "6",
        "RCO": "7",
        "RBS": "8",
        "RNE": "9"
    }

    if regional_obtida in regional_mapping:
        await elemento_regional.select_option(value=regional_mapping[regional_obtida])
        logging.info(f"Selecionando a Regional: {regional_obtida}")
        return True
    else:
        logging.error(f"Regional '{regional_obtida}' não encontrada nas opções.")
        return False
