# Função para converter M em G

import re
import logging

def converter_para_G(valor):
    """
    Converte valores de Mbps para Gbps, se aplicável.

    Parâmetros:
    - valor (str): Valor de velocidade, ex: '1000M', '2G'.

    Retorno:
    - str: Valor convertido para G (ex: '1G'), ou valor original se não aplicável.
    """
    try:
        resultado = re.match(r'(\d+)([MG])', valor)
        if resultado:
            numero, unidade = resultado.groups()
            numero = int(numero)
            if unidade == 'M':
                numero /= 1000
                unidade = 'G'
                if numero.is_integer():
                    numero = int(numero)
            return f"{numero}{unidade}"
        else:
            return valor
    except Exception as e:
        logging.exception(f"Erro ao converter valor '{valor}' para G: {e}")
        return valor