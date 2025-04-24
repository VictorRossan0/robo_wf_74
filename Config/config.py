import os
import mysql.connector
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configurações do banco de dados
DB_HOST = os.getenv("HOST")
DB_USER = os.getenv("USER_DATABASE")
DB_PASSWORD = os.getenv("PASSWORD_DATABASE")
DB_NAME = os.getenv("DATABASE")

def conectar_bd():
    """
    Estabelece uma conexão com o banco de dados MySQL.
    Retorna a conexão ativa e o cursor.
    """
    try:
        conexao = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conexao.cursor(dictionary=True)
        return conexao, cursor
    except mysql.connector.Error as err:
        print(f"Erro ao conectar ao banco de dados: {err}")
        return None, None

def obter_dados():
    """
    Obtém os dados da tabela relatorios74 do banco de dados.
    Retorna os registros encontrados ou uma lista vazia.
    """
    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        print("Erro ao conectar ao banco de dados.")
        return []
    
    try:
        query = """
            SELECT id, cod_cir_ponta, regional, cm, tecnologia, servico, 
                   designacao, obs, solid, 
                   velocidade, oe, modalidade, razao, cliente, cnpj, 
                   cc, cnl, contato, endereco, created_at 
            FROM relatorios74
            WHERE obs IS NULL OR obs = 'Faltando dado' OR obs = 'Alerta não previsto'
        """
        cursor.execute(query)
        dados = cursor.fetchall()
        return dados
    except mysql.connector.Error as err:
        print(f"Erro ao obter dados do banco: {err}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()

def atualizar_observacao(id, novaobs):
    """Atualiza a observação de um registro no banco de dados."""
    conexao, cursor = conectar_bd()

    if not conexao or not cursor:
        print("Erro: conexão inválida.")
        return

    try:
        query = "UPDATE relatorios74 SET obs = %s WHERE id = %s"
        valores = (novaobs, id)

        cursor.execute(query, valores)
        conexao.commit()

        print(f"Observação do ID {id} atualizada para: {novaobs}")

    except mysql.connector.Error as erro:
        print(f"Erro ao atualizar observação: {erro}")
    finally:
        cursor.close()
        conexao.close()
