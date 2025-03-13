#Corrigindo a data
from datetime import datetime, timedelta

def corrigir_data(data_str):
    try:
        data = datetime.strptime(data_str, "%Y-%m-%d")
    except ValueError:
        # Se a conversão falhar, tente corrigir a data adicionando um dia
        data_str += " 00:00:00"  # Adicionando uma hora para tornar a conversão possível
        data = datetime.strptime(data_str, "%Y-%m-%d %H:%M:%S")
        data += timedelta(days=1)  # Adicionando um dia
    return data