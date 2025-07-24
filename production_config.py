# ================================
# CONFIGURAÇÕES DE PRODUÇÃO
# Arquivo: production_config.py
# ================================

"""
Configurações otimizadas para execução em produção
"""

# Configurações de Performance
PRODUCTION_CONFIG = {
    # Execução
    "HEADLESS": True,                    # Sem interface gráfica
    "MAX_CASOS": 50,                     # Máximo de casos por execução
    "TIMEOUT_PADRAO": 15000,             # 15 segundos (reduzido de 30s)
    
    # Browser
    "VIEWPORT_WIDTH": 1920,
    "VIEWPORT_HEIGHT": 1080,
    "USER_AGENT": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    
    # Otimizações
    "DISABLE_IMAGES": True,              # Não carregar imagens (mais rápido)
    "DISABLE_CSS": False,                # Manter CSS (necessário para seletores)
    "DISABLE_JAVASCRIPT": False,         # Manter JS (necessário para o sistema)
    
    # Logs
    "LOG_LEVEL": "INFO",
    "VERBOSE_LOGS": False,
    
    # Timeouts específicos
    "TIMEOUT_LOGIN": 30000,              # 30s para login
    "TIMEOUT_CAPTCHA": 45000,            # 45s para CAPTCHA
    "TIMEOUT_PREENCHIMENTO": 15000,      # 15s para cada campo
    "TIMEOUT_SALVAMENTO": 20000,         # 20s para salvamento
    
    # Intervalos
    "INTERVALO_ENTRE_ACOES": 0.5,        # 500ms entre ações
    "INTERVALO_ENTRE_CASOS": 1.0,        # 1s entre casos
}

# Configurações de Desenvolvimento (para debug)
DEVELOPMENT_CONFIG = {
    "HEADLESS": False,
    "MAX_CASOS": 3,
    "TIMEOUT_PADRAO": 30000,
    "VERBOSE_LOGS": True,
    "INTERVALO_ENTRE_ACOES": 1.0,
}

def get_config(mode="production"):
    """
    Retorna a configuração baseada no modo
    Args:
        mode: "production" ou "development"
    """
    if mode == "development":
        return DEVELOPMENT_CONFIG
    return PRODUCTION_CONFIG

# ================================
# EXEMPLO DE USO:
# 
# from production_config import get_config
# config = get_config("production")
# HEADLESS = config["HEADLESS"]
# ================================
