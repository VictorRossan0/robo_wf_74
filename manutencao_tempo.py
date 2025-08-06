#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para manutenção dos dados de tempo de execução.
Permite limpar dados antigos, corrigir inconsistências e gerar relatórios.
"""

import sys
import os
from datetime import datetime, timedelta

# Adicionar o diretório pai ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Config.config import conectar_bd
import logging


def limpar_tempos_antigos(dias=90):
    """
    Remove registros de tempo de execução mais antigos que X dias.
    
    Parâmetros:
    - dias (int): Número de dias para manter os dados (padrão: 90)
    
    Retorna:
    - int: Número de registros afetados
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return 0

        data_limite = datetime.now() - timedelta(days=dias)
        
        # Apenas limpar o tempo de execução, não os registros completos
        query = """
        UPDATE relatorios74 
        SET tempo_execucao = NULL,
            data_inicio_processamento = NULL,
            data_fim_processamento = NULL
        WHERE data_atualizacao < %s 
        AND tempo_execucao IS NOT NULL
        """
        
        cursor.execute(query, (data_limite,))
        registros_afetados = cursor.rowcount
        conexao.commit()
        
        logging.info(f"Limpeza de tempos antigos: {registros_afetados} registros limpos")
        return registros_afetados
        
    except Exception as e:
        logging.error(f"Erro ao limpar tempos antigos: {e}")
        if conexao:
            conexao.rollback()
        return 0
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def identificar_inconsistencias():
    """
    Identifica possíveis inconsistências nos dados de tempo.
    
    Retorna:
    - dict: Relatório de inconsistências encontradas
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return {}

        inconsistencias = {}
        
        # 1. Tempos negativos
        cursor.execute("SELECT COUNT(*) as count FROM relatorios74 WHERE tempo_execucao < 0")
        inconsistencias['tempos_negativos'] = cursor.fetchone()['count']
        
        # 2. Tempos muito altos (mais de 1 hora = 3600 segundos)
        cursor.execute("SELECT COUNT(*) as count FROM relatorios74 WHERE tempo_execucao > 3600")
        inconsistencias['tempos_muito_altos'] = cursor.fetchone()['count']
        
        # 3. Registros com tempo mas sem datas de processamento
        cursor.execute("""
        SELECT COUNT(*) as count 
        FROM relatorios74 
        WHERE tempo_execucao IS NOT NULL 
        AND (data_inicio_processamento IS NULL OR data_fim_processamento IS NULL)
        """)
        inconsistencias['sem_datas_processamento'] = cursor.fetchone()['count']
        
        # 4. Datas inconsistentes (fim antes do início)
        cursor.execute("""
        SELECT COUNT(*) as count 
        FROM relatorios74 
        WHERE data_inicio_processamento IS NOT NULL 
        AND data_fim_processamento IS NOT NULL
        AND data_fim_processamento < data_inicio_processamento
        """)
        inconsistencias['datas_inconsistentes'] = cursor.fetchone()['count']
        
        return inconsistencias
        
    except Exception as e:
        logging.error(f"Erro ao identificar inconsistências: {e}")
        return {}
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def corrigir_inconsistencias():
    """
    Corrige inconsistências identificadas nos dados de tempo.
    
    Retorna:
    - dict: Relatório de correções realizadas
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return {}

        correcoes = {}
        
        # 1. Corrigir tempos negativos (definir como NULL)
        cursor.execute("""
        UPDATE relatorios74 
        SET tempo_execucao = NULL,
            data_inicio_processamento = NULL,
            data_fim_processamento = NULL
        WHERE tempo_execucao < 0
        """)
        correcoes['tempos_negativos_corrigidos'] = cursor.rowcount
        
        # 2. Corrigir tempos muito altos (mais de 1 hora - provavelmente erro)
        cursor.execute("""
        UPDATE relatorios74 
        SET tempo_execucao = NULL,
            data_inicio_processamento = NULL,
            data_fim_processamento = NULL
        WHERE tempo_execucao > 3600
        """)
        correcoes['tempos_altos_corrigidos'] = cursor.rowcount
        
        # 3. Corrigir datas inconsistentes
        cursor.execute("""
        UPDATE relatorios74 
        SET data_inicio_processamento = NULL,
            data_fim_processamento = NULL
        WHERE data_inicio_processamento IS NOT NULL 
        AND data_fim_processamento IS NOT NULL
        AND data_fim_processamento < data_inicio_processamento
        """)
        correcoes['datas_inconsistentes_corrigidas'] = cursor.rowcount
        
        conexao.commit()
        
        total_correcoes = sum(correcoes.values())
        logging.info(f"Correção de inconsistências: {total_correcoes} registros corrigidos")
        
        return correcoes
        
    except Exception as e:
        logging.error(f"Erro ao corrigir inconsistências: {e}")
        if conexao:
            conexao.rollback()
        return {}
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def gerar_relatorio_completo():
    """
    Gera um relatório completo do status dos dados de tempo.
    """
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            return

        print("=" * 70)
        print("📋 RELATÓRIO DE STATUS - DADOS DE TEMPO DE EXECUÇÃO")
        print("=" * 70)
        
        # Estatísticas gerais
        cursor.execute("SELECT COUNT(*) as total FROM relatorios74")
        total_registros = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as com_tempo FROM relatorios74 WHERE tempo_execucao IS NOT NULL")
        com_tempo = cursor.fetchone()['com_tempo']
        
        cursor.execute("SELECT COUNT(*) as sem_tempo FROM relatorios74 WHERE tempo_execucao IS NULL")
        sem_tempo = cursor.fetchone()['sem_tempo']
        
        percentual_com_tempo = (com_tempo / total_registros * 100) if total_registros > 0 else 0
        
        print(f"📊 ESTATÍSTICAS GERAIS:")
        print(f"   • Total de registros: {total_registros:,}")
        print(f"   • Com tempo de execução: {com_tempo:,} ({percentual_com_tempo:.1f}%)")
        print(f"   • Sem tempo de execução: {sem_tempo:,}")
        print()
        
        # Dados por período
        cursor.execute("""
        SELECT 
            DATE(data_atualizacao) as data,
            COUNT(*) as casos_processados,
            AVG(tempo_execucao) as tempo_medio
        FROM relatorios74 
        WHERE tempo_execucao IS NOT NULL 
        AND data_atualizacao >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        GROUP BY DATE(data_atualizacao)
        ORDER BY data DESC
        """)
        
        dados_recentes = cursor.fetchall()
        
        if dados_recentes:
            print(f"📅 ÚLTIMOS 7 DIAS:")
            print("-" * 50)
            for item in dados_recentes:
                data = item['data']
                casos = item['casos_processados']
                tempo_medio = item['tempo_medio'] or 0
                print(f"   {data}: {casos:>3} casos | TMT: {tempo_medio:>6.1f}s")
        
        print()
        
        # Identificar inconsistências
        inconsistencias = identificar_inconsistencias()
        if any(inconsistencias.values()):
            print(f"⚠️  INCONSISTÊNCIAS IDENTIFICADAS:")
            for tipo, quantidade in inconsistencias.items():
                if quantidade > 0:
                    nome_tipo = tipo.replace('_', ' ').title()
                    print(f"   • {nome_tipo}: {quantidade}")
            print()
        else:
            print("✅ Nenhuma inconsistência identificada!")
            print()
        
        print("=" * 70)
        
    except Exception as e:
        logging.error(f"Erro ao gerar relatório: {e}")
        print(f"❌ Erro ao gerar relatório: {e}")
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()


