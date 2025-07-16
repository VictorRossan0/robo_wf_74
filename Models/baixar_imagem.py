from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import requests
from PIL import Image
from io import BytesIO
import os
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)

def obter_data_dia_anterior():
    ontem = datetime.now() - timedelta(days=1)
    return ontem.strftime("%d%m%Y")

def obter_data_modificacao_arquivo(caminho_arquivo):
    data_modificacao = datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))
    return data_modificacao.strftime("%d%m%Y")

def inicializar_contador(caminho_contador):
    try:
        with open(caminho_contador, 'r') as file:
            return int(file.read())
    except FileNotFoundError:
        return 0

def salvar_contador(caminho_contador, contador):
    with open(caminho_contador, 'w') as file:
        file.write(str(contador))

def baixar_imagem(url, caminho_local, contador):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        imagem = Image.open(BytesIO(response.content))
        caminho_completo = f"{caminho_local}{contador}.png"
        imagem.save(caminho_completo)
        logging.info(f"Imagem salva em: {caminho_completo}")
        return True
    except Exception as e:
        logging.error(f"Erro ao baixar ou salvar imagem: {e}")
        return False

def remover_imagens_dia_anterior(diretorio, data_dia_anterior):
    for arquivo in os.listdir(diretorio):
        caminho_arquivo = os.path.join(diretorio, arquivo)
        if os.path.isfile(caminho_arquivo) and arquivo.lower().endswith(('.png', '.jpg', '.jpeg')):
            if obter_data_modificacao_arquivo(caminho_arquivo) == data_dia_anterior:
                os.remove(caminho_arquivo)
                logging.info(f"Imagem do dia anterior removida: {caminho_arquivo}")

# Caminho do diretório de imagens
caminho_diretorio_images = "Images"
os.makedirs(caminho_diretorio_images, exist_ok=True)
caminho_contador = os.path.join(caminho_diretorio_images, 'contador.txt')

contador = inicializar_contador(caminho_contador)
data_dia_anterior = obter_data_dia_anterior()

remover_imagens_dia_anterior(caminho_diretorio_images, data_dia_anterior)

# Exemplo de uso:
# url = "https://exemplo.com/imagem.png"
# baixar_imagem(url, os.path.join(caminho_diretorio_images, "imagem_"), contador)
# contador += 1
# salvar_contador(caminho_contador, contador)