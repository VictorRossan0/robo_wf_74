import os
import mysql.connector
from dotenv import load_dotenv
import logging
# Garante que o arquivo de log seja criado em UTF-8, evitando mistura de encodings antigos
log_path = "log.txt"
if os.path.exists(log_path):
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            f.read()
    except UnicodeDecodeError:
        # Se o arquivo não estiver em UTF-8, renomeia para backup e cria novo
        os.rename(log_path, log_path + ".bak")
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write("")

# Configuração do logger com suporte UTF-8
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="log.txt",
    encoding="utf-8",
    filemode="a"
)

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
        logging.error(f"Erro ao conectar ao banco de dados: {err}")
        return None, None

def obter_dados(obs_filtros=None, limite=500):
    """
    Obtém os dados da tabela relatorios74 do banco de dados, com filtragem específica e limite de registros.

    Parâmetros:
    - obs_filtros (list): Lista de valores para filtrar o campo 'obs'. 
                          Exemplo: ['Faltando dado', 'Alerta não previsto'].
                          Se None, utiliza os valores padrão.
    - limite (int): Número máximo de registros a serem retornados. Default é 500.

    Retorna:
    - Uma lista de registros encontrados ou uma lista vazia em caso de erro.
    """
    obs_filtros = obs_filtros or ['Faltando dado', 'Alerta não previsto']

    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            logging.error("Erro ao conectar ao banco de dados.")
            return []

        query = f"""
            SELECT id, cod_cir_ponta, regional, cm, tecnologia, servico, 
                designacao, obs, solid, 
                velocidade, oe, modalidade, razao, cliente, cnpj, 
                cc, cnl, contato, endereco, created_at 
            FROM relatorios74
            WHERE (obs IS NULL OR obs IN ({', '.join(['%s'] * len(obs_filtros))}))
            LIMIT %s
        """

        # Adiciona o limite como último parâmetro da query
        cursor.execute(query, obs_filtros + [limite])
        dados = cursor.fetchall()
        logging.info(f"{len(dados)} registros encontrados.")
        return dados

    except mysql.connector.Error as err:
        logging.error(f"Erro de banco de dados: {err}")
        return []
    except Exception as err:
        logging.exception(f"Erro inesperado: {err}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def atualizar_observacao(id, novaobs):
    """
    Atualiza a observação de um registro no banco de dados.

    Parâmetros:
    - id (int): ID do registro a ser atualizado.
    - novaobs (str): Novo texto da observação.

    Exemplo:
        atualizar_observacao(123, "Processo finalizado com sucesso.")
    """
    if not id:
        logging.error("ID inválido para atualização da observação.")
        return

    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        logging.error("Erro: conexão inválida.")
        return

    try:
        query = "UPDATE relatorios74 SET obs = %s, data_atualizacao = NOW() WHERE id = %s"
        valores = (novaobs, id)
        cursor.execute(query, valores)
        conexao.commit()
        logging.info(f"Observação do ID {id} atualizada para: {novaobs}")
    except mysql.connector.Error as erro:
        logging.error(f"Erro ao atualizar observação: {erro}")
    except Exception as erro:
        logging.exception(f"Erro inesperado ao atualizar observação: {erro}")
    finally:
        cursor.close()
        conexao.close()


def atualizar_tempo_execucao(id, tempo_execucao):
    """
    Atualiza o tempo de execução de um registro no banco de dados.

    Parâmetros:
    - id (int): ID do registro a ser atualizado.
    - tempo_execucao (float): Tempo de execução em segundos.

    Exemplo:
        atualizar_tempo_execucao(123, 45.67)
    """
    if not id:
        logging.error("ID inválido para atualização do tempo de execução.")
        return

    if tempo_execucao is None or tempo_execucao < 0:
        logging.error("Tempo de execução inválido.")
        return

    conexao, cursor = conectar_bd()
    if not conexao or not cursor:
        logging.error("Erro: conexão inválida.")
        return

    try:
        query = "UPDATE relatorios74 SET tempo_execucao = %s, data_atualizacao = NOW() WHERE id = %s"
        valores = (tempo_execucao, id)
        
        cursor.execute(query, valores)
        conexao.commit()
        logging.info(f"Tempo de execução do ID {id} atualizado para: {tempo_execucao:.2f} segundos")
    except mysql.connector.Error as erro:
        logging.error(f"Erro ao atualizar tempo de execução: {erro}")
    except Exception as erro:
        logging.exception(f"Erro inesperado ao atualizar tempo de execução: {erro}")
    finally:
        cursor.close()
        conexao.close()