def main():
    """Função principal do script de manutenção."""
    print("🔧 MANUTENÇÃO DE DADOS DE TEMPO - ROBÔ WF74")
    
    try:
        while True:
            print("\nEscolha uma opção:")
            print("1. 📋 Gerar relatório de status")
            print("2. 🔍 Identificar inconsistências")
            print("3. ✨ Corrigir inconsistências")
            print("4. 🗑️  Limpar dados antigos")
            print("5. 👋 Sair")
            
            opcao = input("\nDigite sua opção (1-5): ").strip()
            
            if opcao == "1":
                gerar_relatorio_completo()
                
            elif opcao == "2":
                print("\n🔍 Identificando inconsistências...")
                inconsistencias = identificar_inconsistencias()
                
                if any(inconsistencias.values()):
                    print("\n⚠️  Inconsistências encontradas:")
                    for tipo, quantidade in inconsistencias.items():
                        if quantidade > 0:
                            nome_tipo = tipo.replace('_', ' ').title()
                            print(f"   • {nome_tipo}: {quantidade}")
                else:
                    print("\n✅ Nenhuma inconsistência encontrada!")
                    
            elif opcao == "3":
                confirmacao = input("\n⚠️  Deseja corrigir as inconsistências? (s/N): ").lower()
                if confirmacao == 's':
                    print("\n✨ Corrigindo inconsistências...")
                    correcoes = corrigir_inconsistencias()
                    
                    if any(correcoes.values()):
                        print("\n✅ Correções realizadas:")
                        for tipo, quantidade in correcoes.items():
                            if quantidade > 0:
                                nome_tipo = tipo.replace('_', ' ').title()
                                print(f"   • {nome_tipo}: {quantidade}")
                    else:
                        print("\n✅ Nenhuma correção necessária!")
                else:
                    print("Operação cancelada.")
                    
            elif opcao == "4":
                dias = input("\n🗑️  Quantos dias manter? (padrão: 90): ").strip()
                try:
                    dias = int(dias) if dias else 90
                    if dias <= 0:
                        print("❌ Número de dias deve ser positivo!")
                        continue
                        
                    confirmacao = input(f"\n⚠️  Deseja limpar dados anteriores a {dias} dias? (s/N): ").lower()
                    if confirmacao == 's':
                        registros_limpos = limpar_tempos_antigos(dias)
                        print(f"\n✅ {registros_limpos} registros de tempo foram limpos.")
                    else:
                        print("Operação cancelada.")
                        
                except ValueError:
                    print("❌ Número de dias inválido!")
                    
            elif opcao == "5":
                print("\n👋 Saindo...")
                break
                
            else:
                print("❌ Opção inválida!")
                
    except KeyboardInterrupt:
        print("\n\n👋 Manutenção cancelada pelo usuário.")
    except Exception as e:
        print(f"\n❌ Erro durante a manutenção: {e}")
        logging.error(f"Erro no script de manutenção: {e}")


if __name__ == "__main__":
    main()
