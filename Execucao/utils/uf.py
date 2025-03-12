from selenium.webdriver.support.ui import Select

def selecionar_uf(elemento_uf, uf):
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
        select_uf.select_by_visible_text(uf)
        print(f"Selecionando o UF: {uf}")
    else:
        print(f"UF '{uf}' não encontrado nas opções.")
