import re

def separar_cir_ponta(cir_completo):
    # Usa expressão regular para separar CIR e ponta
    padrao = r'(\d+)\s*(.*)'
    resultado = re.match(padrao, cir_completo)
    if resultado:
        cir_separado = resultado.group(1)
        ponta_separado = resultado.group(2).lstrip('/')
        return cir_separado, ponta_separado
    return cir_completo, ponta_separado