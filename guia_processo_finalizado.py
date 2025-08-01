"""
🎯 GUIA DE USO: Processamento com "Processo finalizado"

Esta funcionalidade permite processar arquivos Excel grandes em lotes,
marcando registros concluídos como "Processo finalizado" e ignorando-os
em execuções futuras.

=== COMO FUNCIONA ===

1. 📁 FILTRAGEM AUTOMÁTICA:
   - Sistema ignora linhas com obs = "Processo finalizado"
   - Processa apenas registros com obs vazio, nulo ou com erro
   - Mostra estatísticas: total, processados, pendentes

2. 💾 SALVAMENTO NO EXCEL:
   - Quando um registro é processado com sucesso -> salva "Processo finalizado"
   - Quando há erro -> salva a mensagem de erro específica
   - Todas as alterações são salvas diretamente no arquivo Excel

3. 🔄 PROCESSAMENTO EM LOTES:
   - Configure MAX_CASOS no main.py para controlar quantos registros processar por vez
   - Execute novamente para processar o próximo lote
   - Sistema automaticamente continua de onde parou

=== EXEMPLO DE USO ===

1. Arquivo com 4000 registros:
   - Configure MAX_CASOS = 100 no main.py
   - Execute: python main.py
   - Resultado: Processa primeiros 100 registros pendentes

2. Segunda execução:
   - Execute novamente: python main.py
   - Resultado: Processa próximos 100 registros (ignora os 100 já finalizados)

3. Continue até processar todos os 4000 registros

=== VANTAGENS ===

✅ Nunca perde progresso (salva no Excel)
✅ Pode parar e continuar a qualquer momento
✅ Não reprocessa registros já concluídos
✅ Economiza tempo em arquivos grandes
✅ Fácil acompanhamento do progresso

=== CONFIGURAÇÃO PARA 4000+ REGISTROS ===

No arquivo main.py, ajuste a linha:
    MAX_CASOS = 100  # Processa 100 por vez (recomendado)

Para arquivos menores:
    MAX_CASOS = None  # Processa todos de uma vez
"""

import pandas as pd
from Config.excel_reader import obter_dados_excel

def analisar_progresso(arquivo_excel="cir_wf.xlsx"):
    """
    Analisa o progresso do processamento no arquivo Excel
    """
    try:
        df = pd.read_excel(arquivo_excel)
        total = len(df)
        
        # Conta registros finalizados
        finalizados = len(df[df['obs'].astype(str).str.contains('Processo finalizado', na=False)])
        
        # Conta registros com erro
        com_erro = len(df[
            (~df['obs'].isna()) & 
            (df['obs'] != '') & 
            (~df['obs'].astype(str).str.contains('Processo finalizado', na=False))
        ])
        
        # Conta registros pendentes
        pendentes = total - finalizados - com_erro
        
        print(f"📊 ANÁLISE DE PROGRESSO - {arquivo_excel}")
        print(f"┌─────────────────────────────────┐")
        print(f"│ Total de registros: {total:>11} │")
        print(f"│ ✅ Finalizados:     {finalizados:>11} │")
        print(f"│ ❌ Com erro:        {com_erro:>11} │")
        print(f"│ ⏳ Pendentes:       {pendentes:>11} │")
        print(f"└─────────────────────────────────┘")
        print(f"📈 Progresso: {(finalizados/total)*100:.1f}% concluído")
        
        if pendentes > 0:
            print(f"💡 Execute 'python main.py' para processar os próximos registros")
        else:
            print(f"🎉 Todos os registros foram processados!")
            
        return {
            'total': total,
            'finalizados': finalizados,
            'com_erro': com_erro,
            'pendentes': pendentes
        }
        
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {arquivo_excel}")
        return None
    except Exception as e:
        print(f"❌ Erro ao analisar arquivo: {e}")
        return None

def demonstrar_funcionamento():
    """
    Demonstra como a funcionalidade funciona
    """
    print("🔍 DEMONSTRAÇÃO DO FUNCIONAMENTO\n")
    
    # Analisa o arquivo de teste
    if pd.io.common.file_exists('teste_processo_finalizado.xlsx'):
        print("📁 Analisando arquivo de teste:")
        analisar_progresso('teste_processo_finalizado.xlsx')
        
        # Mostra amostra dos dados
        print("\n📋 Amostra dos dados:")
        dados = obter_dados_excel('teste_processo_finalizado.xlsx', limite=10)
        
        if dados:
            print("Registros que seriam processados:")
            for i, dado in enumerate(dados[:3], 1):
                print(f"  {i}. ID: {dado['id']}, CIR: {dado['cod_cir_ponta']}, Status: '{dado['obs']}'")
        else:
            print("  Nenhum registro pendente para processar!")
    
    # Verifica arquivo real
    print(f"\n📁 Verificando arquivo real (cir_wf.xlsx):")
    if pd.io.common.file_exists('cir_wf.xlsx'):
        analisar_progresso('cir_wf.xlsx')
    else:
        print("❌ Arquivo cir_wf.xlsx não encontrado")
        print("💡 Coloque seu arquivo Excel com o nome 'cir_wf.xlsx' no diretório do projeto")

if __name__ == "__main__":
    print(__doc__)
    demonstrar_funcionamento()
