#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para análise do Tempo Médio de Tratamento (TMT) dos casos processados.
Este script permite visualizar estatísticas de performance do robô.
"""

import sys
import os
from datetime import datetime, timedelta

# Adicionar o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Config.config import obter_tempo_medio_execucao, conectar_bd
import logging


def exibir_estatisticas_completas(data_inicio=None, data_fim=None):
    """
    Exibe estatísticas completas de tempo de execução.
    
    Parâmetros:
    - data_inicio (str, opcional): Data de início no formato 'YYYY-MM-DD'
    - data_fim (str, opcional): Data de fim no formato 'YYYY-MM-DD'
    """
    print("=" * 70)
    print("📊 ANÁLISE DO TEMPO MÉDIO DE TRATAMENTO (TMT)")
    print("=" * 70)
    
    # Obter estatísticas
    stats = obter_tempo_medio_execucao(data_inicio, data_fim)
    
    if not stats or stats.get('total_casos', 0) == 0:
        print("❌ Nenhum dado de tempo de execução encontrado no período especificado.")
        return
    
    # Exibir período
    if data_inicio or data_fim:
        periodo = f"Período: {data_inicio or 'início'} até {data_fim or 'hoje'}"
    else:
        periodo = "Período: Todos os registros"
    
    print(f"📅 {periodo}")
    print("-" * 70)
    
    # Estatísticas principais
    total_casos = stats['total_casos']
    tempo_medio = stats['tempo_medio']
    tempo_minimo = stats['tempo_minimo']
    tempo_maximo = stats['tempo_maximo']
    tempo_total = stats['tempo_total']
    
    print(f"📈 ESTATÍSTICAS GERAIS:")
    print(f"   • Total de casos processados: {total_casos:,}")
    print(f"   • Tempo total de processamento: {tempo_total:.2f} segundos ({tempo_total/3600:.2f} horas)")
    print()
    
    print(f"⏱️  TEMPOS DE EXECUÇÃO:")
    print(f"   • Tempo Médio (TMT): {tempo_medio:.2f} segundos ({tempo_medio/60:.2f} minutos)")
    print(f"   • Tempo Mínimo: {tempo_minimo:.2f} segundos")
    print(f"   • Tempo Máximo: {tempo_maximo:.2f} segundos ({tempo_maximo/60:.2f} minutos)")
    print()
    
    # Classificação de performance
    if tempo_medio <= 30:
        performance = "🚀 EXCELENTE"
    elif tempo_medio <= 60:
        performance = "✅ BOM"
    elif tempo_medio <= 120:
        performance = "⚠️  MÉDIO"
    else:
        performance = "🔴 PRECISA MELHORAR"
    
    print(f"🏆 CLASSIFICAÇÃO DE PERFORMANCE: {performance}")
    
    # Projeções
    if total_casos > 0:
        print()
        print(f"📊 PROJEÇÕES:")
        casos_por_hora = 3600 / tempo_medio if tempo_medio > 0 else 0
        casos_por_dia = casos_por_hora * 8  # 8 horas de trabalho
        print(f"   • Capacidade por hora: ~{casos_por_hora:.0f} casos")
        print(f"   • Capacidade por dia (8h): ~{casos_por_dia:.0f} casos")
    
    print("=" * 70)


def obter_estatisticas_detalhadas():
    """
    Obtém estatísticas detalhadas incluindo distribuição por faixas de tempo.
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return {}

        # Query para distribuição por faixas de tempo
        query = """
        SELECT 
            CASE 
                WHEN tempo_execucao <= 30 THEN '0-30s'
                WHEN tempo_execucao <= 60 THEN '31-60s'
                WHEN tempo_execucao <= 120 THEN '1-2min'
                WHEN tempo_execucao <= 300 THEN '2-5min'
                WHEN tempo_execucao <= 600 THEN '5-10min'
                ELSE '10min+'
            END as faixa_tempo,
            COUNT(*) as quantidade,
            AVG(tempo_execucao) as tempo_medio_faixa
        FROM relatorios74 
        WHERE tempo_execucao IS NOT NULL
        GROUP BY faixa_tempo
        ORDER BY MIN(tempo_execucao)
        """
        
        cursor.execute(query)
        return cursor.fetchall()
        
    except Exception as e:
        logging.error(f"Erro ao obter estatísticas detalhadas: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def exibir_distribuicao_tempos():
    """
    Exibe a distribuição dos tempos de execução por faixas.
    """
    distribuicao = obter_estatisticas_detalhadas()
    
    if not distribuicao:
        print("❌ Não foi possível obter dados de distribuição.")
        return
    
    print("\n📊 DISTRIBUIÇÃO DE TEMPOS POR FAIXAS:")
    print("-" * 50)
    
    total_casos = sum(item['quantidade'] for item in distribuicao)
    
    for item in distribuicao:
        faixa = item['faixa_tempo']
        quantidade = item['quantidade']
        tempo_medio = item['tempo_medio_faixa']
        percentual = (quantidade / total_casos) * 100 if total_casos > 0 else 0
        
        # Criar barra visual
        barra_tamanho = int(percentual / 2)  # Cada '#' representa 2%
        barra = '#' * barra_tamanho
        
        print(f"   {faixa:>8}: {quantidade:>4} casos ({percentual:>5.1f}%) |{barra:<25}| Média: {tempo_medio:.1f}s")


def main():
    """Função principal do script de análise de TMT."""
    print("🤖 ANÁLISE DE PERFORMANCE - ROBÔ WF74")
    
    try:
        # Menu de opções
        print("\nEscolha uma opção:")
        print("1. Estatísticas de hoje")
        print("2. Estatísticas de ontem") 
        print("3. Estatísticas dos últimos 7 dias")
        print("4. Estatísticas dos últimos 30 dias")
        print("5. Estatísticas personalizadas (inserir datas)")
        print("6. Estatísticas gerais (todos os dados)")
        
        opcao = input("\nDigite sua opção (1-6): ").strip()
        
        hoje = datetime.now().date()
        
        if opcao == "1":
            # Hoje
            data_inicio = data_fim = str(hoje)
            exibir_estatisticas_completas(data_inicio, data_fim)
            
        elif opcao == "2":
            # Ontem
            ontem = hoje - timedelta(days=1)
            data_inicio = data_fim = str(ontem)
            exibir_estatisticas_completas(data_inicio, data_fim)
            
        elif opcao == "3":
            # Últimos 7 dias
            data_inicio = str(hoje - timedelta(days=7))
            data_fim = str(hoje)
            exibir_estatisticas_completas(data_inicio, data_fim)
            
        elif opcao == "4":
            # Últimos 30 dias
            data_inicio = str(hoje - timedelta(days=30))
            data_fim = str(hoje)
            exibir_estatisticas_completas(data_inicio, data_fim)
            
        elif opcao == "5":
            # Personalizado
            print("\nInsira as datas no formato YYYY-MM-DD (ex: 2025-08-01)")
            data_inicio = input("Data de início (ou Enter para começar do início): ").strip()
            data_fim = input("Data de fim (ou Enter para até hoje): ").strip()
            
            data_inicio = data_inicio if data_inicio else None
            data_fim = data_fim if data_fim else None
            
            exibir_estatisticas_completas(data_inicio, data_fim)
            
        elif opcao == "6":
            # Todos os dados
            exibir_estatisticas_completas()
            
        else:
            print("❌ Opção inválida!")
            return
        
        # Sempre mostrar distribuição por faixas
        exibir_distribuicao_tempos()
        
    except KeyboardInterrupt:
        print("\n\n👋 Análise cancelada pelo usuário.")
    except Exception as e:
        print(f"\n❌ Erro durante a análise: {e}")
        logging.error(f"Erro no script de análise TMT: {e}")


if __name__ == "__main__":
    main()
