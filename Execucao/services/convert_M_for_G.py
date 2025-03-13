# Função para converter M em G

import re

def converter_para_G(valor):
    # Encontrar o número e a unidade na string
    resultado = re.match(r'(\d+)([MG])', valor)
    if resultado:
        numero, unidade = resultado.groups()
        numero = int(numero)
        if unidade == 'M':
            # Converte M para G dividindo por 1000
            numero /= 1000
            unidade = 'G'
            if numero.is_integer():  # Verifica se o número é inteiro
                numero = int(numero)  # Converte para inteiro se for
        return f"{numero}{unidade}"
    else:
        # Se não for encontrado um padrão válido, retorna a própria string
        return valor