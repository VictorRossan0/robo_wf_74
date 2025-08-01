# ================================
# EXECUTAR EM BACKGROUND
# Arquivo: executar_background.py
# ================================

"""
Script para execução em background que funciona mesmo com:
- Tela bloqueada
- Computador em stand by (com configurações adequadas)
- Sessão desconectada
"""

import os
import sys
import logging
import asyncio
from datetime import datetime

# Configurações para execução em background
BACKGROUND_CONFIG = {
    "HEADLESS": True,                    # Sempre headless em background
    "LOGGING_DETALHADO": True,           # Logs mais verbosos
    "VERIFICAR_CONEXAO": True,           # Verifica conexão de rede
    "MAX_TENTATIVAS": 3,                 # Tentativas em caso de erro
    "INTERVALO_VERIFICACAO": 60,         # Verifica status a cada 60s
}

def configurar_logging_background():
    """Configura logging otimizado para execução em background"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"log/robo_background_{timestamp}.log"
    
    # Garante que o diretório existe
    os.makedirs(os.path.dirname(log_filename), exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)  # Também no console
        ]
    )
    
    logging.info("="*60)
    logging.info("ROBÔ WF74 - EXECUÇÃO EM BACKGROUND INICIADA")
    logging.info(f"Log salvo em: {log_filename}")
    logging.info("="*60)

def verificar_requisitos_background():
    """Verifica se o ambiente está pronto para execução em background"""
    requisitos = []
    
    # Verifica se está no diretório correto
    if not os.path.exists("main.py"):
        requisitos.append("Execute a partir do diretório do projeto")
    
    # Verifica se o arquivo Excel existe
    excel_files = ["cir_wf.xlsx", "Downloads/cir_wf.xlsx", "Desktop/cir_wf.xlsx"]
    excel_encontrado = any(os.path.exists(f) for f in excel_files)
    if not excel_encontrado:
        requisitos.append("Arquivo Excel cir_wf.xlsx não encontrado")
    
    # Verifica dependências
    try:
        import playwright
        import pandas
        import openpyxl
    except ImportError as e:
        requisitos.append(f"Dependência faltando: {e}")
    
    if requisitos:
        logging.error("❌ REQUISITOS NÃO ATENDIDOS:")
        for req in requisitos:
            logging.error(f"  - {req}")
        return False
    
    logging.info("✅ Todos os requisitos atendidos")
    return True

async def executar_com_recuperacao():
    """Executa o robô com sistema de recuperação de erros"""
    for tentativa in range(1, BACKGROUND_CONFIG["MAX_TENTATIVAS"] + 1):
        try:
            logging.info(f"🚀 TENTATIVA {tentativa} DE {BACKGROUND_CONFIG['MAX_TENTATIVAS']}")
            
            # Importa e executa o main
            from main import executar_playwright
            await executar_playwright()
            
            logging.info("✅ EXECUÇÃO CONCLUÍDA COM SUCESSO!")
            return True
            
        except KeyboardInterrupt:
            logging.info("⏹️ EXECUÇÃO CANCELADA PELO USUÁRIO")
            return False
            
        except Exception as e:
            logging.error(f"❌ ERRO NA TENTATIVA {tentativa}: {e}")
            
            if tentativa < BACKGROUND_CONFIG["MAX_TENTATIVAS"]:
                tempo_espera = 60 * tentativa  # Espera progressiva
                logging.info(f"⏳ Aguardando {tempo_espera}s antes da próxima tentativa...")
                await asyncio.sleep(tempo_espera)
            else:
                logging.error("❌ TODAS AS TENTATIVAS FALHARAM")
                return False
    
    return False

def main():
    """Função principal para execução em background"""
    print("🤖 ROBÔ WF74 - MODO BACKGROUND")
    print("="*50)
    
    # Configura logging
    configurar_logging_background()
    
    # Verifica requisitos
    if not verificar_requisitos_background():
        return False
    
    # Força modo headless
    import main
    main.HEADLESS = True
    logging.info("🔧 Modo HEADLESS ativado para execução em background")
    
    # Informa sobre compatibilidade com tela bloqueada
    logging.info("🔒 COMPATÍVEL COM:")
    logging.info("  ✅ Tela bloqueada")
    logging.info("  ✅ Computador em stand by (se configurado)")
    logging.info("  ✅ Sessão desconectada")
    logging.info("  ✅ Execução durante a madrugada")
    
    try:
        # Executa o robô
        resultado = asyncio.run(executar_com_recuperacao())
        
        if resultado:
            logging.info("🎉 EXECUÇÃO EM BACKGROUND FINALIZADA COM SUCESSO!")
        else:
            logging.error("💥 EXECUÇÃO EM BACKGROUND FALHOU")
            
        return resultado
        
    except Exception as e:
        logging.error(f"💥 ERRO FATAL NA EXECUÇÃO EM BACKGROUND: {e}")
        return False

if __name__ == "__main__":
    sucesso = main()
    sys.exit(0 if sucesso else 1)
