import cv2
import os
import numpy as np
import pickle
from imutils import paths
from keras.models import load_model
from helpers import resize_to_fit
import logging

logging.basicConfig(level=logging.INFO)

def processar_imagem_captcha(arquivo, modelo, rotulo_para_numero):
    try:
        imagem = cv2.imread(arquivo)
        imagem = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
        _, imagem = cv2.threshold(imagem, 128, 255, cv2.THRESH_BINARY_INV)
        contornos, _ = cv2.findContours(imagem, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        regiao_letras = []
        for contorno in contornos:
            (x, y, largura, altura) = cv2.boundingRect(contorno)
            area = cv2.contourArea(contorno)
            if area > 5.5:
                regiao_letras.append((x, y, largura, altura))
        regiao_letras = sorted(regiao_letras, key=lambda x: x[0])
        previsao = []
        for retangulo in regiao_letras:
            x, y, largura, altura = retangulo
            imagem_letra = imagem[y:y+altura+5, x:x+largura+5]
            imagem_letra = resize_to_fit(imagem_letra, 20, 20)
            imagem_letra = np.expand_dims(imagem_letra, axis=2)
            imagem_letra = np.expand_dims(imagem_letra, axis=0)
            letra_prevista = modelo.predict(imagem_letra)
            letra_prevista = np.argmax(letra_prevista)
            letra_prevista = list(rotulo_para_numero.keys())[list(rotulo_para_numero.values()).index(letra_prevista)]
            previsao.append(letra_prevista)
        texto_previsao = "".join(previsao)
        logging.info(f"Arquivo: {arquivo} | Previsão: {texto_previsao}")
        return texto_previsao
    except Exception as e:
        logging.error(f"Erro ao processar {arquivo}: {e}")
        return None

def quebrar_captcha():
    try:
        with open('Database/rotulos_modelo.dat', 'rb') as arquivo_pickle:
            rotulo_para_numero = pickle.load(arquivo_pickle)
        modelo = load_model("Database/modelo_treinado.hdf5")
    except Exception as e:
        logging.error(f"Erro ao carregar modelo ou rótulos: {e}")
        return

    arquivos = list(paths.list_files("Images"))
    resultados = []
    for arquivo in arquivos:
        resultado = processar_imagem_captcha(arquivo, modelo, rotulo_para_numero)
        if resultado:
            resultados.append(resultado)
    return resultados

if __name__ == "__main__":
    quebrar_captcha()