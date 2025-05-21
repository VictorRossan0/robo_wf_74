# Função para esperar imagens

import time
import pyautogui
import logging

def esperar_pela_imagem(caminho_imagem, confidence=0.8, intervalo_espera=1, tentativas_maximas=30):
    """
    Espera até que uma imagem apareça na tela, usando pyautogui.

    Parâmetros:
    - caminho_imagem (str): Caminho do arquivo da imagem a ser localizada.
    - confidence (float): Nível de confiança para o match da imagem (padrão 0.8).
    - intervalo_espera (int): Intervalo em segundos entre as tentativas.
    - tentativas_maximas (int): Número máximo de tentativas.

    Retorno:
    - tuple: Coordenadas (x, y) do centro da imagem encontrada, ou None se não encontrada.
    """
    tentativas = 0

    while tentativas < tentativas_maximas:
        try:
            posicao = pyautogui.locateCenterOnScreen(caminho_imagem, confidence=confidence, grayscale=True)
            if posicao:
                logging.info(f"Imagem encontrada na tentativa {tentativas + 1}.")
                return posicao
        except Exception as e:
            logging.warning(f"Erro ao procurar imagem: {e}")

        time.sleep(intervalo_espera)
        tentativas += 1
        logging.info(f"Tentativa {tentativas}: Imagem não encontrada, tentando novamente...")

    logging.error("Imagem não encontrada após o limite de tentativas.")
    return None