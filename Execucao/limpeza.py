import os
import logging

def limpar_diretorio(caminho_diretorio):
    """
    Remove todos os arquivos do diretório especificado.
    """
    if not os.path.exists(caminho_diretorio):
        logging.warning(f"Diretório {caminho_diretorio} não existe.")
        return
    for arquivo in os.listdir(caminho_diretorio):
        caminho_arquivo = os.path.join(caminho_diretorio, arquivo)
        try:
            if os.path.isfile(caminho_arquivo):
                os.unlink(caminho_arquivo)
                logging.info(f"Arquivo removido: {caminho_arquivo}")
        except Exception as e:
            logging.error(f"Erro ao excluir {caminho_arquivo}: {e}")

def limpar_pycache():
    """
    Remove todos os arquivos do diretório __pycache__.
    """
    caminho_pycache = '__pycache__'
    limpar_diretorio(caminho_pycache)