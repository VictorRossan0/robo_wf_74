# Configurações de Timeout - Otimizadas para HEADLESS MODE

# Timeouts padrão (em milissegundos) - AUMENTADOS para headless
DEFAULT_TIMEOUT = 45000        # 45 segundos (headless precisa de mais tempo)
NAVIGATION_TIMEOUT = 90000     # 90 segundos (navegação headless é mais lenta)
ELEMENT_TIMEOUT = 60000        # 60 segundos (elementos demoram mais para aparecer)
LOADING_TIMEOUT = 120000       # 120 segundos (carregamento completo)
NETWORK_TIMEOUT = 150000       # 150 segundos para rede (headless pode ser mais lento)

# Timeouts específicos para elementos críticos - OTIMIZADOS
CAPTCHA_TIMEOUT = 45000        # 45 segundos para CAPTCHA (headless precisa de mais tempo)
LOGIN_TIMEOUT = 60000          # 60 segundos para login
SAVE_TIMEOUT = 90000           # 90 segundos para salvar (operações críticas)
DIALOG_TIMEOUT = 20000         # 20 segundos para diálogos

# Timeouts para consultas e navegação - HEADLESS OPTIMIZED
CONSULTATION_TIMEOUT = 90000   # 90 segundos para consultas
JQUERY_TIMEOUT = 60000         # 60 segundos para jQuery carregar
MENU_TIMEOUT = 45000           # 45 segundos para menus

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
