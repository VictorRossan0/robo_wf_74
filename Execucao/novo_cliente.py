import re
import asyncio
import logging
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


async def novo_cliente(page, razao, cliente, cnpj, cc, endereco, cnl, contato):
    """
    Preenche os dados de um novo cliente no sistema.
    Assume que já está na página correta de cadastro de cliente.

    Parâmetros:
    - page: Page do Playwright.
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

        # 3º Passo: Clicar no botão "Novo Cliente"
        try:
            # Aguardar a página estar carregada após o clique em "Cliente"
            await page.wait_for_load_state('networkidle', timeout=15000)
            await asyncio.sleep(2)
            
            # Múltiplos seletores para encontrar o botão "Novo Cliente"
            seletores_novo_cliente = [
                '//*[@id="MainContent_btnNovoEndereco"]',  # Seletor ID correto
                '//input[@name="ctl00$MainContent$btnNovoEndereco"]',  # Seletor por name
                '//input[@value="Novo Cliente"]',  # Seletor por value
                '/html/body/form/div[3]/div[2]/div[1]/table/tbody/tr[10]/td/input[2]',  # XPath absoluto
                '//input[@type="submit"][contains(@value, "Novo Cliente")]'  # Seletor por tipo e valor
            ]
            
            novo_cliente_botao = None
            for seletor in seletores_novo_cliente:
                try:
                    novo_cliente_botao = await page.wait_for_selector(seletor, timeout=10000)
                    if novo_cliente_botao:
                        logging.info(f"Botão 'Novo Cliente' encontrado com seletor: {seletor}")
                        break
                except Exception as e:
                    logging.debug(f"Seletor {seletor} para Novo Cliente falhou: {e}")
                    continue
            
            if novo_cliente_botao:
                await novo_cliente_botao.click()
                logging.info("Click em 'Novo Cliente'")
                await espera_gif_carregamento(page)
                
                # Aguardar a página de cadastro carregar
                await page.wait_for_selector('//*[@id="Form1"]', timeout=20000)
                logging.info("Página de cadastro de cliente carregada")
            else:
                logging.error("Botão 'Novo Cliente' não encontrado")
                return False
                
        except Exception as e:
            logging.error(f"Erro ao clicar no botão 'Novo Cliente': {e}")
            return False

        # 4º Passo: Preencher todos os campos
        logging.info('Preenchendo campo Razão Social')
        await preencher_campo_razao(page, razao)

        logging.info('Preenchendo campo Nome Fantasia')
        await preencher_campo_fantasia(page, cliente)

        logging.info('Preenchendo campo CNPJ')
        await preencher_campo_cnpj(page, cnpj)

        await preencher_logradouro(page, logradouro)
        logging.info('Preenchendo campo Tipo de Logradouro')

        await preencher_endereco(page, endereco_modificado)
        logging.info('Preenchendo campo Nome do Logradouro')

        await preencher_campo_numero(page, numero)
        logging.info('Preenchendo campo Numero')

        await preencher_campo_complemento(page, complemento)
        logging.info('Preenchendo campo Complemento')

        await preencher_edificacao(page, "Prédio")
        logging.info('Preenchendo campo Edificação')

        await preencher_campo_bairro(page, bairro)
        logging.info('Preenchendo campo Bairro')

        await preencher_campo_cep(page, cep)
        logging.info('Preenchendo campo CEP')

        await preencher_uf(page, uf)
        logging.info('Preenchendo campo UF')

        await espera_gif_carregamento(page)

        await preencher_cidade(page, uf, cidade)
        logging.info('Preenchendo campo Cidade')

        await preencher_campo_cnl(page, cnl)
        logging.info('Preenchendo campo CNL')

        await preencher_campo_contato(page, "X")
        logging.info('Preenchendo campo Nome Contato')

        await preencher_campo_tel_cel(page, contato)
        logging.info('Preenchendo campo Telefone/Celular')

        await preencher_campo_conta(page, conta)
        logging.info('Preenchendo campo Conta Corrente')

        await preencher_campo_subconta(page, subconta)
        logging.info('Preenchendo campo SubConta')

        await clicar_salvar_cliente(page)
        logging.info('Clicou em Salvar Cliente')

        await tratar_alerta(page)
        await espera_gif_carregamento(page)
        logging.info('Cliente cadastrado com sucesso.')
        return True

    except Exception:
        logging.exception(f"Erro ao cadastrar novo cliente")
        return False
