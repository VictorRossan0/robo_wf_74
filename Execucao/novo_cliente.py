import re
import time
import logging
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
from Execucao.services.tratar_alerta import tratar_alerta
from Execucao.utils.preenchimento import (
    clicar_salvar_cliente, preencher_campo_bairro, preencher_campo_cep,
    preencher_campo_cnl, preencher_campo_cnpj, preencher_campo_complemento,
    preencher_campo_conta, preencher_campo_contato, preencher_campo_fantasia,
    preencher_campo_numero, preencher_campo_razao, preencher_campo_subconta,
    preencher_campo_tel_cel, preencher_cidade, preencher_edificacao,
    preencher_endereco, preencher_logradouro, preencher_uf)


def extrair_logradouro(endereco):
    match_numero = re.search(r"^(.*?)\s*Número", endereco)
    if match_numero:
        return match_numero.group(1).strip()

    match_nro = re.search(r"^(.*?)\s*NRO", endereco)
    if match_nro:
        return match_nro.group(1).strip()

    return "N/A"

def extrair_numero(endereco):
    match_numero = re.search(r"\bNúmero[:\s]*([\w-]+)", endereco, flags=re.IGNORECASE)
    if match_numero:
        return match_numero.group(1).strip()

    match_nro = re.search(r"\bNRO[:\s]*([\w-]+)", endereco, flags=re.IGNORECASE)
    if match_nro:
        return match_nro.group(1).strip()

    return "N/A"

def extrair_bairro(endereco):
    match_bairro = re.search(r"\bBairro[:\s]*([\w\s]+?)(?=\s*(Cidade|UF|CEP|$))", endereco, flags=re.IGNORECASE)
    if match_bairro:
        return match_bairro.group(1).strip()
    return "N/A"

def extrair_cidade(endereco):
    # Verifica se "Cidade" está presente no endereço
    if 'Cidade' in endereco:
        # Expressão regular para capturar a cidade após a palavra "Cidade" sem pegar parte anterior
        match_cidade = re.search(r"(\w+\s+\w+)\s+Cidade\s+([\w\s]+?)(?=\s*(UF|CEP|$))", endereco, flags=re.IGNORECASE)
        if match_cidade:
            return match_cidade.group(2).strip()  # Retorna a cidade após "Cidade"
    
    # Caso não encontre a palavra "Cidade", aplica uma extração normal
    match_cidade = re.search(r"\bCidade\s*([\w\s]+?)\s*(?=\s*UF|CEP|$)", endereco, flags=re.IGNORECASE)
    if match_cidade:
        return match_cidade.group(1).strip()
    
    return "N/A"


def extrair_complemento(endereco):
    match_complemento = re.search(r"\bComplemento[:\s]*([\w\s-]+?)(?=\s*(Bairro|Cidade|UF|CEP|$))", endereco, flags=re.IGNORECASE)
    if match_complemento:
        return match_complemento.group(1).strip()
    return "N/A"

def extrair_uf(endereco):
    match_uf = re.search(r"\bUF[:\s]*([A-Z]{2})", endereco, flags=re.IGNORECASE)
    if match_uf:
        return match_uf.group(1).strip()
    return "N/A"

def extrair_cep(endereco):
    match_cep = re.search(r"\bCEP[:\s]*(\d{5}-?\d{3})", endereco, flags=re.IGNORECASE)
    if match_cep:
        return match_cep.group(1).strip()
    return "N/A"


def limpar_e_separar_endereco(endereco):
    endereco = re.sub(r"^(endereço[:\s]*|de[:\s]*|aq1[:\s]*)", "", endereco, flags=re.IGNORECASE)
    
    logradouro_completo = extrair_logradouro(endereco)
    numero = extrair_numero(endereco)
    complemento = extrair_complemento(endereco)
    bairro = extrair_bairro(endereco)
    cidade = extrair_cidade(endereco)
    uf = extrair_uf(endereco)
    cep = extrair_cep(endereco)
    
    logradouro = logradouro_completo.split()[0] if logradouro_completo else "N/A"
    endereco = logradouro_completo if logradouro_completo else "N/A"
    
    return {
        "endereco": endereco,
        "logradouro": logradouro,
        "numero": numero,
        "complemento": complemento,
        "bairro": bairro,
        "cidade": cidade,
        "uf": uf,
        "cep": cep,
    }


