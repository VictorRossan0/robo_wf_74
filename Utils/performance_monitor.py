"""
Sistema de monitoramento de performance para identificar gargalos e otimizar timeouts
"""
import time
import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class PerformanceMonitor:
    def __init__(self, log_file="performance_metrics.json"):
        self.log_file = log_file
        self.metrics = []
        self.current_operation = None
        self.start_time = None
        
    def start_operation(self, operation_name: str, details: Dict = None):
        """Inicia o monitoramento de uma operação"""
        self.current_operation = {
            'name': operation_name,
            'start_time': time.time(),
            'timestamp': datetime.now().isoformat(),
            'details': details or {}
        }
        logging.info(f"[PERFORMANCE] Iniciando: {operation_name}")
        
    def end_operation(self, success: bool = True, error_message: str = None):
        """Finaliza o monitoramento da operação atual"""
        if not self.current_operation:
            return
            
        end_time = time.time()
        duration = end_time - self.current_operation['start_time']
        
        self.current_operation.update({
            'end_time': end_time,
            'duration_seconds': duration,
            'success': success,
            'error_message': error_message
        })
        
        self.metrics.append(self.current_operation.copy())
        
        status = "[SUCESSO] SUCESSO" if success else "[ERRO] ERRO"
        logging.info(f"[PERFORMANCE] {status}: {self.current_operation['name']} - {duration:.2f}s")
        
        if error_message:
            logging.error(f"[PERFORMANCE] Erro: {error_message}")
            
        self.current_operation = None
        
    def log_timeout_event(self, operation: str, expected_timeout: int, actual_duration: float, element_found: bool):
        """Registra eventos de timeout para análise"""
        timeout_event = {
            'type': 'timeout_analysis',
            'operation': operation,
            'expected_timeout_ms': expected_timeout,
            'actual_duration_seconds': actual_duration,
            'element_found': element_found,
            'timestamp': datetime.now().isoformat(),
            'efficiency_ratio': actual_duration / (expected_timeout / 1000) if expected_timeout > 0 else 0
        }
        
        self.metrics.append(timeout_event)
        
        if actual_duration > (expected_timeout / 1000) * 0.8:  # 80% do timeout
            logging.warning(f"[TIMEOUT ANALYSIS] Operação demorada: {operation} - {actual_duration:.2f}s (timeout: {expected_timeout}ms)")
        
    def get_slowest_operations(self, limit: int = 10) -> List[Dict]:
        """Retorna as operações mais lentas"""
        operations = [m for m in self.metrics if 'duration_seconds' in m]
        return sorted(operations, key=lambda x: x['duration_seconds'], reverse=True)[:limit]
        
    def get_failed_operations(self) -> List[Dict]:
        """Retorna operações que falharam"""
        return [m for m in self.metrics if m.get('success') is False]
        
    def get_timeout_recommendations(self) -> Dict[str, int]:
        """Analisa métricas e sugere timeouts otimizados"""
        timeout_events = [m for m in self.metrics if m.get('type') == 'timeout_analysis']
        recommendations = {}
        
        # Agrupa por operação
        operations = {}
        for event in timeout_events:
            op = event['operation']
            if op not in operations:
                operations[op] = []
            operations[op].append(event)
        
        for operation, events in operations.items():
            durations = [e['actual_duration_seconds'] for e in events if e['element_found']]
            if durations:
                # Recomenda timeout baseado no percentil 95 + margem de segurança
                p95_duration = sorted(durations)[int(len(durations) * 0.95)]
                recommended_timeout = int((p95_duration * 1.5) * 1000)  # +50% margem, convertido para ms
                recommendations[operation] = max(recommended_timeout, 10000)  # Mínimo 10s
                
        return recommendations
        
    def save_metrics(self):
        """Salva métricas em arquivo JSON"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(self.metrics, f, indent=2, ensure_ascii=False)
            logging.info(f"[PERFORMANCE] Métricas salvas em {self.log_file}")
        except Exception as e:
            logging.error(f"[PERFORMANCE] Erro ao salvar métricas: {e}")
            
    def load_metrics(self):
        """Carrega métricas de arquivo anterior"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    self.metrics = json.load(f)
                logging.info(f"[PERFORMANCE] Métricas carregadas de {self.log_file}")
        except Exception as e:
            logging.error(f"[PERFORMANCE] Erro ao carregar métricas: {e}")
            self.metrics = []
            
    def generate_report(self) -> str:
        """Gera relatório de performance"""
        if not self.metrics:
            return "Nenhuma métrica disponível"
            
        total_operations = len([m for m in self.metrics if 'duration_seconds' in m])
        failed_operations = len(self.get_failed_operations())
        success_rate = (total_operations - failed_operations) / total_operations * 100 if total_operations > 0 else 0
        
        slowest = self.get_slowest_operations(5)
        recommendations = self.get_timeout_recommendations()
        
        report = f"""
[RELATORIO] RELATÓRIO DE PERFORMANCE
{'='*50}

[ESTATISTICAS] Estatísticas Gerais:
• Total de operações: {total_operations}
• Operações falharam: {failed_operations}
• Taxa de sucesso: {success_rate:.1f}%

[TEMPO] Operações mais lentas:
"""
        
        for i, op in enumerate(slowest, 1):
            status = "[SUCESSO]" if op.get('success') else "[ERRO]"
            report += f"{i}. {status} {op['name']}: {op['duration_seconds']:.2f}s\n"
            
        if recommendations:
            report += f"\n[OBJETIVO] Recomendações de Timeout:\n"
            for operation, timeout in recommendations.items():
                report += f"• {operation}: {timeout}ms\n"
                
        return report

# Instância global do monitor
performance_monitor = PerformanceMonitor()

# Decorator para monitorar funções automaticamente
def monitor_performance(operation_name: str):
    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            performance_monitor.start_operation(operation_name, {'function': func.__name__})
            try:
                result = await func(*args, **kwargs)
                performance_monitor.end_operation(success=True)
                return result
            except Exception as e:
                performance_monitor.end_operation(success=False, error_message=str(e))
                raise
        
        def sync_wrapper(*args, **kwargs):
            performance_monitor.start_operation(operation_name, {'function': func.__name__})
            try:
                result = func(*args, **kwargs)
                performance_monitor.end_operation(success=True)
                return result
            except Exception as e:
                performance_monitor.end_operation(success=False, error_message=str(e))
                raise
                
        # Retorna wrapper apropriado baseado se a função é async ou não
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    return decorator
