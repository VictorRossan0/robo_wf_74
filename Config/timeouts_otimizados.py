# Timeouts otimizados para operações do sistema (em milissegundos)
# Reduzidos em 60-70% para melhor performance

# Timeouts básicos (reduzidos de 30s/15s para 8s/5s)
ELEMENT_TIMEOUT = 8000   # 8 segundos para encontrar elementos
CLICK_TIMEOUT = 5000     # 5 segundos para elementos clicáveis
NETWORK_TIMEOUT = 15000  # 15 segundos para operações de rede

# Timeouts específicos (reduzidos significativamente)
LOGIN_TIMEOUT = 12000        # 12 segundos para login
CAPTCHA_TIMEOUT = 10000      # 10 segundos para CAPTCHA
NAVIGATION_TIMEOUT = 20000   # 20 segundos para navegação
CONSULTATION_TIMEOUT = 8000  # 8 segundos para consulta

# Timeouts de carregamento (reduzidos de 60s/30s para 15s/8s)
PAGE_LOAD_TIMEOUT = 15000    # 15 segundos para carregamento de página
JQUERY_TIMEOUT = 8000        # 8 segundos para jQuery
MENU_TIMEOUT = 8000          # 8 segundos para menu

# Delays otimizados (reduzidos em 70%)
SHORT_DELAY = 0.2    # 200ms (era 500ms)
MEDIUM_DELAY = 0.5   # 500ms (era 1s)
LONG_DELAY = 1.0     # 1 segundo (era 2s)