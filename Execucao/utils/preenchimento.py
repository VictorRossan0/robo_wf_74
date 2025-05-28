import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, UnexpectedAlertPresentException
from selenium.common.exceptions import (
    ElementNotInteractableException,
    StaleElementReferenceException,
    InvalidElementStateException,
)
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


def handle_exceptions(func):
    def wrapper(driver, *args, **kwargs):
        try:
            return func(driver, *args, **kwargs)
        except ElementNotInteractableException:
            logging.error(f"O elemento na função {func.__name__} não está interativo. Verifique se está visível.")
        except StaleElementReferenceException:
            logging.error(f"O elemento na função {func.__name__} não está mais disponível no DOM.")
        except InvalidElementStateException:
            logging.error(f"Estado inválido do elemento na função {func.__name__}. Verifique se ele está habilitado.")
        except Exception:
            logging.exception(f"Erro inesperado na função {func.__name__}")
        return None  # Retorna explicitamente para não continuar com execução errada

    return wrapper


# Função auxiliar para preencher campos de texto
@handle_exceptions
def preencher_campo(driver, xpath, valor):
    campo_input = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath)))
    campo_input.clear()
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    campo_input.send_keys(str(valor))
    logging.info("Campo preenchido com sucesso.")


# Função auxiliar para preencher campos de texto
@handle_exceptions
def preencher_campo_ctrl_a(driver, xpath, valor):
    campo_input = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath)))
    campo_input.click()
    campo_input.send_keys(Keys.CONTROL, 'a')
    campo_input.send_keys(Keys.DELETE)
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    campo_input.send_keys(str(valor))
    logging.info("Campo preenchido com sucesso.")


# Função auxiliar para clicar em um elemento
@handle_exceptions
def clicar_no_elemento(driver, xpath):
    elemento = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath)))
    elemento.click()
    logging.info(f"Clique no elemento com XPath '{xpath}' realizado com sucesso.")
    return elemento


# Função auxiliar para selecionar opções (dropdowns, radio buttons)
@handle_exceptions
def selecionar_opcao(driver, xpath, valor):
    opcao_input = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath)))
    opcao_input.click()
    logging.info(f"Abrindo menu para selecionar a opção: {valor}")
    opcao_input.clear()
    opcao_input.send_keys(str(valor))
    opcao_input.send_keys(Keys.ENTER)
    logging.info(f"Opção '{valor}' selecionada com sucesso.")


@handle_exceptions
def selecionar_opcao_radio(driver, xpath, valor):
    opcao_radio = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )
    opcao_radio.click()
    logging.info(f"Selecionando a opção: {valor}")
    opcao_radio.send_keys(Keys.TAB)
    logging.info("TAB pressionado para mover o foco.")


@handle_exceptions
def selecionar_opcao_radio_por_label_no_td(driver, td_xpath, label_text):
    label = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, f"{td_xpath}//label[text()='{label_text}']"))
    )
    label.click()
    logging.info(f"Selecionando o radio button com label: {label_text}")


# Refatorando as funções originais para usar as funções auxiliares
@handle_exceptions
def preencher_campo_cir(driver, cod_cir):
    preencher_campo(
        driver,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[2]/input",
        cod_cir)

@handle_exceptions
def preencher_ponta(driver, ponta):
    try:
        # Selecionar a opção baseada no valor de 'ponta'
        if ponta.lower() == 'a':
            selecionar_opcao(driver, "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[4]/span[1]/span[1]/input", 'A')
        else:
            selecionar_opcao(driver, "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[4]/span[1]/span[2]/input", 'B')

        # Verificar e lidar com possíveis pop-ups após a seleção
        try:
            # Aguarda o alerta por 5 segundos
            WebDriverWait(driver, 15).until(EC.alert_is_present())
            alert = driver.switch_to.alert  # Alterna para o alerta
            logging.warning(f"Alerta detectado")
            alert.accept()  # Aceita o alerta clicando em "OK"
            logging.info("Pop-up fechado com sucesso. Clique em 'OK' realizado.")
        except TimeoutException:
            logging.debug("Nenhum alerta detectado dentro do tempo limite.")
        except UnexpectedAlertPresentException:
            logging.exception(f"Erro inesperado ao lidar com alerta")
    except Exception:
        logging.exception(f"Erro ao preencher a ponta '{ponta}'")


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
    designacao_input = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[6]/input"
        )))

    # Remove o evento JavaScript de restrição de caracteres especiais
    driver.execute_script("arguments[0].removeAttribute('onkeypress');",
                          designacao_input)

    # Limpa o campo antes de inserir a nova designação
    designacao_input.clear()

    logging.info(f"Designação recebida: {designacao}")

    # Verifica se o serviço é 'INTERNET'
    if servico == 'INTERNET':
        # Formata a designação com as barras
        designacao_formatada = f"{designacao[:3]}{designacao[3:5]}{designacao[5:]}"
    else:
        designacao_formatada = designacao

    # Preenche o campo com a designação formatada
    designacao_input.send_keys(designacao_formatada)

    logging.info("Campo de designação preenchido com sucesso.")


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
        selecionar_opcao(driver, "//input[@type='radio' and @value='Sim']", 'Sim')
    else:
        selecionar_opcao(driver, "//input[@type='radio' and @value='Não']", 'Não')


