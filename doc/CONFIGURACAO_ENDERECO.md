# Configuração de Extração de Endereços - Documentação

## 📋 Visão Geral

A nova configuração de extração de endereços (`endereco_config.py`) foi desenvolvida para melhorar significativamente a precisão e robustez da extração de dados de endereço da aba Cadastro.

## 🔧 Melhorias Implementadas

### 1. **Arquitetura Modular**

- Classe `EnderecoExtractor` encapsula toda a lógica
- Separação clara de responsabilidades
- Fácil manutenção e extensão

### 2. **Múltiplas Estratégias de Extração**

- **Estratégia 1**: Padrão estruturado completo (uma linha)
- **Estratégia 2**: Extração componente por componente
- **Fallback automático** entre estratégias

### 3. **Padrões Regex Aprimorados**

- Suporte a caracteres acentuados brasileiros
- Tipos de logradouro mais abrangentes
- Validação rigorosa de UF e CEP

### 4. **Validação Robusta**

- Estados brasileiros válidos
- Formato de CEP correto (8 dígitos)
- Números de endereço válidos
- Palavras-chave para ignorar

## 📝 Padrões Suportados

### Tipos de Logradouro

```text
RUA, AVENIDA, AV, ALAMEDA, TRAVESSA, PRAÇA, PRACA,
ESTRADA, RODOVIA, BECO, LARGO, QUADRA, CONJUNTO,
VILA, JARDIM, PARQUE, RESIDENCIAL
```

### Formatos de Entrada Suportados

#### Formato Estruturado (Prioridade 1)

```text
AVENIDA GOIAS - GOIANIA - N° 1198 - - Bairro CENTRO Cidade - UF GO CEP 74766050
```

#### Formato Simplificado (Prioridade 2)

```text
RUA DAS FLORES 123 CENTRO SAO PAULO SP 01234567
```

#### Extração Individual (Fallback)

```text
Endereço: RUA NAIR - RIO DE JANEIRO
Número: 3
Complemento: -
Bairro: PENHA
Cidade: -
UF: RJ
CEP: 21021600
```

## 🚀 Como Usar

### 1. **Importação da Nova Configuração**

```python
from Config.endereco_config import EnderecoExtractor, extrair_endereco_especifico

# Usar diretamente (mantém compatibilidade)
endereco_info = extrair_endereco_especifico(soup)

# Ou usar a classe completa
extractor = EnderecoExtractor()
endereco_info = extractor.extrair_endereco_especifico(soup)
```

### 2. **Estrutura de Retorno**

```python
{
    'endereco_completo': 'AVENIDA GOIAS - N° 1198 - CENTRO - GOIANIA - GO - CEP 74766050',
    'endereco': 'AVENIDA GOIAS - GOIANIA',
    'numero': '1198',
    'complemento': '-',
    'bairro': 'CENTRO',
    'cidade': '-',
    'uf': 'GO',
    'cep': '74766050'
}
```

## ⚙️ Integração com Código Existente

### Substituir a Função Original

No seu arquivo principal, substitua a chamada da função original:

```python
# ANTES - Função original
endereco_especifico = extrair_endereco_especifico(soup_cadastro)

# DEPOIS - Nova configuração
from Config.endereco_config import extrair_endereco_especifico
endereco_especifico = extrair_endereco_especifico(soup_cadastro)
```

### Atualização na Função Principal

```python
# Na função extrair_dados_ficha_completa
try:
    # ... código existente da aba Cadastro ...
    
    soup_cadastro = BeautifulSoup(html_cadastro, 'html.parser')
    
    # USA A NOVA CONFIGURAÇÃO
    from Config.endereco_config import extrair_endereco_especifico
    endereco_especifico = extrair_endereco_especifico(soup_cadastro)
    
    dados_extraidos['endereco'] = endereco_especifico['endereco_completo']
    dados_extraidos['endereco_detalhado'] = endereco_especifico
    
    print(f"🏠 Endereço (Nova Config): {endereco_especifico['endereco_completo']}")
    
except Exception as e:
    print(f"⚠ Erro ao extrair endereço com nova configuração: {e}")
    dados_extraidos['endereco'] = 'ERRO_NOVA_CONFIG'
```

## 🔍 Características Avançadas

### 1. **Limpeza Inteligente de Dados**

- Remove espaços múltiplos
- Elimina caracteres especiais desnecessários
- Padroniza formatação
- Ignora palavras-chave irrelevantes

### 2. **Validação por Componente**

- **Número**: Apenas dígitos (1-6 caracteres) ou hífen
- **UF**: Apenas estados brasileiros válidos
- **CEP**: Exatamente 8 dígitos
- **Textos**: Limitação de tamanho e caracteres válidos

### 3. **Log Estruturado**

```bash
🏠 === ENDEREÇO EXTRAÍDO ===
🔍 ENDERECO: 'AVENIDA GOIAS - GOIANIA'
🔍 NUMERO: '1198'
🔍 COMPLEMENTO: '-'
🔍 BAIRRO: 'CENTRO'
🔍 CIDADE: '-'
🔍 UF: 'GO'
🔍 CEP: '74766050'
🏠 COMPLETO: AVENIDA GOIAS - N° 1198 - CENTRO - GOIANIA - GO - CEP 74766050
🏠 ========================
```

## 🐛 Tratamento de Erros

### Casos de Erro Tratados

- HTML malformado ou vazio
- Padrões não encontrados
- Componentes inválidos
- Exceções durante processamento

### Retorno em Caso de Erro

```python
{
    'endereco_completo': '-',
    'endereco': '-',
    'numero': '-',
    'complemento': '-',
    'bairro': '-',
    'cidade': '-',
    'uf': '-',
    'cep': '-'
}
```

## 📊 Vantagens da Nova Configuração

1. **Maior Precisão**: Múltiplas estratégias aumentam taxa de sucesso
2. **Robustez**: Validação rigorosa evita dados incorretos
3. **Flexibilidade**: Suporta diferentes formatos de entrada
4. **Manutenibilidade**: Código organizado e documentado
5. **Compatibilidade**: Mantém interface existente
6. **Observabilidade**: Logs detalhados para debugging

## 🔧 Personalização

Para adicionar novos padrões ou ajustar validações, edite as listas na classe `EnderecoExtractor`:

```python
# Adicionar novo tipo de logradouro
self.tipos_logradouro.append('CONDOMINIO')

# Adicionar nova palavra a ignorar
self.palavras_ignorar.append('SEM_INFORMACAO')
```

## ⚠️ Considerações Importantes

1. **Performance**: A nova configuração pode ser ligeiramente mais lenta devido às múltiplas estratégias, mas oferece muito mais precisão
2. **Memória**: Mantém compatibilidade com código existente
3. **Logs**: Produz mais logs para debugging - considere ajustar nível se necessário
4. **Validação**: Mais rigorosa - pode rejeitar endereços que a versão anterior aceitaria incorretamente
