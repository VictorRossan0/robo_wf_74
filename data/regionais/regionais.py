import unicodedata

# Dicionário com chaves em minúsculo e sem acento
regional_por_estado = {
    'acre': 'RCO', 'amazonas': 'RCO', 'roraima': 'RCO', 'rondonia': 'RCO',
    'para': 'RCO', 'amapa': 'RCO', 'maranhao': 'RCO', 'mato grosso': 'RCO',
    'goias': 'RCO', 'distrito federal': 'RCO', 'mato grosso do sul': 'RCO',
    'tocantins': 'RCO', 'norte': 'RCO', 'centro oeste': 'RCO',

    'rio grande do sul': 'RRS',

    'bahia e sergipe': 'RBS',

    'piaui': 'RNE', 'ceara': 'RNE', 'rio grande do norte': 'RNE', 'paraiba': 'RNE',
    'pernambuco': 'RNE', 'alagoas': 'RNE', 'nordeste': 'RNE',

    'parana': 'RPS', 'santa catarina': 'RPS',

    'minas gerais': 'RMG',

    'rio de janeiro e espirito santo': 'RRE',

    'sao paulo metro': 'RSC',
    'sao paulo interior': 'RSI'
}

def normalizar(texto):
    texto = texto.strip().lower()
    texto = unicodedata.normalize('NFKD', texto)
    texto = ''.join([c for c in texto if not unicodedata.combining(c)])
    return texto

def obter_regional(estado):
    estado_norm = normalizar(estado)
    return regional_por_estado.get(estado_norm, "Desconhecida")
