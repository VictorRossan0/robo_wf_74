import os
import time
import openpyxl

# Espera até que o arquivo esteja disponível
def aguardar_arquivo(caminho_arquivo):
    while not os.path.exists(caminho_arquivo):
        print("Aguardando o arquivo estar disponível...")
        time.sleep(1)

# Carrega o Excel e limpa os dados
def carregar_excel(caminho_arquivo):
    workbook = openpyxl.load_workbook(caminho_arquivo)
    sheet = workbook.active
    for row in sheet.iter_rows():
        for cell in row:
            cell.value = "" if cell.value is None else str(cell.value)
    return sheet
