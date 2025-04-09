from selenium.webdriver.support.ui import Select

def selecionar_logradouro(elemento_logradouro, logradouro):
    select_logradouro = Select(elemento_logradouro)

    # Lista de logradouros disponíveis
    logradouros_disponiveis = {
        "Rua": "Rua",
        "Aeroporto": "Aeroporto",
        "Alameda": "Alameda",
        "Área": "Área",
        "Avenida": "Avenida",
        "Beco": "Beco",
        "Campo": "Campo",
        "Chácara": "Chácara",
        "Colônia": "Colônia",
        "Condomínio": "Condomínio",
        "Conjunto": "Conjunto",
        "Distrito": "Distrito",
        "Esplanada": "Esplanada",
        "Estação": "Estação",
        "Estrada": "Estrada",
        "Favela": "Favela",
        "Fazenda": "Fazenda",
        "Feira": "Feira",
        "Jardim": "Jardim",
        "Ladeira": "Ladeira",
        "Lago": "Lago",
        "Lagoa": "Lagoa",
        "Largo": "Largo",
        "Loteamento": "Loteamento",
        "Morro": "Morro",
        "Núcleo": "Núcleo",
        "Parque": "Parque",
        "Passarela": "Passarela",
        "Passeio": "Passeio",
        "Pátio": "Pátio",
        "Praça": "Praça",
        "Praia": "Praia",
        "Quadra": "Quadra",
        "Recanto": "Recanto",
        "Residencial": "Residencial",
        "Rodovia": "Rodovia",
        "Setor": "Setor",
        "Sítio": "Sítio",
        "Travessa": "Travessa",
        "Trecho": "Trecho",
        "Trevo": "Trevo",
        "Vale": "Vale",
        "Vereda": "Vereda",
        "Via": "Via",
        "Viaduto": "Viaduto",
        "Viela": "Viela",
        "Vila": "Vila",
        "AV": "Avenida",
        "R": "Rua",
        "AL": "Alameda",
        "EA": "Estrada",
        "Rod": "Rodovia",
        "TV": "Travessa",
        "PC": "Praça",
        "PÇA": "Praça",
        "QNP": "Quadra",
    }

    # Converte o logradouro para o formato apropriado
    logradouro_formatado = logradouros_disponiveis.get(logradouro.upper(), logradouro.title())
    
    if logradouro_formatado in logradouros_disponiveis:
        select_logradouro.select_by_visible_text(logradouro_formatado)
        print(f"Selecionando o Logradouro: {logradouro_formatado}")
    else:
        print(f"Logradouro '{logradouro_formatado}' não encontrado nas opções.")
