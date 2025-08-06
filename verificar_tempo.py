#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificação rápida dos dados de tempo salvos no banco.
"""

import sys
import os

# Adicionar o diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Config.config import conectar_bd

def verificar_dados_tempo():
    """Verifica os dados de tempo salvos no banco."""
    print("🔍 Verificando dados de tempo no banco...")
    
    conexao, cursor = None, None
    try:
        conexao, cursor = conectar_bd()
        if not conexao or not cursor:
            print("❌ Erro de conexão")
            return
        
        # Buscar registros com tempo de execução
        cursor.execute("""
            SELECT id, cod_cir_ponta, tempo_execucao, data_atualizacao 
            FROM relatorios74 
            WHERE tempo_execucao IS NOT NULL 
            ORDER BY data_atualizacao DESC 
            LIMIT 5
        """)
        
        resultados = cursor.fetchall()
        
        if resultados:
            print("✅ Registros encontrados com tempo de execução:")
            for r in resultados:
                print(f"   ID {r['id']}: {r['cod_cir_ponta']} - {r['tempo_execucao']}s - {r['data_atualizacao']}")
        else:
            print("❌ Nenhum registro encontrado com tempo de execução")
        
        # Contar total de registros com tempo
        cursor.execute("SELECT COUNT(*) as total FROM relatorios74 WHERE tempo_execucao IS NOT NULL")
        total = cursor.fetchone()['total']
        print(f"\n📊 Total de registros com tempo: {total}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()

if __name__ == "__main__":
    verificar_dados_tempo()
