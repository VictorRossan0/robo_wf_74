from selenium.webdriver.support.ui import Select

def selecionar_regional(elemento_regional, regional, cm, RMG, RPS, RRS, RRE, RCO, RBS, RNE):
    select_regional = Select(elemento_regional)

    # Verifica se 'São Paulo' está presente em regional
    if 'São Paulo' in regional:  
        if cm in ['OCO', 'SNE', 'SPO']:
            select_regional.select_by_value('2')
            print("Selecionando a Regional: São Paulo (OCO, SNE, SPO)")
        else:
            select_regional.select_by_value('1')
            print("Selecionando a Regional: São Paulo (outros CM)")
    elif any(r in regional for r in RMG):
        select_regional.select_by_value('3')
        print("Selecionando a Regional: RMG")
    elif any(r in regional for r in RPS):
        select_regional.select_by_value('4')
        print("Selecionando a Regional: RPS")
    elif any(r in regional for r in RRS):
        select_regional.select_by_value('5')
        print("Selecionando a Regional: RRS")
    elif any(r in regional for r in RRE):
        select_regional.select_by_value('6')
        print("Selecionando a Regional: RRE")
    elif any(r in regional for r in RCO):
        select_regional.select_by_value('7')
        print("Selecionando a Regional: RCO")
    elif any(r in regional for r in RBS):
        select_regional.select_by_value('8')
        print("Selecionando a Regional: RBS")
    elif any(r in regional for r in RNE):
        select_regional.select_by_value('9')
        print("Selecionando a Regional: RNE")
    else:
        print(f"Regional '{regional}' não encontrada nas opções.")