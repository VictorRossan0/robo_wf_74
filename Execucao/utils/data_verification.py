from datetime import datetime

def verificar_data(cursor, conexao, data_str, id):
    # Data
    if isinstance(data_str, datetime):
        data = data_str
    else:
        data_str = data_str.split()[0]
        data = datetime.strptime(data_str, "%Y-%m-%d")

    # Obter a data atual
    data_atual = datetime.now()

    # Calcular a diferença em dias
    diferenca_dias = (data_atual - data).days

    # Verificar se a diferença é maior do que 2 dias
    if diferenca_dias > 2:
        print("A diferença é maior do que 2 dias. Atualizando observações...")
        consulta_sql = "UPDATE consulta_cir SET obs = %s WHERE id = %s"
        valores = ('WF já antigo prosseguir para o próximo', id)
        cursor.execute(consulta_sql, valores)
        conexao.commit()
