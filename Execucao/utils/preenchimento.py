import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, UnexpectedAlertPresentException
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.utils.acao import selecionar_acao
from Execucao.utils.atividade import selecionar_atividade
from Execucao.utils.cidade import selecionar_cidade
from Execucao.utils.cm import selecionar_cm
from Execucao.utils.edificacao import selecionar_edificacao
from Execucao.utils.logradouro import selecionar_logradouro
from Execucao.utils.priorizacao import selecionar_priorizacao
from Execucao.utils.responsavel import selecionar_responsavel
from Execucao.utils.servico import selecionar_servico
from Execucao.utils.tecnologia import selecionar_tecnologia
from Execucao.utils.uf import selecionar_uf
from Execucao.utils.unidade_negocio import selecionar_unidade_negocio
from Execucao.utils.velocidade import selecionar_velocidade


# Decorator para tratamento de exceções
def handle_exceptions(func):

    def wrapper(driver, *args, **kwargs):
        try:
            return func(driver, *args, **kwargs)
        except Exception:
            print(f"Erro na função {func.__name__}")
            return None

    return wrapper


# Função auxiliar para preencher campos de texto
@handle_exceptions
def preencher_campo(driver, xpath, valor):
    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath)))

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {valor}")

        # Preencher com o valor convertido para string
        campo_input.send_keys(str(valor))

        print("Campo preenchido com sucesso.")

    except Exception:
        print(f"Erro ao preencher o campo")


# Função auxiliar para preencher campos de texto
@handle_exceptions
def preencher_campo_ctrl_a(driver, xpath, valor):
    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath)))

        # Clica no campo para focá-lo
        campo_input.click()

        # Seleciona todo o texto do campo com CTRL + A
        campo_input.send_keys(Keys.CONTROL, 'a')

        # Limpa o campo selecionado antes de preencher
        campo_input.send_keys(Keys.DELETE)

        print(f"Preenchendo o campo com o valor: {valor}")

        # Preenche com o valor convertido para string
        campo_input.send_keys(str(valor))

        print("Campo preenchido com sucesso.")

    except Exception:
        print(f"Erro ao preencher o campo")


# Função auxiliar para clicar em um elemento
@handle_exceptions
def clicar_no_elemento(driver, xpath):
    try:
        # Esperar até que o elemento esteja clicável
        elemento = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath)))

        # Clicar no elemento
        elemento.click()
        print(f"Clique no elemento com XPath '{xpath}' realizado com sucesso.")

        return elemento  # Retornar o elemento clicado (opcional)

    except Exception:
        print(f"Erro ao tentar clicar no elemento com XPath '{xpath}'")
        return None  # Retornar None em caso de erro


# Função auxiliar para selecionar opções (dropdowns, radio buttons)
@handle_exceptions
def selecionar_opcao(driver, xpath, valor):
    try:
        # Esperar até que o elemento esteja clicável
        opcao_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath)))

        # Clicar para abrir o menu/selecionar a opção
        opcao_input.click()
        print(f"Abrindo menu para selecionar a opção: {valor}")

        # Limpar o campo antes de inserir o novo valor
        opcao_input.clear()

        # Enviar a chave do valor desejado
        opcao_input.send_keys(str(valor))  # Selecionar o valor
        opcao_input.send_keys(Keys.ENTER)  # Confirmar a seleção

        print(f"Opção '{valor}' selecionada com sucesso.")

    except Exception as e:
        print(f"Erro ao tentar selecionar a opção '{valor}'")


@handle_exceptions
def selecionar_opcao_radio(driver, xpath, valor):
    try:
        # Espera até que a opção de radio button esteja clicável
        opcao_radio = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        # Clicar diretamente no radio button
        opcao_radio.click()
        print(f"Selecionando a opção: {valor}")
        
        # Pressiona TAB para mover o foco para o próximo elemento
        opcao_radio.send_keys(Keys.TAB)
        print("TAB pressionado para mover o foco.")

    except Exception:
        print(f"Erro ao selecionar a opção de radio button")

@handle_exceptions
def selecionar_opcao_radio_por_label_no_td(driver, td_xpath, label_text):
    try:
        # Espera até que o label com o texto desejado esteja clicável
        label = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, f"{td_xpath}//label[text()='{label_text}']"))
        )
        # Clica no label
        label.click()
        print(f"Selecionando o radio button com label: {label_text}")
    except Exception:
        print(f"Erro ao selecionar o radio button pelo label")


