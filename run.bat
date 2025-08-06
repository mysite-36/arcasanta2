@echo off
echo 🏛️  Iniciando Santuário ERP - A ecclesia tá on
echo ================================================

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado. Por favor, instale Python 3.8 ou superior.
    pause
    exit /b 1
)

REM Criar ambiente virtual se não existir
if not exist "venv" (
    echo 📦 Criando ambiente virtual...
    python -m venv venv
)

REM Ativar ambiente virtual
echo 🔧 Ativando ambiente virtual...
call venv\Scripts\activate.bat

REM Instalar dependências
echo 📚 Instalando dependências...
pip install -r requirements.txt

REM Criar diretórios necessários
echo 📁 Criando diretórios...
if not exist "static\icons" mkdir static\icons
if not exist "static\screenshots" mkdir static\screenshots
if not exist "instance" mkdir instance

REM Executar aplicação
echo 🚀 Iniciando aplicação...
echo.
echo ✅ Aplicação rodando em: http://localhost:5000
echo 📱 Para testar no celular, use: http://SEU_IP:5000
echo.
echo 👤 Usuário teste: admin@santuario.com
echo 🔑 Senha: senha123
echo.
echo Pressione Ctrl+C para parar o servidor
echo.

python app.py
pause
