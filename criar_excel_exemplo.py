"""
Script para converter CSV em Excel e criar um arquivo de exemplo
"""

import pandas as pd
import os


def criar_excel_exemplo():
    """Cria um arquivo Excel de exemplo com dados de teste"""
    
    # Dados de exemplo baseados no que você forneceu
    dados_exemplo = [
        {
            'id': 1,
            'cir': '2390598',
            'regional': 'CENTRO OESTE',
            'cm': 'BSA',
            'tecnologia': 'ACESSO TERCEIROS',
            'servico': 'INTERNET',
            'atividade_remota': 'Presencial',
            'designacao': 'BSA/IP/30337',
            'pcl': 'Não',
            'obs': '',
            'solid': '1234567',
            'velocidade': '20000M',
            'oe': '11015/2025',
            'modalidade': 'BLD',
            'razao': 'TELMEX DO BRASIL S/A',
            'cliente': 'TELMEX BRASIL',
            'cnpj': '00000000146056',
            'cc': '000000161450100',
            'cnl': 'BSA',
            'contato': '11 959756594',
            'endereco': 'GRANJA DO TORTO, Número: 0, Bairro: GRANJA DO TORTO, Cidade: BRASILIA, UF: DF'
        },
        {
            'id': 2,
            'cir': '2390984',
            'regional': 'CENTRO OESTE',
            'cm': 'BSA',
            'tecnologia': 'ACESSO TERCEIROS',
            'servico': 'INTERNET',
            'atividade_remota': 'Presencial',
            'designacao': 'BSA/IP/30344',
            'pcl': 'Não',
            'obs': '',
            'solid': '1234568',
            'velocidade': '20000M',
            'oe': '11015/2025',
            'modalidade': 'BLD',
            'razao': 'TELMEX DO BRASIL S/A',
            'cliente': 'TELMEX BRASIL',
            'cnpj': '00000000146056',
            'cc': '000000161450100',
            'cnl': 'BSA',
            'contato': '11 959756594',
            'endereco': 'STN CONJUNTO C, Número: 0, Bairro: ASA NORTE, Cidade: BRASILIA, UF: DF'
        },
        {
            'id': 3,
            'cir': '2430239',
            'regional': 'CENTRO OESTE',
            'cm': 'CBA',
            'tecnologia': 'FO EDD',
            'servico': 'INTERNET',
            'atividade_remota': 'Presencial',
            'designacao': 'CBA/IP/05099',
            'pcl': 'Não',
            'obs': '',
            'solid': '1234569',
            'velocidade': '100M',
            'oe': '11015/2025',
            'modalidade': 'BLD',
            'razao': 'TELMEX DO BRASIL S/A',
            'cliente': 'TELMEX BRASIL',
            'cnpj': '00000000146056',
            'cc': '000000161450100',
            'cnl': 'CBA',
            'contato': '11 959756594',
            'endereco': 'RUA COMANDANTE COSTA, Número: 1205, Bairro: CENTRO-SUL, Cidade: CUIABA, UF: MT'
        }
    ]
    
    # Cria DataFrame
    df = pd.DataFrame(dados_exemplo)
    
    # Salva como Excel
    arquivo_excel = 'cir_wf.xlsx'
    df.to_excel(arquivo_excel, index=False)
    
    print(f"✅ Arquivo Excel criado: {arquivo_excel}")
    print(f"📊 {len(dados_exemplo)} registros de exemplo")
    print("\n📋 Colunas disponíveis:")
    for col in df.columns:
        print(f"   - {col}")
    
    return arquivo_excel


if __name__ == "__main__":
    criar_excel_exemplo()
