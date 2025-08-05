@echo off
chcp 65001
echo [INICIANDO] Robô WF 74 - Execução Automática
echo ==========================================

:: Define o diretório do projeto
set PROJECT_DIR=C:\Users\Hitss\robo_wf_74

:: Navega para o diretório do projeto
cd /d "%PROJECT_DIR%"

:: Verifica se o ambiente virtual existe
if not exist ".venv\Scripts\activate.bat" (
    echo [ERRO] Ambiente virtual não encontrado em .venv\Scripts\
    echo [INFO] Execute: python -m venv .venv
    pause
    exit /b 1
)

:: Verifica se o main.py existe
if not exist "main.py" (
    echo [ERRO] Arquivo main.py não encontrado no diretório do projeto
    pause
    exit /b 1
)

echo [OK] Ativando ambiente virtual...
:: Ativa o ambiente virtual
call .venv\Scripts\activate.bat

echo [OK] Ambiente virtual ativado
echo [EXECUTANDO] Iniciando main.py...
echo ==========================================

:: Executa o script Python
python main.py

:: Captura o código de saída
set EXIT_CODE=%ERRORLEVEL%

echo ==========================================
if %EXIT_CODE% equ 0 (
    echo [SUCESSO] Execução finalizada com sucesso
) else (
    echo [ERRO] Execução finalizada com erro - Código: %EXIT_CODE%
)

:: Desativa o ambiente virtual
call deactivate

echo [FINALIZADO] Ambiente virtual desativado
echo [INFO] Execução completa - Código de saída: %EXIT_CODE%

:: Finaliza o script automaticamente
exit /b %EXIT_CODE%
echo Pressione qualquer tecla para fechar...
pause > nul
