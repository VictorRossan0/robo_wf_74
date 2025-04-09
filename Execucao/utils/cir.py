import re

def separar_cir_ponta(cir_completo):
    if '/' in cir_completo:
        return cir_completo.split('/', 1)  # Separa em duas partes
    else:
        # Caso muito raro, mas ainda evita erro
        print(f"[Aviso] Valor inesperado em CIR: '{cir_completo}'")
        return cir_completo, ''