@handle_exceptions
def preencher_pabx(driver, proprietario_pabx):
    selecionar_opcao_radio(driver, "//input[@type='radio' and @value='Cliente']", 'Cliente')
    logging.info(f"Selecionando a opção: {proprietario_pabx}")


@handle_exceptions
def preencher_proprietario(driver, proprietario_router):
    logging.info('Preenchendo campo Proprietário do Roteador')
    selecionar_opcao_radio_por_label_no_td(driver,
                                           "//*[@id='MainContent_pnlCampos']/table/tbody/tr[10]/td[4]",
                                           "Embratel")



@handle_exceptions
def preencher_unidade_negocio(driver, unidade_negocio):
    xpath_unidade_negocio = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[4]/span[1]"
    xpath_unidade_negocio_input = "/html/body/span/span/span[1]/input"

    clicar_no_elemento(driver, xpath_unidade_negocio)

    selecionar_unidade_negocio(driver, xpath_unidade_negocio_input, unidade_negocio)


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
    elemento_cidade = driver.find_element(By.XPATH, xpath_cidade)
    selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions
def preencher_cidade_2(driver, uf, cidade):
    xpath_cidade = "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[4]/select"
    clicar_no_elemento(driver, xpath_cidade)
    elemento_cidade = driver.find_element(By.XPATH, xpath_cidade)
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
        WebDriverWait(driver, 30).until(
            EC.invisibility_of_element_located(
                (By.CLASS_NAME, "fancybox-wrap")))

        # Defina um tempo máximo para rolar e verificar os botões
        max_attempts = 3  # Número máximo de tentativas de rolagem
        attempts = 0

        while attempts < max_attempts:
            try:
                # Tente encontrar o botão 'Salvar e Avançar'
                botao_salvar_avancar = WebDriverWait(driver, 30).until(
                    EC.element_to_be_clickable(
                        (By.ID, "MainContent_btnSalvarAvancar")))
                botao_salvar_avancar.click()
                logging.info(
                    "Clique no botão 'Salvar e Avançar' realizado com sucesso."
                )
                return True
            except TimeoutException:
                logging.warning(
                    "Botão 'Salvar e Avançar' não encontrado, rolando para baixo..."
                )
                driver.execute_script(
                    "window.scrollTo(0, document.body.scrollHeight);")
                attempts += 1
                time.sleep(0.5)  # Espera um pouco antes de tentar novamente

        # Se não encontrar o botão 'Salvar e Avançar', tente clicar no botão 'Salvar'
        try:
            botao_salvar = WebDriverWait(driver, 30).until(
                EC.element_to_be_clickable((By.ID, "MainContent_btnSalvar")))
            botao_salvar.click()
            logging.info("Clique no botão 'Salvar' realizado com sucesso.")
            return True
        except TimeoutException:
            logging.error("Nenhum botão encontrado após rolagem.")
            return False
    except Exception:
        logging.exception("Erro ao clicar nos botões 'Salvar' ou 'Salvar e Avançar'")
        return False


@handle_exceptions
def clicar_salvar_cliente(driver):
    try:
        botao_salvar = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.ID, "MainContent_btnSalvarNovo")))
        botao_salvar.click()
        logging.info("Clique no botão 'Salvar' realizado com sucesso.")
        return True
    except TimeoutException:
        logging.error("Botão 'Salvar' não encontrado.")
        return False


@handle_exceptions
def proximo_status(driver):
    try:
        # Clicar no botão 'Em Agendamento'
        botao_agendamento = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.ID, "MainContent_rdoItemFase_1")))
        botao_agendamento.click()
        logging.info("Clique no botão 'Em Agendamento' realizado com sucesso.")

        # Clicar no botão 'OK'
        botao_ok = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable(
                (By.ID, "MainContent_btnAplicarNovaFase_FaseStatus")))
        botao_ok.click()
        logging.info("Clique no botão 'OK' realizado com sucesso.")

        # Tratar possíveis alertas após clicar no botão 'OK'
        tratar_alerta(driver)

        return True
    except Exception:
        logging.exception("Erro ao clicar nos botões para avançar status")
        return False