def separar_conta_subconta(cc):
    # Garante que cc é uma string para manipulação de índices
    cc = str(cc)

    # Pega os últimos 4 dígitos para a subconta
    subconta = cc[-4:]

    # O restante dos dígitos forma a conta
    conta = cc[:-4] if len(cc) > 4 else ""

    return conta, subconta


def novo_cliente(driver, razao, cliente, cnpj, cc, endereco, cnl, contato):
    """
    Cadastra um novo cliente no sistema.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - razao, cliente, cnpj, cc, endereco, cnl, contato: Dados do cliente.

    Retorna:
    - True se cadastro for bem-sucedido, False caso contrário.
    """
    try:
        endereco_completo = limpar_e_separar_endereco(endereco)
        endereco_modificado = endereco_completo["endereco"]
        logradouro = endereco_completo["logradouro"]
        numero = endereco_completo["numero"]
        cidade = endereco_completo["cidade"]
        complemento = endereco_completo["complemento"]
        bairro = endereco_completo["bairro"]
        uf = endereco_completo["uf"]
        cep = endereco_completo["cep"]

        conta, subconta = separar_conta_subconta(cc)

        button_cliente = driver.find_element(
            By.XPATH, '//a[contains(text(), "Cliente")]')
        if button_cliente:
            button_cliente.click()
        logging.info("Click em 'Cliente'")

        espera_gif_carregamento(driver)

        new_cliente = espera_elemento_selecionavel(
            '//*[@id="MainContent_btnNovoEndereco"]', driver)
        new_cliente.click()
        logging.info("Click em 'Novo Cliente'")

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]')))
        logging.info("Página de consulta carregada com sucesso")

        logging.info('Preenchendo campo Razão Social')
        preencher_campo_razao(driver, razao)

        logging.info('Preenchendo campo Nome Fantasia')
        preencher_campo_fantasia(driver, cliente)

        logging.info('Preenchendo campo CNPJ')
        preencher_campo_cnpj(driver, cnpj)

        preencher_logradouro(driver, logradouro)
        logging.info('Preenchendo campo Tipo de Logradouro')

        preencher_endereco(driver, endereco_modificado)
        logging.info('Preenchendo campo Nome do Logradouro')

        preencher_campo_numero(driver, numero)
        logging.info('Preenchendo campo Numero')

        preencher_campo_complemento(driver, complemento)
        logging.info('Preenchendo campo Complemento')

        preencher_edificacao(driver, "Prédio")
        logging.info('Preenchendo campo Edificação')

        preencher_campo_bairro(driver, bairro)
        logging.info('Preenchendo campo Bairro')

        preencher_campo_cep(driver, cep)
        logging.info('Preenchendo campo CEP')

        preencher_uf(driver, uf)
        logging.info('Preenchendo campo UF')

        espera_gif_carregamento(driver)

        preencher_cidade(driver, uf, cidade)
        logging.info('Preenchendo campo Cidade')

        preencher_campo_cnl(driver, cnl)
        logging.info('Preenchendo campo CNL')

        preencher_campo_contato(driver, "X")
        logging.info('Preenchendo campo Nome Contato')

        preencher_campo_tel_cel(driver, contato)
        logging.info('Preenchendo campo Telefone/Celular')

        preencher_campo_conta(driver, conta)
        logging.info('Preenchendo campo Conta Corrente')

        preencher_campo_subconta(driver, subconta)
        logging.info('Preenchendo campo SubConta')

        clicar_salvar_cliente(driver)
        logging.info('Clicou em Salvar Cliente')

        tratar_alerta(driver)
        espera_gif_carregamento(driver)
        logging.info('Cliente cadastrado com sucesso.')
        return True

    except Exception as e:
        logging.exception(f"Erro ao cadastrar novo cliente: {e}")
        return False
