import json
import os
import unicodedata
import logging
from selenium.webdriver.support.ui import Select  # Usado para manipular dropdowns no Selenium

def normalizar_texto(texto):
    """
    Remove espaços extras, converte para título e remove caracteres especiais.
    """
    texto_normalizado = texto.strip().title()
    texto_normalizado = ''.join(
        char for char in unicodedata.normalize('NFD', texto_normalizado)
        if unicodedata.category(char) != 'Mn'
    )
    return texto_normalizado

def obter_valor_cidade(uf, cidade):
    """
    Busca o valor correspondente à cidade no arquivo JSON da UF.

    Parâmetros:
    - uf (str): Unidade Federativa (ex: 'SP').
    - cidade (str): Nome da cidade.

    Retorno:
    - Valor correspondente à cidade para seleção no dropdown, ou None se não encontrado.
    """
    nome_arquivo = f'cidades_{uf}.json'
    caminho_arquivo = os.path.join('data', 'cidades', nome_arquivo)
    
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as file:
            cidades = json.load(file)
            logging.info(f"Arquivo para a UF '{uf}' encontrado.")
    except FileNotFoundError:
        logging.error(f"Arquivo para a UF '{uf}' não encontrado.")
        return None
    except Exception as e:
        logging.exception(f"Erro ao abrir o arquivo de cidades para UF '{uf}': {e}")
        return None

    cidade_normalizada = normalizar_texto(cidade)
    for nome_cidade, valor in cidades.items():
        if normalizar_texto(nome_cidade) == cidade_normalizada:
            return valor

    logging.warning(f"Não foi possível encontrar o valor para a cidade '{cidade}' na UF '{uf}'.")
    return None

def selecionar_cidade(elemento_cidade, uf, cidade):
    """
    Seleciona a cidade no elemento dropdown do Selenium, se possível.

    Parâmetros:
    - elemento_cidade: elemento Select do Selenium.
    - uf (str): Unidade Federativa.
    - cidade (str): Nome da cidade.
    """
    cidade_value = obter_valor_cidade(uf, cidade)

    if cidade_value:
        try:
            select_cidade = Select(elemento_cidade)
            select_cidade.select_by_value(cidade_value)
            logging.info(f"Cidade '{cidade}' selecionada com sucesso.")
        except Exception as e:
            logging.exception(f"Erro ao selecionar a cidade '{cidade}': {e}")
    else:
        logging.error(f"Não foi possível encontrar o valor para a cidade '{cidade}' na UF '{uf}'.")
