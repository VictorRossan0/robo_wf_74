import json
import os
import unicodedata
from selenium.webdriver.support.ui import Select  # Usado para manipular dropdowns no Selenium

def normalizar_texto(texto):
    # Remove espaços extras e converte para título (cada palavra começa com maiúscula)
    texto_normalizado = texto.strip().title()
    
    # Remove caracteres especiais
    texto_normalizado = ''.join(
        char for char in unicodedata.normalize('NFD', texto_normalizado)
        if unicodedata.category(char) != 'Mn'
    )
    return texto_normalizado

def obter_valor_cidade(uf, cidade):
    # Constrói o caminho para o arquivo .json da UF
    nome_arquivo = f'cidades_{uf}.json'
    caminho_arquivo = os.path.join('data', 'cidades', nome_arquivo)
    
    # Carrega o JSON com os valores das cidades
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as file:
            cidades = json.load(file)
            print(f"Arquivo para a UF '{uf}' encontrado.")
    except FileNotFoundError:
        print(f"Arquivo para a UF '{uf}' não encontrado.")
        return None

    # Normaliza a cidade para ignorar maiúsculas/minúsculas, espaços extras e caracteres especiais
    cidade_normalizada = normalizar_texto(cidade)
    
    # Busca o valor correspondente para a cidade normalizada
    for nome_cidade, valor in cidades.items():
        if normalizar_texto(nome_cidade) == cidade_normalizada:
            return valor
    
    print(f"Não foi possível encontrar o valor para a cidade '{cidade}' na UF '{uf}'.")
    return None

def selecionar_cidade(elemento_cidade, uf, cidade):
    # Obtém o valor da cidade usando a função que você definiu
    cidade_value = obter_valor_cidade(uf, cidade)

    if cidade_value:  # Se o valor foi encontrado
        select_cidade = Select(elemento_cidade)
        select_cidade.select_by_value(cidade_value)
        print(f"Cidade '{cidade}' selecionada com sucesso.")
    else:
        print(f"Não foi possível encontrar o valor para a cidade '{cidade}' na UF '{uf}'.")
