#Corrigindo a data
from datetime import datetime, timedelta
import logging

def corrigir_data(data_str):
    """
    Corrige e converte uma string de data para objeto datetime.
    Se a conversão falhar, tenta adicionar hora e um dia.

    Parâmetros:
    - data_str (str): Data no formato "%Y-%m-%d" ou "%Y-%m-%d %H:%M:%S".

    Retorno:
    - datetime: Objeto datetime corrigido.
    """
    try:
        data = datetime.strptime(data_str, "%Y-%m-%d")
    except ValueError:
        try:
            data_str += " 00:00:00"
            data = datetime.strptime(data_str, "%Y-%m-%d %H:%M:%S")
            data += timedelta(days=1)
        except Exception as e:
            logging.exception(f"Erro ao corrigir data '{data_str}': {e}")
            return None
    return data