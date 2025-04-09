from selenium.webdriver.support.ui import Select

def selecionar_regional(elemento_regional, regional_obtida):
    select_regional = Select(elemento_regional)

    # Verifica a regional e seleciona o valor correspondente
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
        select_regional.select_by_value(regional_mapping[regional_obtida])
        print(f"Selecionando a Regional: {regional_obtida}")
    else:
        print(f"Regional '{regional_obtida}' não encontrada nas opções.")
