#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exemplo de uso da funcionalidade de salvamento de tempo de execução.
Este script demonstra como usar a função atualizar_tempo_execucao.
"""

import sys
import os
from datetime import datetime

# Adicionar o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Config.config import atualizar_tempo_execucao, conectar_bd
import time


def exemplo_medicao_tempo():
    """
    Exemplo de como medir e salvar tempo de execução de um processo.
    """
    print("🔄 Exemplo de Medição de Tempo")
    print("-" * 40)
    
    # Primeiro, vamos verificar se existe algum registro na tabela para usar como teste
    id_teste = obter_id_para_teste()
    
    if not id_teste:
        print("❌ Nenhum registro encontrado na tabela para teste.")
        print("💡 Certifique-se de que existem dados na tabela relatorios74.")
        return
    
    print(f"📋 Usando ID para teste: {id_teste}")
    
    # 1. Iniciar medição de tempo
    tempo_inicio = time.time()
    data_inicio = datetime.fromtimestamp(tempo_inicio)
    
    print(f"⏱️  Início: {data_inicio.strftime('%H:%M:%S')}")
    
    # 2. Simular processamento (substitua pela sua lógica real)
    print("🔄 Simulando processamento...")
    tempo_simulacao = 2.5  # Simula 2.5 segundos de processamento
    time.sleep(tempo_simulacao)
    
    # 3. Finalizar medição
    tempo_fim = time.time()
    data_fim = datetime.fromtimestamp(tempo_fim)
    tempo_execucao = tempo_fim - tempo_inicio
    
    print(f"✅ Fim: {data_fim.strftime('%H:%M:%S')}")
    print(f"⏱️  Tempo total: {tempo_execucao:.2f} segundos")
    
    # 4. Salvar no banco de dados
    try:
        atualizar_tempo_execucao(id_teste, tempo_execucao)
        print(f"💾 Tempo salvo no banco para ID {id_teste}")
        
        # Verificar se foi salvo corretamente
        tempo_salvo = verificar_tempo_salvo(id_teste)
        if tempo_salvo:
            print(f"✅ Confirmado: Tempo {tempo_salvo:.2f}s salvo corretamente no banco")
        else:
            print("⚠️  Não foi possível confirmar o salvamento")
            
    except Exception as e:
        print(f"❌ Erro ao salvar: {e}")
    
    print()


def obter_id_para_teste():
    """
    Obtém um ID válido da tabela para usar nos testes.
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return None
        
        # Busca o primeiro registro disponível
        cursor.execute("SELECT id FROM relatorios74 LIMIT 1")
        resultado = cursor.fetchone()
        
        if resultado:
            return resultado['id']
        else:
            return None
            
    except Exception as e:
        print(f"Erro ao buscar ID para teste: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def verificar_tempo_salvo(id_teste):
    """
    Verifica se o tempo foi salvo corretamente no banco.
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return None
        
        cursor.execute("SELECT tempo_execucao FROM relatorios74 WHERE id = %s", (id_teste,))
        resultado = cursor.fetchone()
        
        if resultado and resultado['tempo_execucao'] is not None:
            return float(resultado['tempo_execucao'])
        else:
            return None
            
    except Exception as e:
        print(f"Erro ao verificar tempo salvo: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def verificar_estrutura_banco():
    """
    Verifica se a coluna tempo_execucao existe na tabela.
    """
    print("🔍 Verificando estrutura do banco de dados")
    print("-" * 40)
    
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            print("❌ Erro de conexão com o banco")
            return False
        
        # Verificar se a coluna existe
        cursor.execute("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_DEFAULT
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'relatorios74' 
            AND COLUMN_NAME = 'tempo_execucao'
        """)
        
        resultado = cursor.fetchone()
        
        if resultado:
            print("✅ Coluna 'tempo_execucao' encontrada!")
            print(f"   • Tipo: {resultado['DATA_TYPE']}")
            print(f"   • Permite NULL: {resultado['IS_NULLABLE']}")
            print(f"   • Valor padrão: {resultado['COLUMN_DEFAULT']}")
            return True
        else:
            print("❌ Coluna 'tempo_execucao' não encontrada!")
            print("� Execute o script SQL para criar a coluna:")
            print("   mysql -u usuario -p database < adicionar_coluna_tempo.sql")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao verificar estrutura: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def mostrar_exemplos_consulta():
    """
    Mostra exemplos de como consultar os dados de tempo posteriormente.
    """
    print("📊 Exemplos de Consultas SQL para TMT")
    print("-" * 40)
    
    exemplos = [
        {
            "titulo": "Ver últimos casos com tempo",
            "sql": """SELECT id, cod_cir_ponta, tempo_execucao, data_atualizacao 
FROM relatorios74 
WHERE tempo_execucao IS NOT NULL 
ORDER BY data_atualizacao DESC 
LIMIT 10;"""
        },
        {
            "titulo": "TMT do dia atual",
            "sql": """SELECT 
    COUNT(*) as total_casos,
    AVG(tempo_execucao) as tempo_medio_segundos,
    AVG(tempo_execucao)/60 as tempo_medio_minutos
FROM relatorios74 
WHERE DATE(data_atualizacao) = CURDATE() 
AND tempo_execucao IS NOT NULL;"""
        },
        {
            "titulo": "TMT por dia (últimos 7 dias)",
            "sql": """SELECT 
    DATE(data_atualizacao) as data,
    COUNT(*) as casos,
    AVG(tempo_execucao) as tmt_segundos
FROM relatorios74 
WHERE data_atualizacao >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
AND tempo_execucao IS NOT NULL
GROUP BY DATE(data_atualizacao)
ORDER BY data DESC;"""
        }
    ]
    
    for i, exemplo in enumerate(exemplos, 1):
        print(f"{i}. {exemplo['titulo']}:")
        print(f"```sql")
        print(exemplo['sql'])
        print("```\n")


def main():
    """
    Função principal com exemplos de uso da funcionalidade de tempo.
    """
    print("🚀 TESTE DA FUNCIONALIDADE DE TEMPO DE EXECUÇÃO")
    print("=" * 55)
    
    try:
        # 1. Verificar estrutura do banco
        if not verificar_estrutura_banco():
            return
        
        print()
        
        # 2. Testar medição e salvamento
        exemplo_medicao_tempo()
        
        # 3. Mostrar exemplos de consultas
        mostrar_exemplos_consulta()
        
        print("✅ Teste concluído com sucesso!")
        print("\n💡 Próximos passos:")
        print("   • A funcionalidade já está integrada no consulta.py")
        print("   • Execute o robô normalmente para coletar dados reais")
        print("   • Use as consultas SQL mostradas para analisar o TMT")
        
    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")


if __name__ == "__main__":
    main()
