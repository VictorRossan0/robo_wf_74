"""
Sistema de relatórios e análise de erros para identificar padrões e soluções
"""
import logging
import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict, Counter

class ErrorAnalyzer:
    def __init__(self, log_file="log.txt", error_report_file="error_analysis.json"):
        self.log_file = log_file
        self.error_report_file = error_report_file
        self.error_patterns = {
            'unicode_error': r"UnicodeDecodeError|'charmap' codec can't decode|'utf-8' codec can't decode",
            'timeout_error': r"TimeoutError|timeout.*exceeded|Timeout.*waiting|timed out",
            'element_not_found': r"ElementNotFound|No node found|Element.*not found|Selector.*not found",
            'network_error': r"NetworkError|Connection.*failed|net::ERR|Failed to load",
            'javascript_error': r"JavaScriptError|ReferenceError|TypeError.*undefined",
            'navigation_error': r"Navigation.*failed|Page.*crashed|ERR_NAME_NOT_RESOLVED",
            'captcha_error': r"captcha.*failed|CAPTCHA.*error|resolver_captcha.*erro",
            'login_error': r"login.*failed|authentication.*failed|Login.*incorreto",
            'popup_error': r"popup.*error|alert.*error|modal.*error"
        }
        
    def analyze_log_file(self) -> Dict:
        """Analisa o arquivo de log e categoriza os erros"""
        if not os.path.exists(self.log_file):
            return {"error": "Log file not found"}
            
        errors_by_category = defaultdict(list)
        errors_by_time = defaultdict(int)
        total_lines = 0
        error_lines = 0
        
        try:
            with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    total_lines += 1
                    line_lower = line.lower()
                    
                    # Verifica se a linha contém erro
                    if any(keyword in line_lower for keyword in ['error', 'erro', 'exception', 'traceback', 'failed', 'falhou']):
                        error_lines += 1
                        
                        # Extrai timestamp se possível
                        timestamp_match = re.search(r'\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}', line)
                        if timestamp_match:
                            hour = timestamp_match.group(0)[11:13]
                            errors_by_time[hour] += 1
                        
                        # Categoriza o erro
                        categorized = False
                        for category, pattern in self.error_patterns.items():
                            if re.search(pattern, line, re.IGNORECASE):
                                errors_by_category[category].append({
                                    'line_number': line_num,
                                    'content': line.strip()[:200],  # Primeiros 200 caracteres
                                    'timestamp': timestamp_match.group(0) if timestamp_match else 'unknown'
                                })
                                categorized = True
                                break
                        
                        # Se não foi categorizado, adiciona como "outros"
                        if not categorized:
                            errors_by_category['outros'].append({
                                'line_number': line_num,
                                'content': line.strip()[:200],
                                'timestamp': timestamp_match.group(0) if timestamp_match else 'unknown'
                            })
                            
        except Exception as e:
            return {"error": f"Erro ao analisar log: {str(e)}"}
        
        # Conta erros por categoria
        error_counts = {category: len(errors) for category, errors in errors_by_category.items()}
        
        analysis = {
            'summary': {
                'total_lines': total_lines,
                'error_lines': error_lines,
                'error_rate': (error_lines / total_lines * 100) if total_lines > 0 else 0,
                'analysis_timestamp': datetime.now().isoformat()
            },
            'errors_by_category': dict(errors_by_category),
            'error_counts': error_counts,
            'errors_by_time': dict(errors_by_time),
            'top_errors': sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        }
        
        return analysis
    
    def generate_solutions_report(self, analysis: Dict) -> str:
        """Gera relatório com análise e soluções sugeridas"""
        if 'error' in analysis:
            return f"[ERRO] Erro na análise: {analysis['error']}"
            
        report = f"""
[ANALISE] ANÁLISE DE ERROS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}

[RELATORIO] RESUMO ESTATÍSTICO:
• Total de linhas no log: {analysis['summary']['total_lines']:,}
• Linhas com erros: {analysis['summary']['error_lines']:,}
• Taxa de erro: {analysis['summary']['error_rate']:.2f}%

🏆 TOP 10 CATEGORIAS DE ERRO:
"""
        
        for i, (category, count) in enumerate(analysis['top_errors'], 1):
            percentage = (count / analysis['summary']['error_lines'] * 100) if analysis['summary']['error_lines'] > 0 else 0
            report += f"{i:2d}. {category.replace('_', ' ').title()}: {count:,} ocorrências ({percentage:.1f}%)\n"
        
        report += f"\n🕐 DISTRIBUIÇÃO TEMPORAL DOS ERROS:\n"
        if analysis['errors_by_time']:
            for hour in sorted(analysis['errors_by_time'].keys()):
                count = analysis['errors_by_time'][hour]
                bar = '█' * min(20, count // max(1, max(analysis['errors_by_time'].values()) // 20))
                report += f"{hour}:00 - {count:3d} erros {bar}\n"
        
        # Soluções específicas por categoria
        solutions = {
            'unicode_error': """
[CORRECAO] SOLUÇÕES PARA ERROS DE UNICODE:
• [SUCESSO] IMPLEMENTADO: Configuração UTF-8 no logging (Config/config.py)
• [SUCESSO] IMPLEMENTADO: Remoção de emojis problemáticos
• Verificar se ainda existem caracteres especiais não tratados
• Considerar usar encoding='utf-8', errors='ignore' em todas as operações de arquivo
""",
            'timeout_error': """
[CORRECAO] SOLUÇÕES PARA ERROS DE TIMEOUT:
• [SUCESSO] IMPLEMENTADO: Sistema de timeouts configuráveis (Config/timeouts.py)
• [SUCESSO] IMPLEMENTADO: Timeouts aumentados para operações críticas
• Implementar retry automático com backoff exponencial
• Monitorar performance para ajustar timeouts dinamicamente
• Considerar usar wait_for_function() em vez de wait_for_selector() para elementos dinâmicos
""",
            'element_not_found': """
[CORRECAO] SOLUÇÕES PARA ELEMENTOS NÃO ENCONTRADOS:
• [SUCESSO] IMPLEMENTADO: Sistema de seletores de fallback (Execucao/utils/elementos_robustos.py)
• Implementar aguardo mais inteligente com múltiplas tentativas
• Verificar se elementos são carregados dinamicamente via JavaScript
• Usar seletores mais robustos (XPath vs CSS vs texto)
• Implementar verificação de estado da página antes de buscar elementos
""",
            'network_error': """
[CORRECAO] SOLUÇÕES PARA ERROS DE REDE:
• Implementar retry automático para falhas de rede
• Configurar timeout de rede mais generoso
• Verificar estabilidade da conexão
• Implementar fallback para diferentes URLs se disponível
• Monitorar status HTTP das requisições
""",
            'captcha_error': """
[CORRECAO] SOLUÇÕES PARA ERROS DE CAPTCHA:
• Melhorar modelo de IA para reconhecimento
• Implementar fallback manual para captchas difíceis
• Adicionar mais dados de treinamento ao modelo
• Implementar retry com nova imagem de captcha
• Considerar usar serviços externos de resolução de captcha
"""
        }
        
        report += f"\n[DICA] SOLUÇÕES RECOMENDADAS:\n"
        for category, count in analysis['top_errors'][:5]:  # Top 5 categorias
            if category in solutions:
                report += solutions[category]
                
        # Exemplos de erros mais recentes
        report += f"\n📋 EXEMPLOS DE ERROS RECENTES:\n"
        for category, errors in analysis['errors_by_category'].items():
            if errors and category in [item[0] for item in analysis['top_errors'][:3]]:  # Top 3 categorias
                report += f"\n{category.replace('_', ' ').title()}:\n"
                for i, error in enumerate(errors[-3:], 1):  # Últimos 3 erros
                    report += f"  {i}. Linha {error['line_number']}: {error['content'][:100]}...\n"
        
        return report
    
    def save_analysis(self, analysis: Dict):
        """Salva análise em arquivo JSON"""
        try:
            with open(self.error_report_file, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, indent=2, ensure_ascii=False)
            logging.info(f"[ERROR ANALYSIS] Análise salva em {self.error_report_file}")
        except Exception as e:
            logging.error(f"[ERROR ANALYSIS] Erro ao salvar análise: {e}")
    
    def get_priority_fixes(self, analysis: Dict) -> List[Dict]:
        """Retorna lista de correções priorizadas"""
        if 'error' in analysis:
            return []
            
        fixes = []
        
        # Prioriza por impacto (quantidade de erros)
        for category, count in analysis['top_errors'][:5]:
            priority = "🔴 ALTA" if count > 100 else "🟡 MÉDIA" if count > 20 else "🟢 BAIXA"
            
            fix_suggestions = {
                'unicode_error': "Corrigir encoding de caracteres especiais",
                'timeout_error': "Otimizar timeouts e implementar retry",
                'element_not_found': "Melhorar seletores e aguardo de elementos",
                'network_error': "Implementar retry para falhas de rede",
                'captcha_error': "Melhorar sistema de resolução de captcha",
                'javascript_error': "Corrigir erros de JavaScript",
                'login_error': "Melhorar robustez do sistema de login",
                'popup_error': "Implementar melhor tratamento de popups"
            }
            
            fixes.append({
                'category': category,
                'priority': priority,
                'count': count,
                'suggestion': fix_suggestions.get(category, f"Investigar erros de {category}"),
                'impact_score': count  # Pode ser refinado com outros fatores
            })
        
        return sorted(fixes, key=lambda x: x['impact_score'], reverse=True)

# Função principal para executar análise completa
def analyze_errors_and_generate_report(log_file="log.txt"):
    """Executa análise completa e gera relatório"""
    analyzer = ErrorAnalyzer(log_file)
    
    print("[ANALISE] Analisando arquivo de log...")
    analysis = analyzer.analyze_log_file()
    
    if 'error' in analysis:
        print(f"[ERRO] Erro na análise: {analysis['error']}")
        return
    
    print("[RELATORIO] Gerando relatório...")
    report = analyzer.generate_solutions_report(analysis)
    
    print("💾 Salvando análise...")
    analyzer.save_analysis(analysis)
    
    print("[SUCESSO] Análise concluída!")
    return report

if __name__ == "__main__":
    report = analyze_errors_and_generate_report()
    if report:
        print(report)