# Refatorando as funções originais para usar as funções auxiliares
@handle_exceptions
def preencher_campo_cir(driver, cod_cir):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[2]/input",
        cod_cir)


# @handle_exceptions
# def preencher_ponta(driver, ponta):
#     if ponta.lower() == 'a':
#         selecionar_opcao(driver, "//input[@type='radio' and @value='A']", 'A')
#     else:
#         selecionar_opcao(driver, "//input[@type='radio' and @value='B']", 'B')

@handle_exceptions
def preencher_ponta(driver, ponta):
    try:
        # Selecionar a opção baseada no valor de 'ponta'
        if ponta.lower() == 'a':
            selecionar_opcao(driver, "//input[@type='radio' and @value='A']", 'A')
        else:
            selecionar_opcao(driver, "//input[@type='radio' and @value='B']", 'B')

        # Verificar e lidar com possíveis pop-ups após a seleção
        try:
            # Aguarda o alerta por 5 segundos
            WebDriverWait(driver, 5).until(EC.alert_is_present())
            alert = driver.switch_to.alert  # Alterna para o alerta
            alert_text = alert.text  # Captura o texto do alerta
            print(f"Alerta detectado: {alert_text}")
            alert.accept()  # Aceita o alerta clicando em "OK"
            print("Pop-up fechado com sucesso. Clique em 'OK' realizado.")
        except TimeoutException:
            print("Nenhum alerta detectado dentro do tempo limite.")
        except UnexpectedAlertPresentException as e:
            print(f"Erro inesperado ao lidar com alerta: {e}")

    except Exception as e:
        print(f"Erro ao preencher a ponta '{ponta}': {e}")


@handle_exceptions
def preencher_campo_solid(driver, solid):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[6]/input",
        solid)


@handle_exceptions
def preencher_oe(driver, oe):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[2]/input",
        oe)


@handle_exceptions
def preencher_ots(driver):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[4]/input",
        'x')


@handle_exceptions
def preencher_priorizacao(driver):
    # Clica no elemento pai do <span> que contém a opção "Normal"
    xpath_priorizacao = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[4]/span[1]"
    xpath_priorizacao_input = "/html/body/span/span/span[1]/input"

    # Espera o elemento estar clicável e clica
    clicar_no_elemento(driver, xpath_priorizacao)

    selecionar_priorizacao(driver, xpath_priorizacao_input, 'Normal')


@handle_exceptions
def preencher_designacao(driver, designacao, servico):
    # Localiza o campo de input para a designação
    designacao_input = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[6]/input"
        )))

    # Remove o evento JavaScript de restrição de caracteres especiais
    driver.execute_script("arguments[0].removeAttribute('onkeypress');",
                          designacao_input)

    # Limpa o campo antes de inserir a nova designação
    designacao_input.clear()

    print(f"Designação recebida: {designacao}")

    # Verifica se o serviço é 'INTERNET'
    if servico == 'INTERNET':
        # Formata a designação com as barras
        designacao_formatada = f"{designacao[:3]}{designacao[3:5]}{designacao[5:]}"
    else:
        designacao_formatada = designacao

    # Preenche o campo com a designação formatada
    designacao_input.send_keys(designacao_formatada)

    print("Campo de designação preenchido com sucesso.")


@handle_exceptions
def preencher_servico(driver, servico, modalidade):
    # XPath relativo do <select> onde o serviço deve ser preenchido
    xpath_servico = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[2]/span[1]"
    xpath_servico_input = "/html/body/span/span/span[1]/input"

    # Clica no <select> para abrir o dropdown
    clicar_no_elemento(driver, xpath_servico)

    if modalidade == 'BLD':
        selecionar_servico(driver, xpath_servico_input, 'BLD')
    elif modalidade == 'RUD MPLS':
        selecionar_servico(driver, xpath_servico_input, 'MPLS')
    else:
        selecionar_servico(driver, xpath_servico_input, servico)


@handle_exceptions
def preencher_tecnologia(driver, tecnologia):
    xpath_tecnologia = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[6]/span[1]"
    xpath_tecnologia_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_tecnologia)

    selecionar_tecnologia(driver, xpath_tecnologia_input, tecnologia)


@handle_exceptions
def preencher_velocidade(driver, velocidade):
    xpath_velocidade = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[6]/td[2]/span[1]"
    xpath_velocidade_input = "/html/body/span/span/span[1]/input"

    # Clica no <select> para abrir o dropdown
    clicar_no_elemento(driver, xpath_velocidade)

    selecionar_velocidade(driver, xpath_velocidade_input, velocidade)


