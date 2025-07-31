"""
Script para executar o robô em modo headless com monitoramento
"""
import subprocess
import sys
import time
import os
from datetime import datetime

def run_headless_with_monitoring():
    """Executa o robô em headless e monitora o progresso"""
    
    print("🤖 EXECUÇÃO HEADLESS COM MONITORAMENTO")
    print("=" * 60)
    print(f"⏰ Iniciado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Verifica se o arquivo principal existe
    if not os.path.exists("main.py"):
        print("❌ Arquivo main.py não encontrado!")
        return False
    
    try:
        print("🚀 Iniciando execução do robô em modo headless...")
        print("📋 Para monitorar em tempo real, abra outro terminal e execute:")
        print("   python monitor_headless.py")
        print()
        
        # Executa o robô
        result = subprocess.run([
            sys.executable, "main.py"
        ], capture_output=False, text=True)
        
        print(f"\n🏁 Execução finalizada com código: {result.returncode}")
        
        if result.returncode == 0:
            print("✅ Execução concluída com sucesso!")
        elif result.returncode == 1:
            print("⚠️ Execução finalizada com erro (código 1)")
        else:
            print(f"❌ Execução finalizada com erro (código {result.returncode})")
        
        # Mostra estatísticas do log
        print("\n📊 ANÁLISE RÁPIDA DO LOG:")
        show_log_summary()
        
        return result.returncode == 0
        
    except KeyboardInterrupt:
        print("\n⏹️ Execução interrompida pelo usuário (Ctrl+C)")
        return False
    except Exception as e:
        print(f"\n❌ Erro durante execução: {e}")
        return False

def show_log_summary():
    """Mostra um resumo rápido do log"""
    log_file = "log.txt"
    
    if not os.path.exists(log_file):
        print("❌ Log não encontrado")
        return
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        # Conta eventos importantes
        stats = {
            'total_lines': len(lines),
            'errors': sum(1 for line in lines if '[ERRO]' in line or 'ERROR' in line),
            'successes': sum(1 for line in lines if '[SUCESSO]' in line),
            'login_attempts': sum(1 for line in lines if '[LOGIN]' in line),
            'headless_logs': sum(1 for line in lines if '[HEADLESS]' in line)
        }
        
        print(f"• Total de linhas no log: {stats['total_lines']:,}")
        print(f"• Eventos de sucesso: {stats['successes']}")
        print(f"• Eventos de erro: {stats['errors']}")
        print(f"• Tentativas de login: {stats['login_attempts']}")
        print(f"• Logs específicos headless: {stats['headless_logs']}")
        
        # Mostra as últimas 5 linhas importantes
        print("\n📝 ÚLTIMOS EVENTOS IMPORTANTES:")
        important_lines = []
        for line in reversed(lines[-50:]):  # Últimas 50 linhas
            if any(keyword in line for keyword in ['[SUCESSO]', '[ERRO]', '[FINALIZADO]', '[HEADLESS]']):
                important_lines.append(line.strip())
                if len(important_lines) >= 5:
                    break
        
        for line in reversed(important_lines):
            print(f"  {line}")
            
    except Exception as e:
        print(f"❌ Erro ao analisar log: {e}")

def show_help():
    """Mostra ajuda de uso"""
    print("🤖 SCRIPT DE EXECUÇÃO HEADLESS")
    print("=" * 40)
    print("Uso:")
    print("  python executar_headless.py          # Executa robô em headless")
    print("  python executar_headless.py monitor  # Só monitora (robô já rodando)")
    print("  python executar_headless.py log      # Mostra resumo do log")
    print("  python executar_headless.py help     # Mostra esta ajuda")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "monitor":
            print("📊 Iniciando monitoramento...")
            os.system("python monitor_headless.py")
        elif command == "log":
            show_log_summary()
        elif command == "help":
            show_help()
        else:
            print(f"❌ Comando desconhecido: {command}")
            show_help()
    else:
        # Execução padrão
        success = run_headless_with_monitoring()
        sys.exit(0 if success else 1)
