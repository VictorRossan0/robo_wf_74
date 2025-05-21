import logging
from datetime import datetime

def verificar_data(cursor, conexao, data_str, id):
    """
    Verifica se a diferença entre a data fornecida e a data atual é maior que 2 dias.
    Se for, atualiza a observação no banco de dados.

    Parâmetros:
    - cursor: cursor do banco de dados.
    - conexao: conexão do banco de dados.
    - data_str: data no formato datetime ou string.
    - id: identificador do registro a ser atualizado.
    """
    if isinstance(data_str, datetime):
        data = data_str
    else:
        data_str = data_str.split()[0]
        data = datetime.strptime(data_str, "%Y-%m-%d")

    data_atual = datetime.now()
    diferenca_dias = (data_atual.date() - data.date()).days

    if diferenca_dias > 2:
        logging.info(f"ID {id}: A diferença é maior do que 2 dias. Atualizando observações no banco...")
        consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
        valores = ('WF já antigo prosseguir para o próximo', id)
        try:
            cursor.execute(consulta_sql, valores)
            conexao.commit()
            logging.info(f"Observação atualizada para o ID {id}.")
        except Exception as e:
            logging.exception(f"Erro ao atualizar observação para o ID {id}: {e}")
