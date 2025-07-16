import cv2
import os
import glob
import shutil
import logging

logging.basicConfig(level=logging.INFO)

PASTA_LETRAS = 'letras'
PASTA_IDENTIFICADO = 'identificado'
PASTA_ORIGEM = 'Images'
EXTENSOES = ('.png', '.jpg', '.jpeg')

def limpar_e_criar_pasta(pasta):
    if os.path.exists(pasta):
        shutil.rmtree(pasta)
        logging.info(f"Conteúdo da pasta '{pasta}' removido com sucesso.")
    os.makedirs(pasta)
    logging.info(f"Pasta '{pasta}' criada com sucesso.")

def processar_imagem(arquivo, idx):
    imagem = cv2.imread(arquivo)
    if imagem is None:
        logging.warning(f"Não foi possível ler a imagem: {arquivo}")
        return

    imagem_gray = cv2.cvtColor(imagem, cv2.COLOR_RGB2GRAY)
    _, imagem_bin = cv2.threshold(imagem_gray, 128, 255, cv2.THRESH_BINARY_INV)
    contornos, _ = cv2.findContours(imagem_bin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    regiao_letras = []
    for i, contorno in enumerate(contornos, 1):
        (x, y, largura, altura) = cv2.boundingRect(contorno)
        area = cv2.contourArea(contorno)
        if area > 5.5:
            regiao_letras.append((x, y, largura, altura))
            logging.info(f"Contorno {i}: {(x, y, largura, altura)}")

    imagem_final = imagem_bin.copy()
    for i, retangulo in enumerate(regiao_letras, 1):
        x, y, largura, altura = retangulo
        imagem_letra = imagem_bin[y:y+altura+5, x:x+largura+5]
        nome_arquivo = f"{os.path.splitext(os.path.basename(arquivo))[0]}_letra{i}.png"
        cv2.imwrite(os.path.join(PASTA_LETRAS, nome_arquivo), imagem_letra)
        cv2.rectangle(imagem_final, (x, y), (x+largura+5, y+altura+5), (0, 255, 0), 1)
        logging.info(f"Letra salva: {os.path.join(PASTA_LETRAS, nome_arquivo)}")

    nome_arquivo_final = os.path.basename(arquivo)
    cv2.imwrite(os.path.join(PASTA_IDENTIFICADO, nome_arquivo_final), imagem_final)
    logging.info(f"Imagem identificada salva: {os.path.join(PASTA_IDENTIFICADO, nome_arquivo_final)}")

def main():
    limpar_e_criar_pasta(PASTA_LETRAS)
    limpar_e_criar_pasta(PASTA_IDENTIFICADO)

    arquivos = [f for f in glob.glob(f'{PASTA_ORIGEM}/*') if f.lower().endswith(EXTENSOES)]
    for idx, arquivo in enumerate(arquivos, 1):
        processar_imagem(arquivo, idx)

if __name__ == "__main__":
    main()
