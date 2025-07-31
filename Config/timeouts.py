# Configurações de Timeout - Valores aumentados para maior estabilidade

# Timeouts padrão (em milissegundos)
DEFAULT_TIMEOUT = 30000        # 30 segundos (antes: 15000)
NAVIGATION_TIMEOUT = 60000     # 60 segundos (antes: 20000)
ELEMENT_TIMEOUT = 45000        # 45 segundos (antes: 15000)
LOADING_TIMEOUT = 90000        # 90 segundos (antes: 60000)
NETWORK_TIMEOUT = 120000       # 120 segundos para carregamento da rede

# Timeouts específicos para elementos críticos
CAPTCHA_TIMEOUT = 30000        # 30 segundos para CAPTCHA
LOGIN_TIMEOUT = 45000          # 45 segundos para login
SAVE_TIMEOUT = 60000           # 60 segundos para salvar
DIALOG_TIMEOUT = 15000         # 15 segundos para diálogos

# Timeouts para consultas e navegação
CONSULTATION_TIMEOUT = 60000   # 60 segundos para consultas
JQUERY_TIMEOUT = 45000         # 45 segundos para jQuery carregar
MENU_TIMEOUT = 30000           # 30 segundos para menus

# Delays entre ações (em segundos)
SHORT_DELAY = 2                # 2 segundos
MEDIUM_DELAY = 5               # 5 segundos  
LONG_DELAY = 10                # 10 segundos

# Retry configurations
MAX_RETRIES = 3                # Máximo de tentativas
RETRY_DELAY = 5                # Delay entre tentativas (segundos)

# Timeouts específicos para verificações e ações
STATUS_CHECK_TIMEOUT = 20000   # 20s para verificar status de elementos específicos
BUTTON_TIMEOUT = 15000         # 15s para botões de ação
FORM_SUBMIT_TIMEOUT = 25000    # 25s para envio de formulários
STABILITY_TIMEOUT = 5000       # 5s para aguardar estabilização
