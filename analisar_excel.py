"""
Script para processar arquivo Excel com muitos registros (4000+)
Executa em lotes para melhor performance e controle
"""

import os
import pandas as pd
from datetime import datetime
import logging

def analisar_arquivo_excel(arquivo_excel="cir_wf.xlsx"):
    """
    Analisa o arquivo Excel e fornece informações sobre os dados
    """
    print("📊 ANÁLISE DO ARQUIVO EXCEL")
    print("=" * 50)
    
    try:
        # Verifica se arquivo existe
        if not os.path.exists(arquivo_excel):
            print(f"❌ Arquivo não encontrado: {arquivo_excel}")
            return
        
        # Lê apenas as primeiras linhas para análise rápida
        df = pd.read_excel(arquivo_excel, nrows=5)
        df_completo = pd.read_excel(arquivo_excel)
        
        total_linhas = len(df_completo)
        colunas = list(df.columns)
        
        print(f"📁 Arquivo: {arquivo_excel}")
        print(f"📊 Total de registros: {total_linhas:,}")
        print(f"📋 Colunas encontradas: {len(colunas)}")
        
        # Verifica colunas obrigatórias
        colunas_obrigatorias = [
            'id', 'cir', 'regional', 'cm', 'tecnologia', 'servico',
            'designacao', 'obs', 'solid', 'velocidade', 'oe',
            'modalidade', 'razao', 'cliente', 'cnpj', 'cc', 'cnl',
            'contato', 'endereco', 'atividade_remota', 'pcl'
        ]
        
        colunas_faltantes = [col for col in colunas_obrigatorias if col not in colunas]
        colunas_extras = [col for col in colunas if col not in colunas_obrigatorias]
        
        if colunas_faltantes:
            print(f"❌ Colunas faltantes: {colunas_faltantes}")
        else:
            print("✅ Todas as colunas obrigatórias encontradas")
        
        if colunas_extras:
            print(f"ℹ️  Colunas extras encontradas: {colunas_extras}")
        
        # Estimativas de processamento
        print(f"\n⏱️  ESTIMATIVAS DE PROCESSAMENTO:")
        print(f"   50 casos:  ~25 minutos")
        print(f"  100 casos:  ~50 minutos") 
        print(f"  200 casos: ~100 minutos")
        print(f"  500 casos: ~250 minutos")
        print(f" {total_linhas:,} casos: ~{(total_linhas * 0.5):.0f} minutos ({(total_linhas * 0.5)/60:.1f} horas)")
        
        # Recomendações
        print(f"\n💡 RECOMENDAÇÕES:")
        if total_linhas <= 100:
            print(f"   ✅ Arquivo pequeno - processar tudo de uma vez")
            print(f"   📝 Configure: MAX_CASOS = {total_linhas}")
        elif total_linhas <= 500:
            print(f"   ⚠️  Arquivo médio - processar em lotes de 100-200")
            print(f"   📝 Configure: MAX_CASOS = 200")
        else:
            print(f"   🔥 Arquivo grande - processar em lotes de 200-500")
            print(f"   📝 Configure: MAX_CASOS = 500")
            print(f"   🔄 Executar {(total_linhas/500):.0f}x para processar tudo")
        
        # Exibe amostra dos dados
        print(f"\n📋 AMOSTRA DOS DADOS:")
        primeira_linha = df.iloc[0]
        print(f"   ID: {primeira_linha.get('id', 'N/A')}")
        print(f"   CIR: {primeira_linha.get('cir', 'N/A')}")
        print(f"   Regional: {primeira_linha.get('regional', 'N/A')}")
        print(f"   Cliente: {primeira_linha.get('cliente', 'N/A')}")
        
        return {
            'total_linhas': total_linhas,
            'colunas_ok': len(colunas_faltantes) == 0,
            'recomendacao_lote': min(500, max(100, total_linhas // 10))
        }
        
    except Exception as e:
        print(f"❌ Erro ao analisar arquivo: {e}")
        return None


def sugerir_configuracao(total_linhas):
    """
    Sugere configuração ideal baseada no tamanho do arquivo
    """
    if total_linhas <= 50:
        return 50, 1
    elif total_linhas <= 200:
        return 100, 2
    elif total_linhas <= 1000:
        return 200, 5
    else:
        return 500, (total_linhas // 500) + 1


if __name__ == "__main__":
    # Analisa o arquivo
    resultado = analisar_arquivo_excel("cir_wf.xlsx")
    
    if resultado and resultado['colunas_ok']:
        print(f"\n🚀 COMO EXECUTAR:")
        print(f"   1. Ajuste MAX_CASOS no main.py: {resultado['recomendacao_lote']}")
        print(f"   2. Execute: python main.py")
        print(f"   3. Acompanhe os logs: tail -f log.txt")
        print(f"\n✅ Sistema pronto para processar {resultado['total_linhas']:,} registros!")
    else:
        print(f"\n❌ Corrija as colunas faltantes antes de executar")