@handle_exceptions
def preencher_cm(driver, cm):
    xpath_cm = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[6]/td[4]/span[1]"
    xpath_cm_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_cm)

    selecionar_cm(driver, xpath_cm_input, cm)


@handle_exceptions
def preencher_responsavel(driver, responsavel):
    xpath_responsavel = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[2]/span[1]"
    xpath_responsavel_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_responsavel)

    selecionar_responsavel(driver, xpath_responsavel_input, responsavel)


@handle_exceptions
def preencher_agendamento_asta(driver, servico):
    if servico.lower() == 'vipline':
        selecionar_opcao(driver, "//input[@type='radio' and @value='Sim']",
                         'Sim')
    else:
        selecionar_opcao(driver, "//input[@type='radio' and @value='Não']",
                         'Não')


@handle_exceptions
def preencher_pabx(driver, proprietario_pabx):
    selecionar_opcao_radio(driver,
                           "//input[@type='radio' and @value='Cliente']",
                           'Cliente')
    print(f"Selecionando a opção: {proprietario_pabx}")


@handle_exceptions
def preencher_proprietario(driver, proprietario_router):
    print('Preenchendo campo Proprietário do Roteador')
    
    # Selecionando o radio button de "Embratel" clicando no label dentro do <td>
    selecionar_opcao_radio_por_label_no_td(driver,
                                           "//*[@id='MainContent_pnlCampos']/table/tbody/tr[10]/td[4]",
                                           "Embratel")



@handle_exceptions
def preencher_unidade_negocio(driver, unidade_negocio):
    xpath_unidade_negocio = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[4]/span[1]"
    xpath_unidade_negocio_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_unidade_negocio)

    selecionar_unidade_negocio(driver, xpath_unidade_negocio_input,
                               unidade_negocio)


@handle_exceptions
def preencher_atividade(driver, atividade):
    xpath_atividade = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[6]/span[1]"
    xpath_atividade_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_atividade)  # Clica no elemento de seleção

    selecionar_atividade(driver, xpath_atividade_input, atividade)


@handle_exceptions
def preencher_acao(driver, acao):
    xpath_acao = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[4]/span[1]"
    xpath_acao_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_acao)

    selecionar_acao(driver, xpath_acao_input, acao)


@handle_exceptions
def preencher_campo_razao(driver, razao):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[2]/td[2]/input",
        razao)


@handle_exceptions
def preencher_campo_razao_2(driver, razao):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[1]/td[2]/input",
        razao)


@handle_exceptions
def preencher_campo_fantasia(driver, cliente):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[3]/td[2]/input",
        cliente)


@handle_exceptions
def preencher_campo_fantasia_2(driver, cliente):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[2]/td[2]/input",
        cliente)


@handle_exceptions
def preencher_campo_cnpj(driver, cnpj):
    preencher_campo_ctrl_a(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[6]/td[2]/input",
        cnpj)


@handle_exceptions
def preencher_logradouro(driver, logradouro):
    xpath_logradouro = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[8]/td[2]/select"

    clicar_no_elemento(driver, xpath_logradouro)

    elemento_logradouro = driver.find_element(By.XPATH, xpath_logradouro)

    selecionar_logradouro(elemento_logradouro, logradouro)


@handle_exceptions
def preencher_endereco(driver, endereco_modificado):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[9]/td[2]/input",
        endereco_modificado)


@handle_exceptions
def preencher_endereco_2(driver, endereco_modificado):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[3]/td[2]/input",
        endereco_modificado)


@handle_exceptions
def preencher_campo_numero(driver, numero):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[10]/td[2]/input",
        numero)


@handle_exceptions
def preencher_campo_complemento(driver, complemento):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[10]/td[4]/input",
        complemento)


@handle_exceptions
def preencher_edificacao(driver, edificacao):
    xpath_edificacao = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[11]/td[2]/select"

    clicar_no_elemento(driver, xpath_edificacao)

    elemento_edificacao = driver.find_element(By.XPATH, xpath_edificacao)

    selecionar_edificacao(elemento_edificacao, edificacao)


@handle_exceptions
def preencher_campo_bairro(driver, bairro):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[11]/td[4]/input",
        bairro)


@handle_exceptions
def preencher_campo_cep(driver, cep):
    preencher_campo_ctrl_a(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[12]/td[2]/input",
        cep)


