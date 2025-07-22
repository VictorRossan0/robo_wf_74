# Testes do Projeto robo_wf_74

Este diretório contém os testes para o projeto robo_wf_74 após a conversão do Selenium para Playwright.

## 🚀 Como Executar os Testes

### Pré-requisitos

```bash
# Ativar ambiente virtual
.venv\Scripts\activate

# Instalar dependências de teste (já deve estar feito)
pip install pytest pytest-asyncio pytest-playwright pytest-html pytest-cov

# Instalar navegadores do Playwright (se não foi feito)
python -m playwright install
```

### Executar Testes

#### 1. Teste Simples de Smoke

```bash
python -m pytest tests/test_conversao_smoke.py -v
```

#### 2. Testes de Unidade (rápidos)

```bash
python -m pytest -m unit -v
```

#### 3. Testes com Playwright (com navegador)

```bash
python -m pytest -m playwright -v
```

#### 4. Testes de Conversão Selenium→Playwright

```bash
python -m pytest -m selenium_converted -v
```

#### 5. Todos os Testes com Relatório

```bash
python -m pytest tests/ --html=reports/pytest_report.html --cov=Execucao --cov-report=html:reports/coverage
```

#### 6. Usar Script Automatizado

```bash
python executar_testes.py
```

## 📁 Estrutura dos Testes

``` python
tests/
├── test_conversao_smoke.py      # Testes de smoke para verificar conversões
├── test_utilidades_playwright.py # Testes específicos das funções convertidas
├── integration/                  # Testes de integração (futuro)
├── unit/                        # Testes unitários (futuro)
└── README.md                    # Este arquivo
```

## 🏷️ Marcadores de Teste

- `@pytest.mark.unit`: Testes unitários rápidos
- `@pytest.mark.integration`: Testes de integração
- `@pytest.mark.playwright`: Testes que usam navegador Playwright
- `@pytest.mark.selenium_converted`: Testes para código convertido do Selenium
- `@pytest.mark.slow`: Testes que demoram para executar

## 📊 Relatórios

Os relatórios são gerados na pasta `reports/`:

- `pytest_report.html`: Relatório HTML dos testes
- `coverage/`: Relatório de cobertura de código

## ✅ Status das Conversões Testadas

### Funções Convertidas e Testadas

- ✅ `selecionar_uf()` - UF selection
- ✅ `selecionar_cidade()` - City selection
- ✅ `selecionar_edificacao()` - Building type selection
- ✅ `selecionar_logradouro()` - Street type selection
- ✅ `selecionar_regional()` - Regional selection
- ✅ `selecionar_priorizacao()` - Priority selection
- ✅ `selecionar_responsavel()` - Responsible selection
- ✅ `selecionar_servico()` - Service selection
- ✅ `selecionar_tecnologia()` - Technology selection
- ✅ `selecionar_unidade_negocio()` - Business unit selection
- ✅ `selecionar_velocidade()` - Speed selection
- ✅ `selecionar_cm()` - CM selection
- ✅ `preencher_pesquisa()` - Search filling

### Conversões Complexas Pendentes

- ⚠️ `ativacao.py` - Requer conversão manual (341 linhas)
- ⚠️ `pre_ativacao.py` - Requer conversão manual (255 linhas)

## 🐛 Resolução de Problemas

### Erro: "Playwright não encontrado"

```bash
pip install playwright
python -m playwright install
```

### Erro: "Marcador desconhecido"

Os marcadores personalizados estão configurados no `pytest.ini`. Se houver warnings, eles são normais.

### Erro de Import

Certifique-se de que o PYTHONPATH inclui o diretório raiz do projeto.

## 🔄 Fluxo de Desenvolvimento com Testes

1. **Antes de modificar código**: Execute testes existentes

   ```bash
   python -m pytest tests/test_conversao_smoke.py -v
   ```

2. **Durante desenvolvimento**: Execute testes unitários

   ```bash
   python -m pytest -m unit -v
   ```

3. **Antes de commit**: Execute todos os testes

   ```bash
   python executar_testes.py
   ```

4. **Para debug**: Execute teste específico com logs

   ```bash
   python -m pytest tests/test_file.py::test_function -v -s
   ```

## 📝 Adicionando Novos Testes

### Para nova função convertida

1. Adicione teste em `test_conversao_smoke.py`
2. Adicione teste funcional em `test_utilidades_playwright.py`
3. Use marcadores apropriados (`@pytest.mark.selenium_converted`)

### Para nova funcionalidade

1. Crie novo arquivo `test_nova_funcionalidade.py`
2. Use fixtures do Playwright para testes com navegador
3. Adicione marcadores apropriados

## 🎯 Metas de Cobertura

- **Objetivo**: 80% de cobertura para código convertido
- **Atual**: Verificar com `python -m pytest --cov=Execucao --cov-report=term-missing`
- **Relatório**: `reports/coverage/index.html`
