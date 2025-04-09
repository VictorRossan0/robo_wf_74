# Robo_WF_74

Este projeto tem como objetivo automatizar o processo de pré-ativação e ativação de criação do WF utilizando Selenium WebDriver, reduzindo a intervenção manual e otimizando o fluxo de trabalho.

## Estrutura do Projeto

### **Principais Funções**

- **`espera_xpath(driver, xpath, timeout=30)`**:
  Aguarda a presença de um elemento no DOM antes de interagir com ele.

- **`espera_click(driver, xpath, timeout=30)`**:
  Aguarda até que um elemento esteja clicável no DOM.

- **`segura_lower(texto)`**:
  Converte strings para minúsculas de forma segura, evitando erros com entradas não textuais.

- **`ativacao(driver, ...)`**:
  Realiza todo o processo de ativação, desde a validação inicial até a conclusão da ativação ou replicação de ficha.

- **`replicar_ficha(driver)`**:
  Automação para replicar dados de uma ficha específica, garantindo que informações corretas sejam duplicadas.

### **Principais Fluxos de Automação**

1. **Pré-ativação**:
   - Acessa a página inicial do projeto.
   - Executa a validação inicial e verifica se a ativação pode prosseguir.

2. **Ativação**:
   - Localiza botões e interage com o sistema para iniciar a ativação.
   - Monitora o status do projeto para determinar os próximos passos (finalizado, cancelado ou aberto).

3. **Replicação de Ficha**:
   - Realiza a duplicação de dados essenciais para corrigir ou atualizar informações no processo de ativação.

4. **Validação e Finalização**:
   - Preenche campos finais obrigatórios (e.g., PABX, unidade de negócio).
   - Salva alterações e verifica a próxima etapa do fluxo.

## Requisitos do Sistema

- **Python 3.8+**
- **Selenium**
- **Drivers compatíveis** (e.g., ChromeDriver, GeckoDriver)
- **Bibliotecas**:
  - `time`
  - `traceback`
  - `logging`
  - `selenium.webdriver`

### Instalação

1. Clone o repositório:

   ```bash
   git clone https://github.com/Buffer-TI/robo_wf_74.git
   cd robo_wf_74
   ```

2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure o driver do navegador (e.g., `chromedriver`). Certifique-se de que está no PATH ou especifique o caminho no script.

## Uso

### **Execução do Script Principal**

1. Inicie o driver do Selenium:

   ```python
   from selenium import webdriver

   driver = webdriver.Chrome()
   ```

2. Execute o fluxo de ativação:

   ```python
   sucesso, numero_projeto = ativacao(
       driver, aberturaNovoProjeto, id, cod_cir, ponta, solid, oe,
       designacao, servico, tecnologia, velocidade, cm, pvt, telefone,
       novaobs, modalidade, razao, cliente, endereco, uf, cidade,
       agendamento_asta, proprietario_router, unidade_negocio, ots, priorizacao
   )

   if sucesso:
       print(f"Ativação concluída com sucesso! Número do projeto: {numero_projeto}")
   else:
       print("Erro durante o processo de ativação.")
   ```

3. Finalize o driver após o uso:

   ```python
   driver.quit()
   ```

## Estrutura de Arquivos

- `ativacao.py`:
  Contém as funções principais para execução da automação.

- `utils.py`:
  Utilitários auxiliares como espera de elementos e manipulação de strings.

- `README.md`:
  Documentação do projeto.

- `requirements.txt`:
  Dependências necessárias para execução.

## Contribuição

Contribuições são bem-vindas! Por favor, abra uma issue ou envie um pull request com suas sugestões ou melhorias.

## Licença

Este projeto está licenciado sob a licença MIT. Consulte o arquivo `LICENSE` para mais detalhes.

## Observações

- Certifique-se de que os XPaths estão atualizados conforme as alterações na interface do sistema.
- Utilize a biblioteca `logging` para monitorar o fluxo em ambientes de produção.
