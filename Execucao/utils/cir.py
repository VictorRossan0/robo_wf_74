import logging

def separar_cir_ponta(cir_completo):
    """
    Separa o código CIR e a ponta, caso estejam no formato 'CIR/PONTA'.
    
    CONFIGURAÇÃO FIXA: Sempre retorna "A" como ponta, independente do valor no Excel.

    Parâmetros:
    - cir_completo (str): Código completo no formato 'CIR/PONTA' ou apenas 'CIR'.

    Retorno:
    - tuple: (cir, "A") - sempre com ponta "A"
    """
    if '/' in cir_completo:
        cir_parte = cir_completo.split('/', 1)[0]  # Pega apenas a parte do CIR
        logging.info(f"CIR '{cir_parte}' - usando ponta fixa 'A'")
        return cir_parte, 'A'  # SEMPRE retorna "A" como ponta
    else:
        logging.info(f"CIR sem separador '/': '{cir_completo}' - usando ponta fixa 'A'")
        return cir_completo, 'A'  # SEMPRE retorna "A" como ponta