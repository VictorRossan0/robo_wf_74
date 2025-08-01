"""
Módulo para leitura de dados do Excel (cir_wf.xlsx)
Substitui a leitura do banco de dados MySQL
"""

import pandas as pd
import logging
import os
from datetime import datetime
import re


def corrigir_endereco(endereco_bruto):
    """
    Corrige e formata o endereço removendo caracteres problemáticos
    e organizando as informações de forma estruturada.
    
    Entrada: "GRANJA DO TORTONúmero 0,- Complemento: -,- Bairro: GRANJA DO TORTO,- Cidade: BRASILIA                                          ,- UF: DF"
    Saída: "GRANJA DO TORTO, Número: 0, Bairro: GRANJA DO TORTO, Cidade: BRASILIA, UF: DF"
    """
    if not endereco_bruto or pd.isna(endereco_bruto):
        return ""
    
    try:
        endereco = str(endereco_bruto).strip()
        
        # Remove espaços extras
        endereco = re.sub(r'\s+', ' ', endereco)
        
        # Corrige "Número" que pode estar grudado
        endereco = re.sub(r'(\w)Número\s*(\d+)', r'\1, Número: \2', endereco)
        
        # Corrige separadores
        endereco = endereco.replace(',- ', ', ')
        endereco = endereco.replace(',-', ',')
        endereco = endereco.replace('- ', '')
        
        # Remove vírgulas duplas
        endereco = re.sub(r',+', ',', endereco)
        
        # Remove vírgula no início
        endereco = endereco.lstrip(',').strip()
        
        # Padroniza formato
        if 'Complemento:' in endereco:
            endereco = endereco.replace('Complemento:', 'Complemento:')
        if 'Bairro:' in endereco:
            endereco = endereco.replace('Bairro:', 'Bairro:')
        if 'Cidade:' in endereco:
            endereco = endereco.replace('Cidade:', 'Cidade:')
        if 'UF:' in endereco:
            endereco = endereco.replace('UF:', 'UF:')
            
        return endereco
        
    except Exception as e:
        logging.warning(f"Erro ao corrigir endereço '{endereco_bruto}': {e}")
        return str(endereco_bruto)


