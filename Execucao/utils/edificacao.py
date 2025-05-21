import logging
from selenium.webdriver.support.ui import Select


def selecionar_edificacao(elemento_edificacao, edificacao):
    """
    Seleciona o tipo de edificação em um campo dropdown via Selenium.

    Parâmetros:
    - elemento_edificacao: elemento Select do Selenium.
    - edificacao (str): Tipo de edificação a ser selecionado.

    Retorno:
    - True se a edificação foi selecionada com sucesso, False caso contrário.
    """
    select_edificacao = Select(elemento_edificacao)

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
            select_edificacao.select_by_visible_text(edificacao)
            logging.info(f"Selecionando o Edificacao: {edificacao}")
            return True
        except Exception as e:
            logging.exception(f"Erro ao selecionar o Edificacao '{edificacao}': {e}")
            return False
    else:
        logging.error(f"Edificacao '{edificacao}' não encontrado nas opções.")
        return False
