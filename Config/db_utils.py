"""
Funções auxiliares para atualização do banco de dados.
Adapta o sistema existente para permitir atualização de campos específicos.
"""

import mysql.connector
import logging
from Config.config import conectar_bd


def atualizar_banco(cod_cir_ponta, campo, valor):
    """
    Atualiza um campo específico no banco de dados relatorios74.
    
    Args:
        cod_cir_ponta (str): Código CIR/Ponta para identificar o registro
        campo (str): Nome do campo a ser atualizado 
        valor (str): Novo valor para o campo
    
    Campos suportados:
        - razao: Razão social
        - cc: Conta corrente
        - cnpj: CNPJ
        - cnl: Centro de Negócio Local
        - endereco: Endereço completo
        - modalidade: Modalidade
        - velocidade: Velocidade
        - contato: Informações de contato
        - oe: Ordem de Engenharia/PT
        - solid: SOL-ID CLA
    """
    if not cod_cir_ponta or not campo:
        logging.error(f"Parâmetros inválidos - CIR: {cod_cir_ponta}, Campo: {campo}")
        return False
    
    # Mapeamento de campos para colunas da tabela
    campos_validos = {
        'razao': 'razao',
        'cc': 'cc', 
        'cnpj': 'cnpj',
        'cnl': 'cnl',
        'endereco': 'endereco',
        'modalidade': 'modalidade',
        'velocidade': 'velocidade',
        'contato': 'telefone',  # Assumindo que contato vai para coluna telefone
        'oe': 'oe',
        'solid': 'solid'
    }
    
    if campo not in campos_validos:
        logging.error(f"Campo não suportado: {campo}")
        return False
    
    coluna_db = campos_validos[campo]
    
    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        logging.error("Erro: conexão inválida para atualização do banco.")
        return False
    
    try:
        # Atualiza o campo específico baseado no cod_cir_ponta
        query = f"UPDATE relatorios74 SET {coluna_db} = %s, data_atualizacao = NOW() WHERE cod_cir_ponta = %s"
        valores = (valor, cod_cir_ponta)
        
        cursor.execute(query, valores)
        conexao.commit()
        
        if cursor.rowcount > 0:
            logging.info(f"Campo {campo} atualizado para '{valor}' no CIR {cod_cir_ponta}")
            print(f"✅ {campo.upper()} atualizado: {valor}")
            return True
        else:
            logging.warning(f"Nenhum registro encontrado para CIR: {cod_cir_ponta}")
            print(f"⚠️ CIR {cod_cir_ponta} não encontrado na base")
            return False
            
    except mysql.connector.Error as erro:
        logging.error(f"Erro MySQL ao atualizar {campo}: {erro}")
        print(f"❌ Erro ao atualizar {campo}: {erro}")
        return False
    except Exception as erro:
        logging.exception(f"Erro inesperado ao atualizar {campo}: {erro}")
        print(f"❌ Erro inesperado ao atualizar {campo}: {erro}")
        return False
    finally:
        cursor.close()
        conexao.close()


def atualizar_multiplos_campos(cod_cir_ponta, dados_dict):
    """
    Atualiza múltiplos campos de uma vez para melhor performance.
    
    Args:
        cod_cir_ponta (str): Código CIR/Ponta para identificar o registro
        dados_dict (dict): Dicionário com campos e valores a atualizar
        
    Exemplo:
        dados = {
            'razao': 'EMPRESA XYZ LTDA',
            'cnl': 'JPA', 
            'endereco': 'RUA DAS FLORES, 123'
        }
        atualizar_multiplos_campos('1234567/A', dados)
    """
    if not cod_cir_ponta or not dados_dict:
        logging.error("Parâmetros inválidos para atualização múltipla")
        return False
    
    campos_validos = {
        'razao': 'razao',
        'cc': 'cc',
        'cnpj': 'cnpj', 
        'cnl': 'cnl',
        'endereco': 'endereco',
        'modalidade': 'modalidade',
        'velocidade': 'velocidade',
        'contato': 'telefone',
        'oe': 'oe',
        'solid': 'solid'
    }
    
    # Filtra apenas campos válidos
    campos_para_atualizar = {}
    for campo, valor in dados_dict.items():
        if campo in campos_validos:
            campos_para_atualizar[campos_validos[campo]] = valor
        else:
            logging.warning(f"Campo ignorado (não suportado): {campo}")
    
    if not campos_para_atualizar:
        logging.error("Nenhum campo válido para atualizar")
        return False
    
    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        logging.error("Erro: conexão inválida para atualização múltipla.")
        return False
    
    try:
        # Constrói a query dinamicamente
        set_clauses = [f"{coluna} = %s" for coluna in campos_para_atualizar.keys()]
        query = f"UPDATE relatorios74 SET {', '.join(set_clauses)}, data_atualizacao = NOW() WHERE cod_cir_ponta = %s"
        
        # Valores na mesma ordem das colunas + cod_cir_ponta no final
        valores = list(campos_para_atualizar.values()) + [cod_cir_ponta]
        
        cursor.execute(query, valores)
        conexao.commit()
        
        if cursor.rowcount > 0:
            logging.info(f"Múltiplos campos atualizados no CIR {cod_cir_ponta}: {list(campos_para_atualizar.keys())}")
            print(f"✅ {len(campos_para_atualizar)} campos atualizados no CIR {cod_cir_ponta}")
            return True
        else:
            logging.warning(f"Nenhum registro encontrado para CIR: {cod_cir_ponta}")
            return False
            
    except mysql.connector.Error as erro:
        logging.error(f"Erro MySQL na atualização múltipla: {erro}")
        print(f"❌ Erro na atualização múltipla: {erro}")
        return False
    except Exception as erro:
        logging.exception(f"Erro inesperado na atualização múltipla: {erro}")
        print(f"❌ Erro inesperado na atualização múltipla: {erro}")
        return False
    finally:
        cursor.close()
        conexao.close()


def verificar_estrutura_tabela():
    """
    Verifica a estrutura da tabela relatorios74 para debug.
    Útil para identificar nomes corretos das colunas.
    """
    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        return
    
    try:
        cursor.execute("DESCRIBE relatorios74")
        colunas = cursor.fetchall()
        
        print("📊 === ESTRUTURA DA TABELA relatorios74 ===")
        for coluna in colunas:
            print(f"📋 {coluna[0]} - {coluna[1]} - {'NULL' if coluna[2] == 'YES' else 'NOT NULL'}")
        print("==========================================")
        
        return [coluna[0] for coluna in colunas]
        
    except Exception as erro:
        logging.error(f"Erro ao verificar estrutura da tabela: {erro}")
        return None
    finally:
        cursor.close()
        conexao.close()


if __name__ == "__main__":
    # Testa a verificação da estrutura
    print("🔍 Verificando estrutura da tabela...")
    colunas = verificar_estrutura_tabela()
    
    if colunas:
        print(f"✅ Encontradas {len(colunas)} colunas na tabela relatorios74")
    else:
        print("❌ Erro ao verificar estrutura da tabela")