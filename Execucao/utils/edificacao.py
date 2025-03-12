from selenium.webdriver.support.ui import Select


def selecionar_edificacao(elemento_edificacao, edificacao):
    select_edificacao = Select(elemento_edificacao)

    # Lista de edificacaos disponíveis
    edificacaos_disponiveis = {
        "Aeroporto":"Aeroporto",
        "Box":"Box",
        "Casa":"Casa",
        "Container":"Container",
        "Centro Empresarial":"Centro Empresarial",
        "Edifício Comercial":"Edifício Comercial",
        "Galpão":"Galpão",
        "Prédio":"Prédio",
        "Posto de Gasolina":"Posto de Gasolina",
        "Shopping":"Shopping"
    }

    if edificacao in edificacaos_disponiveis:
        select_edificacao.select_by_visible_text(edificacao)
        print(f"Selecionando o Edificacao: {edificacao}")
    else:
        print(f"Edificacao '{edificacao}' não encontrado nas opções.")
