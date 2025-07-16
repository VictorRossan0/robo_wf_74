import imutils
import cv2
import numpy as np


def resize_to_fit(image, width, height):
    """
    Redimensiona uma imagem para caber em um tamanho específico, mantendo proporção e preenchendo bordas.
    :param image: imagem a ser redimensionada (np.ndarray)
    :param width: largura desejada em pixels
    :param height: altura desejada em pixels
    :return: imagem redimensionada
    """
    try:
        if not isinstance(image, np.ndarray):
            raise ValueError("A entrada não é uma imagem válida (np.ndarray).")

        (h, w) = image.shape[:2]

        if w > h:
            image = imutils.resize(image, width=width)
        else:
            image = imutils.resize(image, height=height)

        padW = int((width - image.shape[1]) / 2.0)
        padH = int((height - image.shape[0]) / 2.0)

        image = cv2.copyMakeBorder(image, padH, padH, padW, padW, cv2.BORDER_REPLICATE)
        image = cv2.resize(image, (width, height))

        return image
    except Exception as e:
        print(f"Erro ao redimensionar imagem: {e}")
        return None