import asyncio
import logging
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


def handle_exceptions_async(func):
    async def wrapper(page, *args, **kwargs):
        try:
            return await func(page, *args, **kwargs)
        except Exception:
            logging.exception(f"Erro inesperado na função {func.__name__}.")
            return None
    return wrapper


# Funções auxiliares para preencher campos de texto
@handle_exceptions_async
async def preencher_campo(page, xpath, valor):
    campo_input = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=30000)
    await campo_input.clear()
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    await campo_input.fill(str(valor))
    logging.info("Campo preenchido com sucesso.")


@handle_exceptions_async
async def preencher_campo_ctrl_a(page, xpath, valor):
    campo_input = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=30000)
    await campo_input.click()
    await campo_input.press("Control+a")
    await campo_input.press("Delete")
    await campo_input.fill(str(valor))
    logging.info(f"Preenchendo o campo com o valor: {valor}")
    logging.info("Campo preenchido com sucesso.")


# Função auxiliar para clicar em um elemento
@handle_exceptions_async
async def clicar_no_elemento(page, xpath):
    elemento = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=30000)
    await elemento.click()
    logging.info(f"Clique no elemento com XPath '{xpath}' realizado com sucesso.")
    return elemento


# Função auxiliar para selecionar opções (dropdowns, radio buttons)
@handle_exceptions_async
async def selecionar_opcao(page, xpath, valor):
    opcao_input = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=30000)
    await opcao_input.click()
    logging.info(f"Abrindo menu para selecionar a opção: {valor}")
    await opcao_input.fill("")
    await opcao_input.fill(str(valor))
    await opcao_input.press("Enter")
    logging.info(f"Opção '{valor}' selecionada com sucesso.")


@handle_exceptions_async
async def selecionar_opcao_radio(page, xpath, valor):
    opcao_radio = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=30000)
    await opcao_radio.click()
    logging.info(f"Selecionando a opção: {valor}")
    await opcao_radio.press("Tab")
    logging.info("TAB pressionado para mover o foco.")


@handle_exceptions_async
async def selecionar_opcao_radio_por_label_no_td(page, td_xpath, label_text):
    label = await page.wait_for_selector(f'xpath={td_xpath}//label[text()="{label_text}"]', state='visible', timeout=30000)
    await label.click()
    logging.info(f"Selecionando o radio button com label: {label_text}")


# Funções principais de preenchimento
@handle_exceptions_async
async def preencher_campo_cir(page, cod_cir):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[2]/input",
        cod_cir)

@handle_exceptions_async
async def preencher_ponta(page, ponta):
    try:
        # Selecionar a opção baseada no valor de 'ponta'
        if ponta.lower() == 'a':
            await selecionar_opcao(page, "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[4]/span[1]/span[1]/input", 'A')
        else:
            await selecionar_opcao(page, "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[4]/span[1]/span[2]/input", 'B')

        # Aguarda um pouco para possíveis alertas
        await asyncio.sleep(2)
        await tratar_alerta(page)

    except Exception:
        logging.exception(f"Erro ao preencher a ponta '{ponta}'")


@handle_exceptions_async
async def preencher_campo_solid(page, solid):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[6]/input",
        solid)


@handle_exceptions_async
async def preencher_oe(page, oe):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[2]/input",
        oe)


@handle_exceptions_async
async def preencher_ots(page):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[4]/input",
        'x')


@handle_exceptions_async
async def preencher_priorizacao(page):
    xpath_priorizacao = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[4]/span[1]"
    xpath_priorizacao_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_priorizacao)
    await selecionar_priorizacao(page, xpath_priorizacao_input, 'Normal')


@handle_exceptions_async
async def preencher_designacao(page, designacao, servico):
    # Localiza o campo de input para a designação
    designacao_input = await page.wait_for_selector(
        'xpath=/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[3]/td[6]/input',
        state='visible', timeout=30000)

    # Remove o evento JavaScript de restrição de caracteres especiais
    await page.evaluate("arguments[0].removeAttribute('onkeypress');", designacao_input)

    # Limpa o campo antes de inserir a nova designação
    await designacao_input.fill("")

    logging.info(f"Designação recebida: {designacao}")

    # Verifica se o serviço é 'INTERNET'
    if servico == 'INTERNET':
        # Formata a designação com as barras
        designacao_formatada = f"{designacao[:3]}{designacao[3:5]}{designacao[5:]}"

        # Preenche o campo com a designação formatada
        await designacao_input.fill(designacao_formatada)
    else:
        await designacao_input.fill(designacao)

    logging.info("Campo de designação preenchido com sucesso.")


@handle_exceptions_async
async def preencher_servico(page, servico, modalidade):
    xpath_servico = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[2]/span[1]"
    xpath_servico_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_servico)

    if modalidade == 'BLD':
        await selecionar_servico(page, xpath_servico_input, 'BLD')
    elif modalidade == 'RUD MPLS':
        await selecionar_servico(page, xpath_servico_input, 'MPLS')
    else:
        await selecionar_servico(page, xpath_servico_input, servico)


