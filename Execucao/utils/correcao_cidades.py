"""
CORREÇÃO DE MAPEAMENTO DE CIDADES
Resolve erros de cidade com nomes mal formatados como "JARDIM Cidade GOIANIA"
"""
import logging
import re

def normalizar_nome_cidade(nome_cidade):
    """
    Normaliza nomes de cidades mal formatados
    
    Args:
        nome_cidade: Nome original da cidade
        
    Returns:
        str: Nome normalizado da cidade
    """
    if not nome_cidade:
        return nome_cidade
    
    nome_original = nome_cidade
    nome_normalizado = nome_cidade.strip()
    
    # Padrões de correção conhecidos
    correcoes = {
        # Padrão: "JARDIM Cidade GOIANIA" -> "GOIANIA"
        r'JARDIM Cidade (.+)': r'\1',
        
        # Padrão: "CENTRO CIDADE SAO PAULO" -> "SAO PAULO"  
        r'CENTRO CIDADE (.+)': r'\1',
        
        # Padrão: "BAIRRO Cidade NOME" -> "NOME"
        r'[A-Z]+ Cidade (.+)': r'\1',
        
        # Remove duplicações
        r'(\w+)\s+\1': r'\1',
        
        # Remove palavras genéricas no início
        r'^(CIDADE|MUNICIPIO|DISTRITO)\s+(.+)': r'\2',
    }
    
    # Aplicar correções
    for padrao, substituicao in correcoes.items():
        nome_normalizado = re.sub(padrao, substituicao, nome_normalizado, flags=re.IGNORECASE)
    
    # Limpeza final
    nome_normalizado = ' '.join(nome_normalizado.split())  # Remove espaços extras
    nome_normalizado = nome_normalizado.upper()  # Padroniza em maiúsculo
    
    if nome_normalizado != nome_original:
        logging.info(f"🗺️ Cidade normalizada: '{nome_original}' -> '{nome_normalizado}'")
    
    return nome_normalizado

def corrigir_cidades_conhecidas(nome_cidade, uf):
    """
    Correções específicas para cidades conhecidas com problemas
    
    Args:
        nome_cidade: Nome da cidade
        uf: Estado
        
    Returns:
        str: Nome corrigido
    """
    correcoes_especificas = {
        'GO': {
            'JARDIM Cidade GOIANIA': 'GOIANIA',
            'JARDIM CIDADE GOIANIA': 'GOIANIA',
            'CENTRO GOIANIA': 'GOIANIA',
        },
        'SP': {
            'CENTRO CIDADE SAO PAULO': 'SAO PAULO',
            'JARDIM SAO PAULO': 'SAO PAULO',
        },
        'RJ': {
            'CENTRO RIO DE JANEIRO': 'RIO DE JANEIRO',
        }
    }
    
    if uf in correcoes_especificas:
        return correcoes_especificas[uf].get(nome_cidade, nome_cidade)
    
    return nome_cidade

async def buscar_cidade_com_fallback(elemento_cidade, uf, cidade_original):
    """
    Busca cidade com estratégias de fallback para nomes problemáticos
    
    Args:
        elemento_cidade: Elemento select da cidade
        uf: Estado
        cidade_original: Nome original da cidade
        
    Returns:
        bool: True se conseguiu selecionar a cidade
    """
    try:
        # Primeira tentativa: nome original
        try:
            await elemento_cidade.select_option(label=cidade_original)
            logging.info(f"✅ Cidade selecionada (original): {cidade_original}")
            return True
        except:
            pass
        
        # Segunda tentativa: nome corrigido
        cidade_corrigida = corrigir_cidades_conhecidas(cidade_original, uf)
        if cidade_corrigida != cidade_original:
            try:
                await elemento_cidade.select_option(label=cidade_corrigida)
                logging.info(f"✅ Cidade selecionada (corrigida): {cidade_corrigida}")
                return True
            except:
                pass
        
        # Terceira tentativa: nome normalizado
        cidade_normalizada = normalizar_nome_cidade(cidade_original)
        if cidade_normalizada != cidade_original:
            try:
                await elemento_cidade.select_option(label=cidade_normalizada)
                logging.info(f"✅ Cidade selecionada (normalizada): {cidade_normalizada}")
                return True
            except:
                pass
        
        # Quarta tentativa: busca parcial
        try:
            # Pega a palavra principal (última palavra geralmente é o nome da cidade)
            palavras = cidade_normalizada.split()
            if len(palavras) > 1:
                palavra_principal = palavras[-1]
                
                # Busca por opções que contenham a palavra principal
                opcoes = await elemento_cidade.evaluate("""
                    (select) => Array.from(select.options).map(option => ({
                        value: option.value,
                        text: option.textContent
                    }))
                """)
                
                for opcao in opcoes:
                    if palavra_principal.lower() in opcao['text'].lower():
                        await elemento_cidade.select_option(value=opcao['value'])
                        logging.info(f"✅ Cidade selecionada (busca parcial): {opcao['text']}")
                        return True
        except Exception as e:
            logging.debug(f"Busca parcial falhou: {e}")
        
        logging.error(f"❌ Não foi possível selecionar cidade '{cidade_original}' em {uf}")
        return False
        
    except Exception as e:
        logging.error(f"Erro geral na seleção de cidade: {e}")
        return False

# Mapeamento de cidades problemáticas conhecidas
CIDADES_PROBLEMATICAS = {
    'GO': {
        'JARDIM Cidade GOIANIA': 'GOIANIA',
        'JARDIM CIDADE GOIANIA': 'GOIANIA',
    },
    'SP': {
        'CENTRO CIDADE SAO PAULO': 'SAO PAULO',
    },
    'RJ': {
        'CENTRO RIO DE JANEIRO': 'RIO DE JANEIRO',
    }
}

def obter_cidade_corrigida(uf, cidade):
    """
    Obtém o nome correto da cidade a partir do mapeamento
    
    Args:
        uf: Estado
        cidade: Nome da cidade original
        
    Returns:
        str: Nome corrigido da cidade
    """
    if uf in CIDADES_PROBLEMATICAS:
        return CIDADES_PROBLEMATICAS[uf].get(cidade, cidade)
    
    return normalizar_nome_cidade(cidade)
