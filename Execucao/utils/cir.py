import logging

def separar_cir_ponta(cir_completo):
    """
    Separa o código CIR e a ponta, caso estejam no formato 'CIR/PONTA'.

    Parâmetros:
    - cir_completo (str): Código completo no formato 'CIR/PONTA' ou apenas 'CIR'.

    Retorno:
    - tuple: (cir, ponta) se possível, ou (cir_completo, '') se não houver separador.
    """
    if '/' in cir_completo:
        return cir_completo.split('/', 1)  # Separa em duas partes
    else:
        logging.warning(f"Valor inesperado em CIR: '{cir_completo}'")
        return cir_completo, ''