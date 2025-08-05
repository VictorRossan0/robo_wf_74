# Configurações de Timeout - Otimizadas para PRODUÇÃO HEADLESS MODE

# Timeouts padrão (em milissegundos) - AUMENTADOS para estabilidade em produção
DEFAULT_TIMEOUT = 60000        # 60 segundos (produção headless precisa de mais tempo)
NAVIGATION_TIMEOUT = 120000    # 120 segundos (navegação headless é mais lenta)
ELEMENT_TIMEOUT = 90000        # 90 segundos (elementos demoram mais para aparecer)
LOADING_TIMEOUT = 180000       # 180 segundos (carregamento completo)
NETWORK_TIMEOUT = 210000       # 210 segundos para rede (máxima estabilidade)

# Timeouts específicos para elementos críticos - PRODUÇÃO OPTIMIZED
CAPTCHA_TIMEOUT = 60000        # 60 segundos para CAPTCHA (produção precisa de mais tempo)
LOGIN_TIMEOUT = 90000          # 90 segundos para login
SAVE_TIMEOUT = 120000          # 120 segundos para salvar (operações críticas)
DIALOG_TIMEOUT = 30000         # 30 segundos para diálogos

# Timeouts para consultas e navegação - PRODUÇÃO HEADLESS OPTIMIZED  
CONSULTATION_TIMEOUT = 120000  # 120 segundos para consultas
JQUERY_TIMEOUT = 90000         # 90 segundos para jQuery carregar
MENU_TIMEOUT = 60000           # 60 segundos para menus

# Delays entre ações (em segundos) - AUMENTADOS para headless
SHORT_DELAY = 3                # 3 segundos (mais tempo para estabilizar)
MEDIUM_DELAY = 6               # 6 segundos (headless precisa de mais pausa)
LONG_DELAY = 12                # 12 segundos (operações complexas)

# Retry configurations - MELHORADOS
MAX_RETRIES = 5                # Máximo de tentativas (mais para headless)
RETRY_DELAY = 8                # Delay entre tentativas (segundos)

# Timeouts específicos para verificações e ações - HEADLESS
STATUS_CHECK_TIMEOUT = 20000   # 20s para verificar status de elementos específicos
BUTTON_TIMEOUT = 15000         # 15s para botões de ação
FORM_SUBMIT_TIMEOUT = 25000    # 25s para envio de formulários
STABILITY_TIMEOUT = 5000       # 5s para aguardar estabilização
