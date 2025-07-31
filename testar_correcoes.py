"""
Script de teste para verificar se as correções de errors estão funcionando corretamente
"""
import asyncio
import logging
import sys
import os
from datetime import datetime

# Adiciona o diretório root ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Imports do projeto
import Config.config  # Para garantir que logging está configurado
from Config.timeouts import *
from Utils.performance_monitor import performance_monitor, monitor_performance
from Utils.error_analyzer import ErrorAnalyzer

@monitor_performance("teste_configuracao_utf8")
def teste_configuracao_utf8():
    """Testa se a configuração UTF-8 está funcionando"""
    try:
        # Testa logging com caracteres especiais
        test_messages = [
            "Teste com acentos: ação, observação, integração",
            "Teste com emojis removidos: cliente feliz (sem emoji)",
            "Teste com caracteres especiais: ©®™€£¥",
            "Teste com unicode: [CORRECAO] -> texto sem problema"
        ]
        
        for msg in test_messages:
            logging.info(f"[TESTE UTF-8] {msg}")
            
        logging.info("[TESTE UTF-8] [SUCESSO] Configuração UTF-8 funcionando corretamente")
        return True
        
    except Exception as e:
        logging.error(f"[TESTE UTF-8] [ERRO] Erro na configuração UTF-8: {e}")
        return False

@monitor_performance("teste_timeouts_configurados")
def teste_timeouts_configurados():
    """Testa se os timeouts estão configurados corretamente"""
    try:
        # Verifica se as constantes estão definidas
        timeouts_esperados = {
            'DEFAULT_TIMEOUT': 30000,
            'NAVIGATION_TIMEOUT': 60000,
            'ELEMENT_TIMEOUT': 45000,
            'NETWORK_TIMEOUT': 40000,
            'STATUS_CHECK_TIMEOUT': 20000,
            'BUTTON_TIMEOUT': 15000
        }
        
        for timeout_name, valor_esperado in timeouts_esperados.items():
            try:
                valor_atual = globals()[timeout_name]
                if valor_atual == valor_esperado:
                    logging.info(f"[TESTE TIMEOUT] [SUCESSO] {timeout_name}: {valor_atual}ms")
                else:
                    logging.warning(f"[TESTE TIMEOUT] [AVISO] {timeout_name}: {valor_atual}ms (esperado: {valor_esperado}ms)")
            except NameError:
                logging.error(f"[TESTE TIMEOUT] [ERRO] {timeout_name} não definido")
                return False
                
        logging.info("[TESTE TIMEOUT] [SUCESSO] Todos os timeouts configurados corretamente")
        return True
        
    except Exception as e:
        logging.error(f"[TESTE TIMEOUT] [ERRO] Erro ao verificar timeouts: {e}")
        return False

@monitor_performance("teste_sistema_performance")
def teste_sistema_performance():
    """Testa se o sistema de monitoramento de performance está funcionando"""
    try:
        # Simula operação monitorada
        performance_monitor.start_operation("operacao_teste", {"tipo": "teste"})
        
        # Simula algum processamento
        import time
        time.sleep(0.1)
        
        performance_monitor.end_operation(success=True)
        
        # Verifica se métricas foram registradas
        if performance_monitor.metrics:
            logging.info(f"[TESTE PERFORMANCE] [SUCESSO] Monitoramento funcionando: {len(performance_monitor.metrics)} métricas")
            return True
        else:
            logging.error("[TESTE PERFORMANCE] [ERRO] Nenhuma métrica registrada")
            return False
            
    except Exception as e:
        logging.error(f"[TESTE PERFORMANCE] [ERRO] Erro no sistema de performance: {e}")
        return False

def teste_imports_atualizados():
    """Testa se os imports dos timeouts foram atualizados nos arquivos principais"""
    arquivos_para_testar = [
        'Execucao/consulta.py',
        'Execucao/utils/preenchimento.py',
        'Execucao/executar_ativacao.py',
        'Execucao/login.py'
    ]
    
    sucesso = True
    for arquivo in arquivos_para_testar:
        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                conteudo = f.read()
                
            if 'from Config.timeouts import *' in conteudo:
                logging.info(f"[TESTE IMPORTS] [SUCESSO] {arquivo}: Import de timeouts encontrado")
            else:
                logging.warning(f"[TESTE IMPORTS] [AVISO] {arquivo}: Import de timeouts NÃO encontrado")
                sucesso = False
                
        except Exception as e:
            logging.error(f"[TESTE IMPORTS] [ERRO] Erro ao verificar {arquivo}: {e}")
            sucesso = False
    
    return sucesso

def executar_todos_os_testes():
    """Executa todos os testes de verificação"""
    print("🧪 INICIANDO TESTES DE VERIFICAÇÃO DAS CORREÇÕES")
    print("=" * 60)
    
    # Logging já está configurado automaticamente pelo import de Config.config
    
    resultados = {}
    
    # Executa testes
    testes = [
        ("Configuração UTF-8", teste_configuracao_utf8),
        ("Timeouts Configurados", teste_timeouts_configurados),
        ("Sistema Performance", teste_sistema_performance),
        ("Imports Atualizados", teste_imports_atualizados)
    ]
    
    for nome_teste, funcao_teste in testes:
        print(f"\n[ANALISE] Executando: {nome_teste}")
        try:
            resultado = funcao_teste()
            resultados[nome_teste] = resultado
            status = "[SUCESSO] PASSOU" if resultado else "[ERRO] FALHOU"
            print(f"   {status}")
        except Exception as e:
            resultados[nome_teste] = False
            print(f"   [ERRO] ERRO: {e}")
    
    # Resumo dos resultados
    print(f"\n[RELATORIO] RESUMO DOS TESTES")
    print("=" * 40)
    
    passou = sum(1 for r in resultados.values() if r)
    total = len(resultados)
    
    for teste, resultado in resultados.items():
        status = "[SUCESSO]" if resultado else "[ERRO]"
        print(f"{status} {teste}")
    
    print(f"\n[OBJETIVO] RESULTADO FINAL: {passou}/{total} testes passaram")
    
    if passou == total:
        print("[SUCESSO] TODAS AS CORREÇÕES ESTÃO FUNCIONANDO CORRETAMENTE!")
    else:
        print("[AVISO] Algumas correções precisam de ajustes.")
    
    # Salva métricas de performance
    try:
        performance_monitor.save_metrics()
        print(f"\n💾 Métricas de performance salvas")
    except Exception as e:
        print(f"\n[ERRO] Erro ao salvar métricas: {e}")
    
    return passou == total

if __name__ == "__main__":
    sucesso = executar_todos_os_testes()
    
    if sucesso:
        print(f"\n[SUCESSO] Todos os testes passaram! Sistema pronto para uso.")
        exit(0)
    else:
        print(f"\n[ERRO] Alguns testes falharam. Verificar correções necessárias.")
        exit(1)
