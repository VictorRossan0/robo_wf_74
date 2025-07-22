import logging
import asyncio


async def selecionar_edificacao(elemento_edificacao, edificacao):
    """
    Seleciona o tipo de edificação em um campo dropdown via Playwright.

    Parâmetros:
    - elemento_edificacao: elemento Playwright.
    - edificacao (str): Tipo de edificação a ser selecionado.

    Retorno:
    - True se a edificação foi selecionada com sucesso, False caso contrário.
    """

    edificacaos_disponiveis = {
        "Aeroporto": "Aeroporto",
        "Box": "Box",
        "Casa": "Casa",
        "Container": "Container",
        "Centro Empresarial": "Centro Empresarial",
        "Edifício Comercial": "Edifício Comercial",
        "Galpão": "Galpão",
        "Prédio": "Prédio",
        "Posto de Gasolina": "Posto de Gasolina",
        "Shopping": "Shopping"
    }

    if edificacao in edificacaos_disponiveis:
        try:
            await elemento_edificacao.select_option(label=edificacao)
            logging.info(f"Selecionando o Edificacao: {edificacao}")
            return True
        except Exception:
            logging.exception(f"Erro ao selecionar o Edificacao '{edificacao}'")
            return False
    else:
        logging.error(f"Edificacao '{edificacao}' não encontrado nas opções.")
        return False
