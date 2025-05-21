import logging
from selenium.webdriver.support.ui import Select

def selecionar_uf(elemento_uf, uf):
    """
    Seleciona a UF no dropdown do Selenium.

    Parâmetros:
    - elemento_uf: elemento Select do Selenium.
    - uf (str): Sigla da UF a ser selecionada.

    Retorno:
    - True se a UF foi selecionada com sucesso, False caso contrário.
    """
    select_uf = Select(elemento_uf)

    # Lista de ufs disponíveis
    ufs_disponiveis = {
        'AC': '5',
        'AL': '6',
        'AM': '8',
        'AP': '7',
        'BA': '9',
        'CE': '10',
        'DF': '11',
        'ES': '12',
        'GO': '13',
        'MA': '14',
        'MG': '17',
        'MS': '16',
        'MT': '15',
        'PA': '18',
        'PB': '19',
        'PE': '21',
        'PI': '22',
        'PR': '20',
        'RJ': '23',
        'RN': '24',
        'RO': '26',
        'RR': '27',
        'RS': '25',
        'SC': '28',
        'SE': '30',
        'SP': '29',
        'TO': '31',
    }

    if uf in ufs_disponiveis:
        try:
            select_uf.select_by_visible_text(uf)
            logging.info(f"Selecionando o UF: {uf}")
            return True
        except Exception as e:
            logging.exception(f"Erro ao selecionar o UF '{uf}': {e}")
            return False
    else:
        logging.error(f"UF '{uf}' não encontrado nas opções.")
        return False
