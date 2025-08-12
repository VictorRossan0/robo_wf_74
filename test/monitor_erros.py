#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para monitorar erros em tempo real durante a execução
"""
import os
import time
from datetime import datetime

def monitorar_erros_tempo_real():
    """Monitora erros em tempo real no arquivo de log"""
    
    log_file = "log.txt"
    
    if not os.path.exists(log_file):
        print("❌ Arquivo de log não encontrado")
        return
    
    print("🔍 MONITORAMENTO DE ERROS EM TEMPO REAL")
    print("=" * 50)
    print("• Monitorando arquivo: log.txt")
    print("• Pressione Ctrl+C para parar")
    print("=" * 50)
    
    # Vai para o final do arquivo
    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
        f.seek(0, 2)  # Vai para o final
        
        try:
            while True:
                line = f.readline()
                if line:
                    line = line.strip()
                    
                    # Verifica se é uma linha de erro
                    if any(keyword in line.lower() for keyword in ['error', 'erro', 'exception', 'failed', 'falhou']):
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        
                        # Identifica o tipo de erro
                        if 'timeout' in line.lower():
                            tipo = "⏱️ TIMEOUT"
                        elif 'estratégias falharam' in line.lower():
                            tipo = "🎯 SELEÇÃO"
                        elif 'botão' in line.lower() and 'encontrado' in line.lower():
                            tipo = "🔘 BOTÃO"
                        elif 'captcha' in line.lower():
                            tipo = "🤖 CAPTCHA"
                        elif 'network' in line.lower() or 'connection' in line.lower():
                            tipo = "🌐 REDE"
                        else:
                            tipo = "❗ OUTROS"
                        
                        # Extrai a parte principal do erro
                        if 'ERROR -' in line:
                            erro_msg = line.split('ERROR -', 1)[1].strip()[:100]
                        else:
                            erro_msg = line[:100]
                        
                        print(f"[{timestamp}] {tipo}: {erro_msg}")
                        
                else:
                    time.sleep(1)  # Aguarda 1 segundo antes de verificar novamente
                    
        except KeyboardInterrupt:
            print("\n\n✅ Monitoramento interrompido pelo usuário")
        except Exception as e:
            print(f"❌ Erro durante monitoramento: {e}")

def mostrar_ultimos_erros(quantidade=10):
    """Mostra os últimos erros do log"""
    
    log_file = "log.txt"
    
    if not os.path.exists(log_file):
        print("❌ Arquivo de log não encontrado")
        return
    
    print(f"📋 ÚLTIMOS {quantidade} ERROS REGISTRADOS:")
    print("=" * 50)
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        # Filtra apenas linhas de erro
        error_lines = []
        for line in lines:
            if any(keyword in line.lower() for keyword in ['error', 'erro', 'exception', 'failed', 'falhou']):
                error_lines.append(line.strip())
        
        # Mostra os últimos erros
        for i, line in enumerate(error_lines[-quantidade:], 1):
            # Extrai timestamp se presente
            if ' - ERROR - ' in line:
                parts = line.split(' - ERROR - ', 1)
                timestamp = parts[0].split(' - ')[-1] if len(parts) > 0 else "N/A"
                erro_msg = parts[1] if len(parts) > 1 else line
            else:
                timestamp = "N/A"
                erro_msg = line
            
            # Identifica tipo de erro
            if 'timeout' in erro_msg.lower():
                tipo = "⏱️"
            elif 'estratégias falharam' in erro_msg.lower():
                tipo = "🎯"
            elif 'botão' in erro_msg.lower():
                tipo = "🔘"
            elif 'captcha' in erro_msg.lower():
                tipo = "🤖"
            else:
                tipo = "❗"
            
            print(f"{i:2d}. {tipo} {erro_msg[:80]}...")
            
    except Exception as e:
        print(f"❌ Erro ao ler log: {e}")

def mostrar_estatisticas_sessao():
    """Mostra estatísticas da sessão atual"""
    
    log_file = "log.txt"
    
    if not os.path.exists(log_file):
        print("❌ Arquivo de log não encontrado")
        return
    
    print("📊 ESTATÍSTICAS DA SESSÃO ATUAL:")
    print("=" * 40)
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        # Conta eventos
        stats = {
            'total_linhas': len(lines),
            'erros': 0,
            'sucessos': 0,
            'timeouts': 0,
            'logins': 0,
            'casos_processados': 0
        }
        
        for line in lines:
            line_lower = line.lower()
            
            if any(keyword in line_lower for keyword in ['error', 'erro', 'exception']):
                stats['erros'] += 1
                if 'timeout' in line_lower:
                    stats['timeouts'] += 1
            
            if '[sucesso]' in line_lower:
                stats['sucessos'] += 1
            
            if 'login' in line_lower and 'sucesso' in line_lower:
                stats['logins'] += 1
            
            if 'finalizada' in line_lower or 'completa' in line_lower:
                stats['casos_processados'] += 1
        
        print(f"• Total de eventos: {stats['total_linhas']:,}")
        print(f"• Erros detectados: {stats['erros']:,}")
        print(f"• Sucessos registrados: {stats['sucessos']:,}")
        print(f"• Timeouts: {stats['timeouts']:,}")
        print(f"• Logins realizados: {stats['logins']:,}")
        print(f"• Casos processados: {stats['casos_processados']:,}")
        
        if stats['erros'] > 0 and stats['total_linhas'] > 0:
            taxa_erro = (stats['erros'] / stats['total_linhas']) * 100
            print(f"• Taxa de erro: {taxa_erro:.2f}%")
        
    except Exception as e:
        print(f"❌ Erro ao calcular estatísticas: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "monitor":
            monitorar_erros_tempo_real()
        elif sys.argv[1] == "ultimos":
            quantidade = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            mostrar_ultimos_erros(quantidade)
        elif sys.argv[1] == "stats":
            mostrar_estatisticas_sessao()
        else:
            print("Uso: python mostrar_erros.py [monitor|ultimos|stats] [quantidade]")
    else:
        print("🔍 OPÇÕES DE MONITORAMENTO DE ERROS:")
        print("=" * 40)
        print("python mostrar_erros.py monitor     # Monitora em tempo real")
        print("python mostrar_erros.py ultimos 10 # Últimos 10 erros")
        print("python mostrar_erros.py stats      # Estatísticas da sessão")
        print()
        print("📊 Mostrando estatísticas por padrão:")
        mostrar_estatisticas_sessao()
        print()
        print("📋 Últimos 5 erros:")
        mostrar_ultimos_erros(5)