@handle_exceptions_async
async def preencher_tecnologia(page, tecnologia):
    xpath_tecnologia = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[6]/span[1]"
    xpath_tecnologia_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_tecnologia)
    await selecionar_tecnologia(page, xpath_tecnologia_input, tecnologia)


@handle_exceptions_async
async def preencher_velocidade(page, velocidade):
    xpath_velocidade = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[6]/td[2]/span[1]"
    xpath_velocidade_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_velocidade)
    await selecionar_velocidade(page, xpath_velocidade_input, velocidade)


@handle_exceptions_async
async def preencher_cm(page, cm):
    xpath_cm = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[6]/td[4]/span[1]"
    xpath_cm_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_cm)
    await selecionar_cm(page, xpath_cm_input, cm)


@handle_exceptions_async
async def preencher_responsavel(page, responsavel):
    xpath_responsavel = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[2]/span[1]"
    xpath_responsavel_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_responsavel)
    await selecionar_responsavel(page, xpath_responsavel_input, responsavel)


@handle_exceptions_async
async def preencher_agendamento_asta(page, servico):
    if servico.lower() == 'vipline':
        await selecionar_opcao(page, "//input[@type='radio' and @value='Sim']", 'Sim')
    else:
        await selecionar_opcao(page, "//input[@type='radio' and @value='Não']", 'Não')


@handle_exceptions_async
async def preencher_pabx(page, proprietario_pabx):
    await selecionar_opcao_radio(page, "//input[@type='radio' and @value='Cliente']", 'Cliente')
    logging.info(f"Selecionando a opção: {proprietario_pabx}")


@handle_exceptions_async
async def preencher_proprietario(page, proprietario_router):
    logging.info('Preenchendo campo Proprietário do Roteador')
    await selecionar_opcao_radio_por_label_no_td(page,
                                                "//*[@id='MainContent_pnlCampos']/table/tbody/tr[10]/td[4]",
                                                "Embratel")


@handle_exceptions_async
async def preencher_unidade_negocio(page, unidade_negocio):
    xpath_unidade_negocio = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[11]/td[4]/span[1]"
    xpath_unidade_negocio_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_unidade_negocio)
    await selecionar_unidade_negocio(page, xpath_unidade_negocio_input, unidade_negocio)


@handle_exceptions_async
async def preencher_atividade(page, atividade):
    xpath_atividade = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[4]/td[6]/span[1]"
    xpath_atividade_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_atividade)
    await selecionar_atividade(page, xpath_atividade_input, atividade)


@handle_exceptions_async
async def preencher_acao(page, acao):
    xpath_acao = "/html/body/form/div[3]/div[5]/div[2]/table/tbody/tr[2]/td/div/div/table/tbody/tr[5]/td[4]/span[1]"
    xpath_acao_input = "/html/body/span/span/span[1]/input"

    await clicar_no_elemento(page, xpath_acao)
    await selecionar_acao(page, xpath_acao_input, acao)


# Funções para novo cliente
@handle_exceptions_async
async def preencher_campo_razao(page, razao):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[2]/td[2]/input",
        razao)


@handle_exceptions_async
async def preencher_campo_razao_2(page, razao):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[1]/td[2]/input",
        razao)


@handle_exceptions_async
async def preencher_campo_fantasia(page, cliente):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[3]/td[2]/input",
        cliente)


@handle_exceptions_async
async def preencher_campo_fantasia_2(page, cliente):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[2]/td[2]/input",
        cliente)


@handle_exceptions_async
async def preencher_campo_cnpj(page, cnpj):
    await preencher_campo_ctrl_a(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[6]/td[2]/input",
        cnpj)


@handle_exceptions_async
async def preencher_logradouro(page, logradouro):
    xpath_logradouro = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[8]/td[2]/select"
    await clicar_no_elemento(page, xpath_logradouro)
    elemento_logradouro = await page.wait_for_selector(f'xpath={xpath_logradouro}')
    await selecionar_logradouro(elemento_logradouro, logradouro)


@handle_exceptions_async
async def preencher_endereco(page, endereco_modificado):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[9]/td[2]/input",
        endereco_modificado)


@handle_exceptions_async
async def preencher_endereco_2(page, endereco_modificado):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[3]/td[2]/input",
        endereco_modificado)


@handle_exceptions_async
async def preencher_campo_numero(page, numero):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[10]/td[2]/input",
        numero)


@handle_exceptions_async
async def preencher_campo_complemento(page, complemento):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[10]/td[4]/input",
        complemento)


@handle_exceptions_async
async def preencher_edificacao(page, edificacao):
    xpath_edificacao = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[11]/td[2]/select"
    await clicar_no_elemento(page, xpath_edificacao)
    elemento_edificacao = await page.wait_for_selector(f'xpath={xpath_edificacao}')
    await selecionar_edificacao(elemento_edificacao, edificacao)


@handle_exceptions_async
async def preencher_campo_bairro(page, bairro):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[11]/td[4]/input",
        bairro)


