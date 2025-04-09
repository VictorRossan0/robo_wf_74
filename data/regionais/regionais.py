# Criando um dicionário onde a chave é o estado e o valor é a regional correspondente
regional_por_estado = {
    'Acre': 'RCO', 'Amazonas': 'RCO', 'Roraima': 'RCO', 'Rondônia': 'RCO',
    'Pará': 'RCO', 'Amapá': 'RCO', 'Maranhão': 'RCO', 'Mato Grosso': 'RCO',
    'Goiás': 'RCO', 'Distrito Federal': 'RCO', 'Mato Grosso do Sul': 'RCO',
    'Tocantins': 'RCO', 'Norte': 'RCO', 'Centro Oeste': 'RCO',

    'Rio Grande do Sul': 'RRS',

    'Bahia': 'RBS', 'Sergipe': 'RBS',

    'Piauí': 'RNE', 'Ceará': 'RNE', 'Rio Grande do Norte': 'RNE', 'Paraíba': 'RNE',
    'Pernambuco': 'RNE', 'Alagoas': 'RNE', 'Nordeste': 'RNE',

    'Paraná': 'RPS', 'Santa Catarina': 'RPS',

    'Minas Gerais': 'RMG',

    'Rio De Janeiro E Espírito Santo': 'RRE',

    'São Paulo Metro': 'RSC',
    'São Paulo Interior': 'RSI'
}

def obter_regional(estado):
    estado = estado.strip().title()  # Remove espaços extras e padroniza maiúsculas/minúsculas
    print(estado)
    return regional_por_estado.get(estado, "Desconhecida")  # Retorna a regional ou "Desconhecida" se não existir
