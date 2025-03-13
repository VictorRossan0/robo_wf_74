import re
import time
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


def limpar_e_separar_endereco(endereco):
    """
    Limpa e separa o endereço com base no formato:
    LOGRADOURO, NÚMERO, COMPLEMENTO, BAIRRO, 0, UF, CIDADE
    """
    endereco = re.sub(r"^(endereço[:\s]*|de[:\s]*|aq1[:\s]*)",
                      "",
                      endereco,
                      flags=re.IGNORECASE)

    # Divide o endereço pelos campos conhecidos
    partes = endereco.split(", ")
    if len(partes) < 7:
        return {
            "endereco": "N/A",
            "logradouro": "N/A",
            "numero": "N/A",
            "complemento": "N/A",
            "bairro": "N/A",
            "cidade": "N/A",
            "uf": "N/A",
            "cep": "99999999",
        }

    logradouro = partes[0]
    numero = partes[1]
    complemento = partes[2] if partes[2] != "-" else "N/A"
    bairro = partes[3]
    uf = partes[5]
    cidade = partes[6]
    
    tipo_logradouro = logradouro.split()[0]  # Ex: "RUA"

    return {
        "endereco": endereco,
        "logradouro": tipo_logradouro,
        "numero": numero,
        "complemento": complemento,
        "bairro": bairro,
        "cidade": cidade,
        "uf": uf,
        "cep": "99999999",  # CEP não fornecido no formato
    }


def separar_conta_subconta(cc):
    """
    Divide a conta corrente em conta e subconta.
    """
    cc = str(cc)
    subconta = cc[-4:]
    conta = cc[:-4] if len(cc) > 4 else ""
    return conta, subconta


def novo_cliente(driver, razao, cliente, cnpj, cc, endereco, cnl, contato):
    """
    Função para cadastrar um novo cliente no sistema.
    """
    # Limpa e separa os componentes do endereço
    endereco_completo = limpar_e_separar_endereco(endereco)

    # Extrai o logradouro do dicionário retornado
    endereco_modificado = endereco_completo["endereco"]
    tipo_logradouro = endereco_completo["logradouro"]
    numero = endereco_completo["numero"]
    cidade = endereco_completo["cidade"]
    complemento = endereco_completo["complemento"]
    bairro = endereco_completo["bairro"]
    uf = endereco_completo["uf"]
    cep = endereco_completo["cep"]

    # Extrai a conta e a subconta da variável cc
    conta, subconta = separar_conta_subconta(cc)

    # Localiza o botão "Cliente" pelo Selenium
    button_cliente = driver.find_element(By.XPATH,
                                         '//a[contains(text(), "Cliente")]')

    if button_cliente:
        button_cliente.click()
    print("Click em 'Cliente'")

    espera_gif_carregamento(driver)

    new_cliente = espera_elemento_selecionavel(
        '//*[@id="MainContent_btnNovoEndereco"]', driver)
    new_cliente.click()
    print("Click em 'Novo Cliente'")

    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]')))
    print("Página de consulta carregada com sucesso")

    print('Preenchendo campo Razão Social')
    preencher_campo_razao(driver, razao)

    print('Preenchendo campo Nome Fantasia')
    preencher_campo_fantasia(driver, cliente)

    print('Preenchendo campo CNPJ')
    preencher_campo_cnpj(driver, cnpj)

    time.sleep(3)

    print('Preenchendo campo Tipo de Logradouro')
    preencher_logradouro(driver, tipo_logradouro)

    print('Preenchendo campo Nome do Logradouro')
    preencher_endereco(driver, endereco_modificado)

    print('Preenchendo campo Numero')
    preencher_campo_numero(driver, numero)

    print('Preenchendo campo Complemento')
    preencher_campo_complemento(driver, complemento)

    time.sleep(3)

    print('Preenchendo campo Edificação')
    preencher_edificacao(driver, "Prédio")

    print('Preenchendo campo Bairro')
    preencher_campo_bairro(driver, bairro)

    print('Preenchendo campo CEP')
    preencher_campo_cep(driver, cep)

    print('Preenchendo campo UF')
    preencher_uf(driver, uf)

    espera_gif_carregamento(driver)

    print('Preenchendo campo Cidade')
    preencher_cidade(driver, uf, cidade)

    print('Preenchendo campo CNL')
    preencher_campo_cnl(driver, cnl)

    time.sleep(3)

    print('Preenchendo campo Nome Contato')
    preencher_campo_contato(driver, "SAMUEL SILVA")

    print('Preenchendo campo Telefone/Celular')
    preencher_campo_tel_cel(driver, contato)

    print('Preenchendo campo Conta Corrente')
    preencher_campo_conta(driver, conta)

    print('Preenchendo campo SubConta')
    preencher_campo_subconta(driver, subconta)

    time.sleep(3)

    clicar_salvar_cliente(driver)

    tratar_alerta(driver)

    espera_gif_carregamento(driver)
