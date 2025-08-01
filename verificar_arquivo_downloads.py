"""
Script para verificar o arquivo cir_wf.xlsx em Downloads
"""

import pandas as pd
import os

def verificar_arquivo_downloads():
    """
    Verifica se o arquivo existe em Downloads e sua estrutura
    """
    arquivo_downloads = r"C:\Users\Hitss\Downloads\cir_wf.xlsx"
    arquivo_projeto = "cir_wf.xlsx"
    
    print("🔍 VERIFICANDO ARQUIVO EM DOWNLOADS\n")
    
    # Verifica se existe em Downloads
    if os.path.exists(arquivo_downloads):
        print(f"✅ Arquivo encontrado: {arquivo_downloads}")
        
        try:
            # Lê o arquivo
            df = pd.read_excel(arquivo_downloads)
            total_linhas = len(df)
            colunas = df.columns.tolist()
            
            print(f"📊 Total de registros: {total_linhas}")
            print(f"📋 Colunas encontradas ({len(colunas)}):")
            for i, col in enumerate(colunas, 1):
                print(f"  {i:2d}. {col}")
            
            # Verifica colunas obrigatórias
            colunas_obrigatorias = [
                'id', 'cir', 'regional', 'cm', 'tecnologia', 'servico',
                'designacao', 'obs', 'solid', 'velocidade', 'oe',
                'modalidade', 'razao', 'cliente', 'cnpj', 'cc', 'cnl',
                'contato', 'endereco', 'atividade_remota', 'pcl'
            ]
            
            colunas_faltantes = [col for col in colunas_obrigatorias if col not in colunas]
            colunas_extras = [col for col in colunas if col not in colunas_obrigatorias]
            
            print(f"\n📋 ANÁLISE DE COLUNAS:")
            if colunas_faltantes:
                print(f"❌ Colunas faltantes ({len(colunas_faltantes)}):")
                for col in colunas_faltantes:
                    print(f"   - {col}")
            else:
                print("✅ Todas as colunas obrigatórias estão presentes!")
            
            if colunas_extras:
                print(f"ℹ️  Colunas extras ({len(colunas_extras)}):")
                for col in colunas_extras:
                    print(f"   + {col}")
            
            # Mostra amostra dos dados
            print(f"\n📝 AMOSTRA DOS DADOS (primeiras 3 linhas):")
            for i in range(min(3, total_linhas)):
                linha = df.iloc[i]
                print(f"  Linha {i+1}: ID={linha.get('id', 'N/A')}, CIR={linha.get('cir', 'N/A')}, Cliente={linha.get('cliente', 'N/A')}")
            
            # Analisa estado das observações
            if 'obs' in colunas:
                obs_vazias = df['obs'].isna().sum() + (df['obs'] == '').sum()
                obs_preenchidas = total_linhas - obs_vazias
                
                print(f"\n📊 ESTADO DAS OBSERVAÇÕES:")
                print(f"   Vazias/Nulas: {obs_vazias}")
                print(f"   Preenchidas: {obs_preenchidas}")
                
                if obs_preenchidas > 0:
                    print(f"   Exemplos de observações preenchidas:")
                    obs_samples = df[~df['obs'].isna() & (df['obs'] != '')]['obs'].head(3)
                    for i, obs in enumerate(obs_samples, 1):
                        print(f"     {i}. {str(obs)[:50]}...")
            
            return True, colunas_faltantes, total_linhas
            
        except Exception as e:
            print(f"❌ Erro ao ler arquivo: {e}")
            return False, [], 0
    else:
        print(f"❌ Arquivo não encontrado: {arquivo_downloads}")
        return False, [], 0

def copiar_arquivo_para_projeto():
    """
    Copia o arquivo de Downloads para o diretório do projeto
    """
    import shutil
    
    arquivo_origem = r"C:\Users\Hitss\Downloads\cir_wf.xlsx"
    arquivo_destino = "cir_wf.xlsx"
    
    try:
        shutil.copy2(arquivo_origem, arquivo_destino)
        print(f"✅ Arquivo copiado para o diretório do projeto!")
        print(f"   Origem: {arquivo_origem}")
        print(f"   Destino: {os.path.abspath(arquivo_destino)}")
        return True
    except Exception as e:
        print(f"❌ Erro ao copiar arquivo: {e}")
        return False

if __name__ == "__main__":
    sucesso, colunas_faltantes, total_linhas = verificar_arquivo_downloads()
    
    if sucesso:
        if not colunas_faltantes:
            print(f"\n🎉 ARQUIVO VÁLIDO!")
            print(f"   ✅ Estrutura correta")
            print(f"   ✅ {total_linhas} registros encontrados")
            
            resposta = input(f"\n❓ Deseja copiar o arquivo para o diretório do projeto? (s/n): ")
            if resposta.lower() in ['s', 'sim', 'y', 'yes']:
                if copiar_arquivo_para_projeto():
                    print(f"\n🚀 PRONTO PARA USO!")
                    print(f"   Execute: python main.py")
                    print(f"   Para acompanhar: python guia_processo_finalizado.py")
        else:
            print(f"\n⚠️  ARQUIVO INCOMPLETO!")
            print(f"   Faltam {len(colunas_faltantes)} colunas obrigatórias")
            print(f"   Verifique se está usando o arquivo correto")
    else:
        print(f"\n💡 SUGESTÕES:")
        print(f"   1. Verifique se o arquivo está em: C:\\Users\\Hitss\\Downloads\\cir_wf.xlsx")
        print(f"   2. Verifique se o arquivo não está corrompido")
        print(f"   3. Ou copie manualmente para: {os.path.abspath('.')}")