@handle_exceptions_async
async def preencher_campo_cep(page, cep):
    await preencher_campo_ctrl_a(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[12]/td[2]/input",
        cep)


@handle_exceptions_async
async def preencher_uf(page, uf):
    xpath_uf = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[13]/td[2]/select"
    await clicar_no_elemento(page, xpath_uf)
    elemento_uf = await page.wait_for_selector(f'xpath={xpath_uf}')
    await selecionar_uf(elemento_uf, uf)


@handle_exceptions_async
async def preencher_uf_2(page, uf):
    xpath_uf = "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[2]/select"
    await clicar_no_elemento(page, xpath_uf)
    elemento_uf = await page.wait_for_selector(f'xpath={xpath_uf}')
    await selecionar_uf(elemento_uf, uf)


@handle_exceptions_async
async def preencher_cidade(page, uf, cidade):
    xpath_cidade = "/html/body/form/div[3]/div[2]/div/table/tbody/tr[13]/td[4]/select"
    await clicar_no_elemento(page, xpath_cidade)
    elemento_cidade = await page.wait_for_selector(f'xpath={xpath_cidade}')
    await selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions_async
async def preencher_cidade_2(page, uf, cidade):
    xpath_cidade = "/html/body/form/div[3]/div[5]/div[5]/div/div/div/div/div/div[2]/table/tbody/tr[4]/td[4]/select"
    await clicar_no_elemento(page, xpath_cidade)
    elemento_cidade = await page.wait_for_selector(f'xpath={xpath_cidade}')
    await selecionar_cidade(elemento_cidade, uf, cidade)


@handle_exceptions_async
async def preencher_campo_cnl(page, cnl):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[14]/td[2]/input",
        cnl)


@handle_exceptions_async
async def preencher_campo_contato(page, nome_contato):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[15]/td[2]/input",
        nome_contato)


@handle_exceptions_async
async def preencher_campo_tel_cel(page, contato):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[15]/td[4]/input",
        contato)


@handle_exceptions_async
async def preencher_campo_conta(page, conta):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[17]/td[2]/input",
        conta)


@handle_exceptions_async
async def preencher_campo_subconta(page, subconta):
    await preencher_campo(
        page,
        "/html/body/form/div[3]/div[2]/div/table/tbody/tr[17]/td[4]/input",
        subconta)


@handle_exceptions_async
async def clicar_salvar_avancar(page):
    try:
        # Aguarde que não haja overlay ativo
        await page.wait_for_selector('.fancybox-wrap', state='hidden', timeout=30000)

        # Defina um número máximo de tentativas de rolagem
        max_attempts = 3
        attempts = 0

        while attempts < max_attempts:
            try:
                # Tente encontrar o botão 'Salvar e Avançar'
                botao_salvar_avancar = await page.wait_for_selector('#MainContent_btnSalvarAvancar', state='visible', timeout=30000)
                await botao_salvar_avancar.click()
                logging.info("Clique no botão 'Salvar e Avançar' realizado com sucesso.")
                return True
            except Exception:
                logging.warning("Botão 'Salvar e Avançar' não encontrado, rolando para baixo...")
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
                attempts += 1
                await asyncio.sleep(0.5)

        # Se não encontrar o botão 'Salvar e Avançar', tente clicar no botão 'Salvar'
        try:
            botao_salvar = await page.wait_for_selector('#MainContent_btnSalvar', state='visible', timeout=30000)
            await botao_salvar.click()
            logging.info("Clique no botão 'Salvar' realizado com sucesso.")
            return True
        except Exception:
            logging.error("Nenhum botão encontrado após rolagem.")
            return False
    except Exception:
        logging.exception("Erro ao clicar nos botões 'Salvar' ou 'Salvar e Avançar'")
        return False


@handle_exceptions_async
async def clicar_salvar_cliente(page):
    try:
        botao_salvar = await page.wait_for_selector('#MainContent_btnSalvarNovo', state='visible', timeout=30000)
        await botao_salvar.click()
        logging.info("Clique no botão 'Salvar' realizado com sucesso.")
        return True
    except Exception:
        logging.error("Botão 'Salvar' não encontrado.")
        return False


@handle_exceptions_async
async def proximo_status(page):
    try:
        # Clicar no botão 'Em Agendamento'
        botao_agendamento = await page.wait_for_selector('#MainContent_rdoItemFase_1', state='visible', timeout=30000)
        await botao_agendamento.click()
        logging.info("Clique no botão 'Em Agendamento' realizado com sucesso.")

        # Clicar no botão 'OK'
        botao_ok = await page.wait_for_selector('#MainContent_btnAplicarNovaFase_FaseStatus', state='visible', timeout=30000)
        await botao_ok.click()
        logging.info("Clique no botão 'OK' realizado com sucesso.")

        # Tratar possíveis alertas após clicar no botão 'OK'
        await tratar_alerta(page)

        return True
    except Exception:
        logging.exception("Erro ao clicar nos botões para avançar status")
        return False
