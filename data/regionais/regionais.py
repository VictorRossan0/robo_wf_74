# Listas de regionais
RCO = [
    'Acre', 'Amazonas', 'Roraima', 'Rondônia', 'Pará', 'Amapá', 'Maranhão',
    'Mato Grosso', 'Goiás', 'Distrito Federal', 'Mato Grosso do Sul',
    'Tocantins', 'Norte', 'Centro Oeste'
]
RRS = ['Rio Grande do Sul']
RBS = ['Bahia', 'Sergipe']
RNE = [
    'Piauí', 'Ceara', 'Rio Grande do Norte', 'Paraíba', 'Pernambuco',
    'Alagoas', 'Nordeste'
]
RPS = ['Paraná', 'Santa Catarina']
RMG = ['Minas Gerais']
RRE = ['Espírito Santo', 'Rio de Janeiro']

# Função para determinar a regional de um estado
def obter_regional(estado):
    if estado in RCO:
        return "RCO"
    elif estado in RRS:
        return "RRS"
    elif estado in RBS:
        return "RBS"
    elif estado in RNE:
        return "RNE"
    elif estado in RPS:
        return "RPS"
    elif estado in RMG:
        return "RMG"
    elif estado in RRE:
        return "RRE"
    else:
        return "Regional desconhecida"