@handle_exceptions
def preencher_uf(driver, uf):
    xpath_uf = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[13]/td[2]/select"

    clicar_no_elemento(driver, xpath_uf)

    elemento_uf = driver.find_element(By.XPATH, xpath_uf)

    selecionar_uf(elemento_uf, uf)


@handle_exceptions
def preencher_uf_2(driver, uf):
    xpath_uf = "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[2]/select"

    clicar_no_elemento(driver, xpath_uf)

    elemento_uf = driver.find_element(By.XPATH, xpath_uf)

    selecionar_uf(elemento_uf, uf)


@handle_exceptions
def preencher_cidade(driver, uf, cidade):
    xpath_cidade = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[13]/td[4]/select"

    clicar_no_elemento(driver, xpath_cidade)

    # Localiza o elemento do dropdown da cidade
    elemento_cidade = driver.find_element(By.XPATH, xpath_cidade)

    # Seleciona a cidade utilizando a nova função
    selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions
def preencher_cidade_2(driver, uf, cidade):
    xpath_cidade = "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[4]/select"

    clicar_no_elemento(driver, xpath_cidade)

    # Localiza o elemento do dropdown da cidade
    elemento_cidade = driver.find_element(By.XPATH, xpath_cidade)

    # Seleciona a cidade utilizando a nova função
    selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions
def preencher_campo_cnl(driver, cnl):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[14]/td[2]/input",
        cnl)


@handle_exceptions
def preencher_campo_contato(driver, nome_contato):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[15]/td[2]/input",
        nome_contato)


@handle_exceptions
def preencher_campo_tel_cel(driver, contato):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[15]/td[4]/input",
        contato)


@handle_exceptions
def preencher_campo_conta(driver, conta):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[17]/td[2]/input",
        conta)


@handle_exceptions
def preencher_campo_subconta(driver, subconta):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[17]/td[4]/input",
        subconta)


@handle_exceptions
def clicar_salvar_avancar(driver):
    try:
        # Aguarde a invisibilidade de qualquer modal ou overlay
        WebDriverWait(driver, 20).until(
            EC.invisibility_of_element_located(
                (By.CLASS_NAME, "fancybox-wrap")))

        # Defina um tempo máximo para rolar e verificar os botões
        max_attempts = 3  # Número máximo de tentativas de rolagem
        attempts = 0

        while attempts < max_attempts:
            try:
                # Tente encontrar o botão 'Salvar e Avançar'
                botao_salvar_avancar = WebDriverWait(driver, 20).until(
                    EC.element_to_be_clickable(
                        (By.ID, "MainContent_btnSalvarAvancar")))
                botao_salvar_avancar.click()
                print(
                    "Clique no botão 'Salvar e Avançar' realizado com sucesso."
                )
                return
            except TimeoutException:
                print(
                    "Botão 'Salvar e Avançar' não encontrado, rolando para baixo..."
                )
                driver.execute_script(
                    "window.scrollTo(0, document.body.scrollHeight);")
                attempts += 1
                time.sleep(0.5)  # Espera um pouco antes de tentar novamente

        # Se não encontrar o botão 'Salvar e Avançar', tente clicar no botão 'Salvar'
        try:
            botao_salvar = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.ID, "MainContent_btnSalvar")))
            botao_salvar.click()
            print("Clique no botão 'Salvar' realizado com sucesso.")

        except TimeoutException:
            print("Nenhum botão encontrado após rolagem.")

    except Exception:
        print("Erro ao clicar nos botões 'Salvar' ou 'Salvar e Avançar'")


@handle_exceptions
def clicar_salvar_cliente(driver):
    try:
        botao_salvar = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.ID, "MainContent_btnSalvarNovo")))
        botao_salvar.click()
        print("Clique no botão 'Salvar' realizado com sucesso.")

    except TimeoutException:
        print("Botão 'Salvar' não encontrado.")


@handle_exceptions
def proximo_status(driver):
    try:
        # Clicar no botão 'Em Agendamento'
        botao_agendamento = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.ID, "MainContent_rdoItemFase_1")))
        botao_agendamento.click()
        print("Clique no botão 'Em Agendamento' realizado com sucesso.")

        # Clicar no botão 'OK'
        botao_ok = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable(
                (By.ID, "MainContent_btnAplicarNovaFase_FaseStatus")))
        botao_ok.click()
        print("Clique no botão 'OK' realizado com sucesso.")

        # Tratar possíveis alertas após clicar no botão 'OK'
        tratar_alerta(driver)

    except Exception:
        print("Erro ao clicar nos botões")
