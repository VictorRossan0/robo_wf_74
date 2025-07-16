import cv2
import os
import numpy as np
import pickle
from imutils import paths
from keras.utils import to_categorical
from sklearn.model_selection import train_test_split
from keras.models import Sequential
from keras.layers import Conv2D, MaxPooling2D
from keras.layers import Flatten, Dense
from helpers import resize_to_fit
import logging

logging.basicConfig(level=logging.INFO)

def carregar_dados(pasta_base_imagens):
    dados = []
    rotulos = []
    rotulo_para_numero = {rotulo: i for i, rotulo in enumerate(os.listdir(pasta_base_imagens))}
    logging.info(f"Mapeamento rótulo para número: {rotulo_para_numero}")

    imagens = list(paths.list_images(pasta_base_imagens))
    for arquivo in imagens:
        rotulo = os.path.basename(os.path.dirname(arquivo))
        numero_rotulo = rotulo_para_numero[rotulo]
        imagem = cv2.imread(arquivo)
        if imagem is None:
            logging.warning(f"Não foi possível ler a imagem: {arquivo}")
            continue
        imagem = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
        imagem = resize_to_fit(imagem, 20, 20)
        imagem = np.expand_dims(imagem, axis=2)
        rotulos.append(numero_rotulo)
        dados.append(imagem)
    return np.array(dados, dtype="float") / 255, np.array(rotulos), rotulo_para_numero

def treinar_e_salvar_modelo(dados, rotulos, rotulo_para_numero, modelo_path, rotulos_path):
    if len(dados) == 0 or len(rotulos) == 0:
        logging.error("Dados ou rótulos estão vazios. Abortando treinamento.")
        return

    numero_classes = len(rotulo_para_numero)
    rotulos = to_categorical(rotulos, numero_classes)
    X_train, X_test, Y_train, Y_test = train_test_split(dados, rotulos, test_size=0.25, random_state=0)

    with open(rotulos_path, 'wb') as arquivo_pickle:
        pickle.dump(rotulo_para_numero, arquivo_pickle)
        logging.info(f"Rótulos salvos em: {rotulos_path}")

    modelo = Sequential()
    modelo.add(Conv2D(20, (5, 5), padding="same", input_shape=(20, 20, 1), activation="relu"))
    modelo.add(MaxPooling2D(pool_size=(2, 2), strides=(2, 2)))
    modelo.add(Conv2D(50, (5, 5), padding="same", activation="relu"))
    modelo.add(MaxPooling2D(pool_size=(2, 2), strides=(2, 2)))
    modelo.add(Flatten())
    modelo.add(Dense(500, activation="relu"))
    modelo.add(Dense(numero_classes, activation="softmax"))

    modelo.compile(loss="categorical_crossentropy", optimizer="adam", metrics=["accuracy"])

    logging.info(f"Training the model: X_train shape: {X_train.shape}, Y_train shape: {Y_train.shape}")
    modelo.fit(X_train, Y_train, validation_data=(X_test, Y_test), batch_size=26, epochs=10, verbose=1)

    modelo.save(modelo_path)
    logging.info(f"Modelo salvo em: {modelo_path}")

if __name__ == "__main__":
    pasta_base_imagens = "base_numeros_letras"
    modelo_path = "Database/modelo_treinado.hdf5"
    rotulos_path = "Database/rotulos_modelo.dat"

    dados, rotulos, rotulo_para_numero = carregar_dados(pasta_base_imagens)
    treinar_e_salvar_modelo(dados, rotulos, rotulo_para_numero, modelo_path, rotulos_path)
