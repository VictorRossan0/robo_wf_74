import logging
import os
import shutil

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

def limpar_todos_pycache(diretorio_inicial='.'):
    """
    Remove todos os arquivos e pastas __pycache__ recursivamente a partir do diretório inicial.
    
    Args:
        diretorio_inicial (str): Diretório onde a busca por __pycache__ começa. Padrão é o diretório atual.
    """
    for root, dirs, files in os.walk(diretorio_inicial):
        for dir_name in dirs:
            if dir_name == '__pycache__':
                caminho_pycache = os.path.join(root, dir_name)
                try:
                    shutil.rmtree(caminho_pycache)  # Remove o diretório e todo o seu conteúdo
                    print(f"Removido: {caminho_pycache}")
                except Exception as e:
                    print(f"Erro ao remover {caminho_pycache}: {e}")