def obter_dados_excel(arquivo_excel="cir_wf.xlsx", limite=100):
    """
    Lê dados do arquivo Excel especificado.
    Busca automaticamente nos seguintes locais:
    1. Diretório atual do projeto
    2. Downloads do usuário
    3. Área de trabalho
    
    Parâmetros:
    - arquivo_excel (str): Nome do arquivo Excel a ser lido
    - limite (int): Número máximo de linhas a processar (padrão: 100)
    
    Retorna:
    - Lista de dicionários com os dados processados
    
    Nota: Para arquivos grandes (4000+ linhas), o sistema processa em lotes
    para otimizar performance e estabilidade.
    """
    def encontrar_arquivo(nome_arquivo):
        """
        Busca o arquivo em múltiplos locais comuns
        """
        # Lista de locais para buscar
        locais_busca = [
            # 1. Diretório atual do projeto
            nome_arquivo,
            
            # 2. Downloads do usuário
            os.path.expanduser(f"~/Downloads/{nome_arquivo}"),
            
            # 3. Área de trabalho
            os.path.expanduser(f"~/Desktop/{nome_arquivo}"),
            
            # 4. Documentos
            os.path.expanduser(f"~/Documents/{nome_arquivo}"),
            
            # 5. Caminho absoluto se fornecido
            os.path.abspath(nome_arquivo) if os.path.isabs(nome_arquivo) else None
        ]
        
        # Remove None da lista
        locais_busca = [local for local in locais_busca if local]
        
        for local in locais_busca:
            if os.path.exists(local):
                logging.info(f"📁 Arquivo encontrado em: {local}")
                return local
        
        # Se não encontrou, mostra onde procurou
        logging.error(f"❌ Arquivo '{nome_arquivo}' não encontrado!")
        logging.info("🔍 Locais verificados:")
        for i, local in enumerate(locais_busca, 1):
            logging.info(f"   {i}. {local}")
        
        return None
    
    try:
        # Busca o arquivo nos locais comuns
        caminho_arquivo = encontrar_arquivo(arquivo_excel)
        if not caminho_arquivo:
            return []
        
        # Se encontrou em Downloads ou outro local, oferece copiar para o projeto
        if not os.path.exists(arquivo_excel) or not os.path.samefile(caminho_arquivo, arquivo_excel):
            logging.info(f"💡 Arquivo encontrado fora do projeto: {caminho_arquivo}")
            logging.info(f"   Para melhor performance, considere copiar para: {os.path.abspath(arquivo_excel)}")
            
            # Pergunta se quer copiar (somente se não estiver em modo headless)
            try:
                import shutil
                resposta = input(f"❓ Copiar arquivo para o projeto? (s/n): ").lower()
                if resposta in ['s', 'sim', 'y', 'yes']:
                    shutil.copy2(caminho_arquivo, arquivo_excel)
                    logging.info(f"✅ Arquivo copiado para: {os.path.abspath(arquivo_excel)}")
                    caminho_arquivo = arquivo_excel
            except (EOFError, KeyboardInterrupt):
                # Se não puder interagir (modo headless), apenas usa o arquivo encontrado
                logging.info(f"🔄 Usando arquivo no local atual: {caminho_arquivo}")
        
        # Lê o arquivo Excel
        logging.info(f"📖 Lendo arquivo Excel: {caminho_arquivo}")
        df = pd.read_excel(caminho_arquivo)
        
        total_linhas = len(df)
        logging.info(f"Total de linhas no arquivo: {total_linhas}")
        
        # Filtra registros que já foram processados (obs = "Processo finalizado")
        df_nao_processados = df[
            (df['obs'].isna()) | 
            (df['obs'] == '') | 
            (~df['obs'].astype(str).str.contains('Processo finalizado', na=False))
        ]
        
        total_nao_processados = len(df_nao_processados)
        total_processados = total_linhas - total_nao_processados
        
        logging.info(f"Total de linhas: {total_linhas}")
        logging.info(f"Já processadas: {total_processados}")
        logging.info(f"Pendentes de processamento: {total_nao_processados}")
        
        # Limita o número de linhas para performance
        if limite and total_nao_processados > limite:
            df = df_nao_processados.head(limite)
            logging.info(f"Processando {limite} de {total_nao_processados} linhas pendentes")
        else:
            df = df_nao_processados
            logging.info(f"Processando todas as {total_nao_processados} linhas pendentes")
        
        # Converte para lista de dicionários
        dados_processados = []
        
        for index, row in df.iterrows():
            try:
                # Extrai dados da linha
                linha_dados = {
                    'id': int(row.get('id', 0)),
                    'cod_cir_ponta': str(row.get('cir', '')),
                    'regional': str(row.get('regional', '')),
                    'cm': str(row.get('cm', '')),
                    'tecnologia': str(row.get('tecnologia', '')),
                    'servico': str(row.get('servico', '')),
                    'designacao': str(row.get('designacao', '')),
                    'obs': str(row.get('obs', '')),
                    'solid': str(row.get('solid', '')),
                    'velocidade': str(row.get('velocidade', '')),
                    'oe': str(row.get('oe', '')),
                    'modalidade': str(row.get('modalidade', '')),
                    'razao': str(row.get('razao', '')),
                    'cliente': str(row.get('cliente', '')),
                    'cnpj': str(row.get('cnpj', '')),
                    'cc': str(row.get('cc', '')),
                    'cnl': str(row.get('cnl', '')),
                    'contato': str(row.get('contato', '')),
                    'endereco': corrigir_endereco(row.get('endereco', '')),
                    'created_at': datetime.now(),  # Data atual como padrão
                    'atividade_remota': str(row.get('atividade_remota', 'Presencial')),
                    'pcl': str(row.get('pcl', 'Não'))
                }
                
                # Remove valores NaN e converte para string
                for key, value in linha_dados.items():
                    if pd.isna(value) or value == 'nan':
                        linha_dados[key] = ''
                
                dados_processados.append(linha_dados)
                
            except Exception as e:
                logging.warning(f"Erro ao processar linha {index + 1}: {e}")
                continue
        
        logging.info(f"Dados processados com sucesso: {len(dados_processados)} registros")
        
        # Exibe amostra dos dados para debug
        if dados_processados:
            primeira_linha = dados_processados[0]
            logging.info(f"Exemplo de dados processados - ID: {primeira_linha.get('id')}, CIR: {primeira_linha.get('cod_cir_ponta')}")
            logging.info(f"Endereço corrigido: {primeira_linha.get('endereco')[:100]}...")
        
        return dados_processados
        
    except FileNotFoundError:
        logging.error(f"Arquivo não encontrado: {arquivo_excel}")
        return []
    except Exception as e:
        logging.exception(f"Erro ao ler arquivo Excel: {e}")
        return []


