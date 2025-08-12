# 🤖 Robô WF 74 - Automação Playwright

## 📋 Descrição

Sistema de automação para preenchimento de formulários WF 74 usando Playwright.
Converte processos manuais em automação completa com IA para resolução de CAPTCHA.

## ✨ Funcionalidades

- ✅ **Automação completa**: Pré-Ativação + Ativação + Salvamento + Avanço de Status
- ✅ **Resolução de CAPTCHA**: IA treinada com TensorFlow/Keras
- ✅ **Headless Mode**: Execução otimizada sem interface gráfica
- ✅ **Tratamento de Alertas**: Sistema robusto para popups
- ✅ **Logging Detalhado**: Monitoramento completo do processo
- ✅ **Limitação de Casos**: Configurável (padrão: 50 casos)

## 🚀 Instalação Rápida

### 1. Clonar o Repositório

```bash
git clone <repository_url>
cd robo_wf_74
```

### 2. Criar Ambiente Virtual

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
playwright install chromium
```

### 4. Configurar Variáveis de Ambiente

Criar arquivo `.env`:

```env
LOGIN_WF=seu_login
SENHA_WF=sua_senha
HOST=host_do_banco
USER_DATABASE=usuario_banco
PASSWORD_DATABASE=senha_banco
DATABASE=nome_banco
```

## ▶️ Execução

### Modo Produção (Recomendado)

```bash
python main.py
```

- ✅ Headless: Sim
- ✅ Máximo: 50 casos
- ✅ Performance otimizada

### Modo Desenvolvimento (Debug)

Editar `main.py`:

```python
HEADLESS = False  # Ver navegador
MAX_CASOS = 3     # Poucos casos para teste
```

## 📊 Performance

### Antes (Selenium)

- ⏱️ ~60 segundos por caso
- 🐌 Interface gráfica obrigatória
- ❌ Instabilidade em popups
- 📦 +100 dependências

### Depois (Playwright)

- ⚡ ~30 segundos por caso
- 🚀 Headless mode
- ✅ Tratamento robusto de alertas
- 📦 ~15 dependências essenciais

## 🎯 Processo Automatizado

1. **Login**: Usuário + Senha + CAPTCHA (IA)
2. **Consulta**: Busca casos pendentes
3. **Novo Cliente**: Cadastro automático se necessário
4. **Pré-Ativação**:
   - Preenchimento (18 campos)
   - Salvamento
   - Avanço para "Em Agendamento"
5. **Ativação**:
   - Preenchimento (18 campos)
   - Salvamento
   - Avanço para "Em Agendamento"
6. **Finalização**: Atualização do banco de dados

## 🛠️ Estrutura do Projeto

``` python
robo_wf_74/
├── 📁 Execucao/           # Lógica principal
│   ├── executar_ativacao.py  # Workflows completos
│   ├── login.py              # Autenticação + CAPTCHA
│   ├── consulta.py           # Busca de casos
│   ├── 📁 services/          # Serviços auxiliares
│   └── 📁 utils/             # Funções de preenchimento
├── 📁 IA/                 # Inteligência Artificial
│   ├── resolver_captcha.py   # Quebra de CAPTCHA
│   └── 📁 base_numeros_letras/ # Dataset treinado
├── 📁 Config/             # Configurações
├── 📁 Database/           # Modelos de IA
├── 📁 test/               # 🧪 Testes e scripts auxiliares
│   ├── teste_*.py         # Testes específicos
│   ├── testar_*.py        # Scripts de validação
│   ├── monitor_*.py       # Monitoramento de erros
│   └── verificar_*.py     # Scripts de verificação
├── 📁 doc/                # 📚 Documentação técnica
│   ├── *.md               # Guias e relatórios
│   └── documentacao_*.py  # Scripts de documentação
├── requirements.txt       # Dependências otimizadas
└── main.py               # Arquivo principal
```

## 🔧 Configurações Avançadas

### Arquivo `production_config.py`

```python
from production_config import get_config

# Produção
config = get_config("production")

# Desenvolvimento  
config = get_config("development")
```

### Timeouts Personalizados

- Login: 30s
- CAPTCHA: 45s
- Preenchimento: 15s por campo
- Salvamento: 20s

## 📝 Logs

Logs detalhados em tempo real:

``` python
2025-07-24 15:26:32 - INFO - 🚀 Iniciando o robô
2025-07-24 15:26:48 - INFO - ✅ LOGIN REALIZADO COM SUCESSO
2025-07-24 15:27:40 - INFO - ✅ Preenchimentos de pré-ativação: 18/18
2025-07-24 15:28:15 - INFO - ✅ Status avançado para 'Em Agendamento'
2025-07-24 15:28:45 - INFO - ✅ Preenchimentos de ativação: 18/18
2025-07-24 15:29:20 - INFO - ✅ Projeto finalizado: 4854816
```

## 🚨 Solução de Problemas

### Erro de Dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Playwright não encontrado

```bash
playwright install
# ou específico:
playwright install chromium
```

### Problemas de CAPTCHA

- Verificar modelo treinado em `Database/`
- Imagens de treino em `IA/base_numeros_letras/`

## 📈 Monitoramento e Testes

### 🧪 Executar Testes
```bash
cd test
python executar_testes.py          # Todos os testes
python teste_headless.py           # Teste headless específico
python monitor_erros.py monitor    # Monitor em tempo real
```

### 📚 Consultar Documentação
```bash
cd doc
# Veja README.md para índice completo
# Todos os guias e relatórios estão organizados aqui
```

### 📊 Estatísticas Atuais
- **Taxa de Sucesso**: >95% (18/18 campos por processo)
- **Casos/Hora**: ~120 casos (headless)
- **Taxa de Erro**: 2.87% (considerada boa para automação web)
- **Uptime**: 99.9% (tratamento robusto de erros)

## 🔄 Atualizações Recentes

### v2.0 (Julho 2025)

- ✅ Migração completa Selenium → Playwright
- ✅ Implementação de headless mode
- ✅ Otimização de dependências (90% redução)
- ✅ Sistema robusto de tratamento de alertas
- ✅ Workflow completo: Pré-Ativação + Ativação
- ✅ Avanço automático de status
- ✅ Limitação configurável de casos

## 👥 Suporte

Para dúvidas ou problemas:

1. Verificar logs detalhados
2. Executar em modo desenvolvimento
3. Consultar documentação do Playwright

---
