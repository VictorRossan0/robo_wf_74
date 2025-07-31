"""
Monitor de progresso para execução em modo headless
Acompanha o log em tempo real e exibe estatísticas
"""
import time
import os
import sys
from datetime import datetime

def monitor_headless_execution():
    """Monitora a execução headless em tempo real"""
    
    log_file = "log.txt"
    
    print("🤖 MONITOR DE EXECUÇÃO HEADLESS")
    print("=" * 50)
    print(f"📋 Monitorando: {log_file}")
    print(f"⏰ Iniciado em: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 50)
    
    if not os.path.exists(log_file):
        print("❌ Arquivo de log não encontrado. Execute o robô primeiro.")
        return
    
    # Posição inicial no arquivo
    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
        f.seek(0, 2)  # Vai para o final do arquivo
        position = f.tell()
    
    print("🔍 Aguardando atividade no log...")
    print("   (Pressione Ctrl+C para parar o monitoramento)")
    print()
    
    stats = {
        'login_tentativas': 0,
        'login_sucesso': False,
        'casos_processados': 0,
        'erros_encontrados': 0,
        'inicio_execucao': None
    }
    
    try:
        while True:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                f.seek(position)
                new_lines = f.readlines()
                position = f.tell()
            
            for line in new_lines:
                line = line.strip()
                if not line:
                    continue
                
                # Extrai timestamp se disponível
                timestamp = ""
                if line.startswith("2025-"):
                    timestamp = line[:19] if len(line) >= 19 else ""
                
                # Analisa eventos importantes
                if "[INICIO]" in line and "robo de workflow" in line:
                    stats['inicio_execucao'] = datetime.now()
                    print(f"🚀 {timestamp} - Robô iniciado")
                
                elif "[HEADLESS]" in line:
                    print(f"🤖 {timestamp} - {line.split('[HEADLESS]')[1].strip()}")
                
                elif "[LOGIN]" in line:
                    stats['login_tentativas'] += 1
                    print(f"🔑 {timestamp} - Tentativa de login #{stats['login_tentativas']}")
                
                elif "[SUCESSO]" in line and "login" in line.lower():
                    stats['login_sucesso'] = True
                    print(f"✅ {timestamp} - Login realizado com sucesso!")
                
                elif "ID " in line and ("processando" in line.lower() or "iniciando" in line.lower()):
                    stats['casos_processados'] += 1
                    print(f"📋 {timestamp} - Caso #{stats['casos_processados']} em processamento")
                
                elif "[ERRO]" in line or "ERROR" in line:
                    stats['erros_encontrados'] += 1
                    erro_msg = line.split('[ERRO]')[1].strip() if '[ERRO]' in line else line
                    print(f"❌ {timestamp} - Erro #{stats['erros_encontrados']}: {erro_msg[:80]}...")
                
                elif "[FINALIZADO]" in line:
                    tempo_total = ""
                    if stats['inicio_execucao']:
                        duracao = datetime.now() - stats['inicio_execucao']
                        tempo_total = f" (Duração: {duracao})"
                    print(f"🏁 {timestamp} - Execução finalizada{tempo_total}")
                    
                    # Exibe estatísticas finais
                    print("\n" + "=" * 50)
                    print("📊 ESTATÍSTICAS FINAIS:")
                    print(f"• Login bem-sucedido: {'Sim' if stats['login_sucesso'] else 'Não'}")
                    print(f"• Casos processados: {stats['casos_processados']}")
                    print(f"• Erros encontrados: {stats['erros_encontrados']}")
                    print(f"• Tentativas de login: {stats['login_tentativas']}")
                    print("=" * 50)
                    return
            
            # Atualiza estatísticas na tela a cada 10 segundos
            time.sleep(2)
            
    except KeyboardInterrupt:
        print(f"\n⏹️ Monitoramento interrompido pelo usuário")
        print("\n📊 ESTATÍSTICAS PARCIAIS:")
        print(f"• Login bem-sucedido: {'Sim' if stats['login_sucesso'] else 'Não'}")
        print(f"• Casos processados: {stats['casos_processados']}")
        print(f"• Erros encontrados: {stats['erros_encontrados']}")
        print(f"• Tentativas de login: {stats['login_tentativas']}")

def show_recent_logs(lines=20):
    """Mostra as últimas linhas do log"""
    log_file = "log.txt"
    
    if not os.path.exists(log_file):
        print("❌ Arquivo de log não encontrado.")
        return
    
    print(f"📋 ÚLTIMAS {lines} LINHAS DO LOG:")
    print("=" * 50)
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            all_lines = f.readlines()
            recent_lines = all_lines[-lines:] if len(all_lines) >= lines else all_lines
            
            for line in recent_lines:
                line = line.strip()
                if line:
                    print(line)
                    
    except Exception as e:
        print(f"❌ Erro ao ler log: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "recent":
        lines = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        show_recent_logs(lines)
    else:
        monitor_headless_execution()