def validar_estrutura_excel(arquivo_excel="cir_wf.xlsx"):
    """
    Valida se o arquivo Excel possui todas as colunas necessárias.
    Busca automaticamente o arquivo nos locais comuns.
    
    Retorna:
    - True se a estrutura está correta, False caso contrário
    """
    def encontrar_arquivo(nome_arquivo):
        """Busca o arquivo em múltiplos locais comuns"""
        locais_busca = [
            nome_arquivo,
            os.path.expanduser(f"~/Downloads/{nome_arquivo}"),
            os.path.expanduser(f"~/Desktop/{nome_arquivo}"),
            os.path.expanduser(f"~/Documents/{nome_arquivo}"),
        ]
        
        for local in locais_busca:
            if os.path.exists(local):
                return local
        return None
    
    colunas_obrigatorias = [
        'id', 'cir', 'regional', 'cm', 'tecnologia', 'servico',
        'designacao', 'obs', 'solid', 'velocidade', 'oe',
        'modalidade', 'razao', 'cliente', 'cnpj', 'cc', 'cnl',
        'contato', 'endereco', 'atividade_remota', 'pcl'
    ]
    
    try:
        # Busca o arquivo
        caminho_arquivo = encontrar_arquivo(arquivo_excel)
        if not caminho_arquivo:
            logging.error(f"Arquivo não encontrado para validação: {arquivo_excel}")
            return False
        
        df = pd.read_excel(caminho_arquivo)
        colunas_arquivo = df.columns.tolist()
        
        colunas_faltantes = [col for col in colunas_obrigatorias if col not in colunas_arquivo]
        
        if colunas_faltantes:
            logging.error(f"Colunas faltantes no Excel '{caminho_arquivo}': {colunas_faltantes}")
            return False
        
        logging.info(f"Estrutura do Excel validada com sucesso: {caminho_arquivo}")
        return True
        
    except Exception as e:
        logging.error(f"Erro ao validar estrutura do Excel: {e}")
        return False


def atualizar_observacao_excel(id_linha, nova_obs, arquivo_excel="cir_wf.xlsx"):
    """
    Salva a observação diretamente no arquivo Excel para acompanhar o progresso.
    Permite execuções em lotes sem reprocessar registros já concluídos.
    Busca automaticamente o arquivo nos locais comuns.
    """
    def encontrar_arquivo(nome_arquivo):
        """Busca o arquivo em múltiplos locais comuns"""
        locais_busca = [
            nome_arquivo,
            os.path.expanduser(f"~/Downloads/{nome_arquivo}"),
            os.path.expanduser(f"~/Desktop/{nome_arquivo}"),
            os.path.expanduser(f"~/Documents/{nome_arquivo}"),
        ]
        
        for local in locais_busca:
            if os.path.exists(local):
                return local
        return None
    
    try:
        # Busca o arquivo
        caminho_arquivo = encontrar_arquivo(arquivo_excel)
        if not caminho_arquivo:
            logging.warning(f"[EXCEL] Arquivo não encontrado para salvar: {arquivo_excel}")
            logging.info(f"[EXCEL] ID {id_linha}: Observação apenas logada: '{nova_obs}'")
            return False
        
        # Lê o arquivo Excel
        df = pd.read_excel(caminho_arquivo)
        
        # Verifica se a coluna 'Tempo_Execucao' existe, se não, cria
        if 'Tempo_Execucao' not in df.columns:
            df['Tempo_Execucao'] = ''
            logging.info("[EXCEL] Coluna 'Tempo_Execucao' criada automaticamente")
        
        # Encontra a linha pelo ID
        mask = df['id'] == id_linha
        
        if mask.any():
            # Converte a coluna obs para object se necessário para aceitar strings
            if df['obs'].dtype != 'object':
                df['obs'] = df['obs'].astype('object')
            
            # Atualiza a observação
            df.loc[mask, 'obs'] = nova_obs
            
            # Salva de volta no Excel (sempre no mesmo arquivo encontrado)
            df.to_excel(caminho_arquivo, index=False)
            
            logging.info(f"[EXCEL] ID {id_linha}: Observação salva em '{caminho_arquivo}': '{nova_obs}'")
            return True
        else:
            logging.warning(f"[EXCEL] ID {id_linha}: Não encontrado no arquivo Excel")
            return False
            
    except Exception as e:
        logging.error(f"[EXCEL] Erro ao salvar observação no Excel: {e}")
        logging.info(f"[EXCEL] ID {id_linha}: Observação apenas logada: '{nova_obs}'")
        return False


