# 📊 Leitura de Dados via Excel - Robô WF 74

## 🎯 Funcionalidade Implementada

O sistema agora **lê dados diretamente de um arquivo Excel** em vez do banco de dados MySQL, conforme solicitado. Os dados **não são salvos no banco de dados**.

## 📋 Estrutura do Arquivo Excel

### Nome do Arquivo
- **`cir_wf.xlsx`** (deve estar na raiz do projeto)

### Colunas Obrigatórias
```
id, cir, regional, cm, tecnologia, servico, atividade_remota, 
designacao, pcl, obs, solid, velocidade, oe, modalidade, 
razao, cliente, cnpj, cc, cnl, contato, endereco
```

## ✨ Novos Recursos

### 1. **Correção Automática de Endereços**
O sistema agora corrige automaticamente problemas no formato dos endereços:

**Antes:**
```
GRANJA DO TORTONúmero 0,- Complemento: -,- Bairro: GRANJA DO TORTO,- Cidade: BRASILIA                                          ,- UF: DF
```

**Depois:**
```
GRANJA DO TORTO, Número: 0, Bairro: GRANJA DO TORTO, Cidade: BRASILIA, UF: DF
```

### 2. **Novos Campos do Excel**
- **`atividade_remota`**: Presencial/Remota
- **`pcl`**: Sim/Não

### 3. **Sem Salvamento no Banco**
- Dados são apenas processados, **não salvos no MySQL**
- Observações são apenas logadas

## 🚀 Como Usar

### 1. **Preparar o Arquivo Excel**
```bash
# O sistema cria automaticamente um exemplo se o arquivo não existir
python criar_excel_exemplo.py
```

### 2. **Executar o Sistema**
```bash
python main.py
```

### 3. **Verificar Logs**
```bash
# Verificar processamento
tail -f log.txt
```

## 📁 Arquivos Modificados

### **Config/excel_reader.py** (NOVO)
- Leitura de dados do Excel
- Correção automática de endereços
- Validação da estrutura do arquivo

### **Execucao/consulta.py** (MODIFICADO)
- Substituição da leitura do banco pela leitura do Excel
- Integração dos novos campos (atividade_remota, pcl)
- Observações apenas logadas (não salvas no banco)

### **requirements.txt** (ATUALIZADO)
- Adicionado `openpyxl==3.1.2` para leitura de Excel

## 🔍 Exemplo de Dados Excel

| id | cir | regional | cm | tecnologia | servico | atividade_remota | designacao | pcl | obs | solid | velocidade | oe | modalidade | razao | cliente | cnpj | cc | cnl | contato | endereco |
|----|-----|----------|----|-----------|---------|-----------------|-----------|----|-----|--------|------------|----|-----------|----- |---------|------|----|----|---------|----------|
| 1 | 2390598 | CENTRO OESTE | BSA | ACESSO TERCEIROS | INTERNET | Presencial | BSA/IP/30337 | Não | | 1234567 | 20000M | 11015/2025 | BLD | TELMEX DO BRASIL S/A | TELMEX BRASIL | 00000000146056 | 000000161450100 | BSA | 11 959756594 | GRANJA DO TORTO, Número: 0, Bairro: GRANJA DO TORTO, Cidade: BRASILIA, UF: DF |

## ⚙️ Configurações

### **Limitação de Casos**
- **Padrão**: 50 casos por execução (configurado no `main.py`)
- **Editável** no arquivo `main.py`: `MAX_CASOS = 50`

### **Arquivo Excel**
- **Nome padrão**: `cir_wf.xlsx`
- **Localização**: Raiz do projeto
- **Formato**: Excel (.xlsx)

## 🔧 Funções Principais

### **`obter_dados_excel(arquivo_excel, limite)`**
- Lê dados do arquivo Excel
- Aplica correção de endereços
- Retorna lista de dicionários

### **`corrigir_endereco(endereco_bruto)`**
- Remove caracteres problemáticos
- Formata endereços consistentemente
- Trata campos vazios ou nulos

### **`validar_estrutura_excel(arquivo_excel)`**
- Verifica se todas as colunas obrigatórias estão presentes
- Retorna `True/False`

## 📊 Monitoramento

### **Logs Específicos**
```
[EXCEL] Processando 3 casos do arquivo cir_wf.xlsx
[EXCEL] ID 1: Observação atualizada para 'Processo concluído'
```

### **Validação Automática**
- Estrutura do Excel verificada antes da execução
- Arquivo de exemplo criado automaticamente se necessário

## 🎯 Benefícios

1. **✅ Flexibilidade**: Edição fácil dos dados no Excel
2. **✅ Portabilidade**: Não depende de conexão com banco
3. **✅ Controle**: Dados ficam locais
4. **✅ Correção**: Endereços automaticamente corrigidos
5. **✅ Logs**: Observações detalhadas sem poluir banco

## 🔄 Workflow Atualizado

1. **Preparação**: Criar/editar arquivo `cir_wf.xlsx`
2. **Validação**: Sistema verifica estrutura automaticamente
3. **Leitura**: Dados carregados do Excel (até 50 casos)
4. **Correção**: Endereços formatados automaticamente
5. **Processamento**: Execução normal do robô
6. **Logging**: Observações salvas apenas em logs

---

✅ **Sistema pronto para produção com leitura via Excel!**
