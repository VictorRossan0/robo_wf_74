import re
from Config.endereco_config import EnderecoExtractor

# Teste específico do erro de grupo
extractor = EnderecoExtractor()

# Exemplo de texto de teste
texto_teste = """
AVENIDA GOIAS - GOIANIA - N° 1198 - - Bairro CENTRO Cidade - UF GO CEP 74766050
"""

try:
    resultado = extractor.extrair_endereco_especifico(None)  # Sem soup por enquanto
    print("Resultado:", resultado)
except Exception as e:
    print(f"Erro capturado: {e}")
    print(f"Tipo do erro: {type(e)}")
    
    # Vamos testar usando BeautifulSoup
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(texto_teste, 'html.parser')
    try:
        resultado2 = extractor.extrair_endereco_especifico(soup)
        print("Resultado com soup:", resultado2)
    except Exception as e2:
        print(f"Erro com soup: {e2}")
    
    # Vamos testar o padrão específico
    tipos_logradouro = [
        'RUA', 'AVENIDA', 'AV', 'PRAÇA', 'ALAMEDA', 'TRAVESSA', 'ESTRADA',
        'RODOVIA', 'PASSAGEM', 'LARGO', 'BECO', 'VIELA', 'CONJUNTO',
        'QUADRA', 'LOTEAMENTO', 'CONDOMINIO', 'VILA', 'SETOR'
    ]
    
    padrao_completo = re.compile(
        r'((?:' + '|'.join(tipos_logradouro) + r')\s+[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)\s*'
        r'-\s*([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)\s*'
        r'-\s*(?:N°|Nº)\s*(\d+)\s*'
        r'-\s*([^-]*?)\s*'
        r'-\s*Bairro\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+?)\s+'
        r'Cidade\s*([^U]*?)\s*'
        r'UF\s+([A-Z]{2})\s*'
        r'CEP\s*(\d{8})',
        re.IGNORECASE | re.MULTILINE
    )
    
    match = padrao_completo.search(texto_teste)
    if match:
        print(f"Match encontrado com {len(match.groups())} grupos")
        for i, group in enumerate(match.groups(), 1):
            print(f"Grupo {i}: {group}")
    else:
        print("Nenhum match encontrado")