def atualizar_projeto_status_excel(id_linha, projeto="", status="", arquivo_excel="cir_wf.xlsx"):
    """
    Salva o projeto e status diretamente no arquivo Excel.
    Cria as colunas automaticamente se não existirem.
    """
    def encontrar_arquivo(nome_arquivo):
        """Busca o arquivo em múltiplos locais comuns"""
        locais_busca = [
            nome_arquivo,
            os.path.expanduser(f"~/Downloads/{nome_arquivo}"),
            os.path.expanduser(f"~/Desktop/{nome_arquivo}"),
            os.path.expanduser(f"~/Documents/{nome_arquivo}"),
        ]
        
        for local in locais_busca:
            if os.path.exists(local):
                return local
        return None
    
    try:
        # Busca o arquivo
        caminho_arquivo = encontrar_arquivo(arquivo_excel)
        if not caminho_arquivo:
            logging.warning(f"[EXCEL] Arquivo não encontrado para salvar: {arquivo_excel}")
            return False
        
        # Lê o arquivo Excel
        df = pd.read_excel(caminho_arquivo)
        
        # Verifica se a coluna 'Projeto' existe, se não, cria
        if 'Projeto' not in df.columns:
            df['Projeto'] = ''
            logging.info("[EXCEL] Coluna 'Projeto' criada automaticamente")
        
        # Verifica se a coluna 'Status' existe, se não, cria
        if 'Status' not in df.columns:
            df['Status'] = ''
            logging.info("[EXCEL] Coluna 'Status' criada automaticamente")
        
        # Encontra a linha pelo ID
        mask = df['id'] == id_linha
        
        if mask.any():
            # Atualiza projeto se fornecido
            if projeto:
                if df['Projeto'].dtype != 'object':
                    df['Projeto'] = df['Projeto'].astype('object')
                df.loc[mask, 'Projeto'] = projeto
                logging.info(f"[EXCEL] ID {id_linha}: Projeto atualizado: '{projeto}'")
            
            # Atualiza status se fornecido
            if status:
                if df['Status'].dtype != 'object':
                    df['Status'] = df['Status'].astype('object')
                df.loc[mask, 'Status'] = status
                logging.info(f"[EXCEL] ID {id_linha}: Status atualizado: '{status}'")
            
            # Salva de volta no Excel
            df.to_excel(caminho_arquivo, index=False)
            return True
        else:
            logging.warning(f"[EXCEL] ID {id_linha}: Não encontrado no arquivo Excel")
            return False
            
    except Exception as e:
        logging.error(f"[EXCEL] Erro ao salvar projeto/status no Excel: {e}")
        return False


def atualizar_tempo_execucao_excel(id_linha, tempo_segundos, arquivo_excel="cir_wf.xlsx"):
    """
    Salva o tempo de execução em segundos diretamente no arquivo Excel.
    Formato: X.XX segundos ou X minutos e XX segundos para tempos maiores.
    """
    def encontrar_arquivo(nome_arquivo):
        """Busca o arquivo em múltiplos locais comuns"""
        locais_busca = [
            nome_arquivo,
            os.path.expanduser(f"~/Downloads/{nome_arquivo}"),
            os.path.expanduser(f"~/Desktop/{nome_arquivo}"),
            os.path.expanduser(f"~/Documents/{nome_arquivo}"),
        ]
        
        for local in locais_busca:
            if os.path.exists(local):
                return local
        return None
    
    def formatar_tempo(segundos):
        """Formata o tempo de execução para exibição"""
        if segundos < 60:
            return f"{segundos:.2f}s"
        else:
            minutos = int(segundos // 60)
            segundos_restantes = segundos % 60
            return f"{minutos}m {segundos_restantes:.1f}s"
    
    try:
        # Busca o arquivo
        caminho_arquivo = encontrar_arquivo(arquivo_excel)
        if not caminho_arquivo:
            logging.warning(f"[EXCEL] Arquivo não encontrado para salvar tempo: {arquivo_excel}")
            return False
        
        # Lê o arquivo Excel
        df = pd.read_excel(caminho_arquivo)
        
        # Verifica se a coluna 'Tempo_Execucao' existe, se não, cria
        if 'Tempo_Execucao' not in df.columns:
            df['Tempo_Execucao'] = ''
            logging.info("[EXCEL] Coluna 'Tempo_Execucao' criada automaticamente")
        
        # Encontra a linha pelo ID
        mask = df['id'] == id_linha
        
        if mask.any():
            # Converte a coluna para object se necessário
            if df['Tempo_Execucao'].dtype != 'object':
                df['Tempo_Execucao'] = df['Tempo_Execucao'].astype('object')
            
            # Formata e salva o tempo
            tempo_formatado = formatar_tempo(tempo_segundos)
            df.loc[mask, 'Tempo_Execucao'] = tempo_formatado
            
            # Salva de volta no Excel
            df.to_excel(caminho_arquivo, index=False)
            
            logging.info(f"[EXCEL] ID {id_linha}: Tempo de execução salvo: {tempo_formatado}")
            print(f"[TEMPO] ID {id_linha}: ⏱️ {tempo_formatado}")
            return True
        else:
            logging.warning(f"[EXCEL] ID {id_linha}: Não encontrado para salvar tempo")
            return False
            
    except Exception as e:
        logging.error(f"[EXCEL] Erro ao salvar tempo de execução: {e}")
        return False
