#!/bin/bash

# Santuário ERP - Script de execução

echo "🏛️  Iniciando Santuário ERP - A ecclesia tá on"
echo "================================================"

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Instalar dependências
echo "📚 Instalando dependências..."
pip install -r requirements.txt

# Criar diretórios necessários
echo "📁 Criando diretórios..."
mkdir -p static/icons
mkdir -p static/screenshots
mkdir -p instance

# Executar aplicação
echo "🚀 Iniciando aplicação..."
echo ""
echo "✅ Aplicação rodando em: http://localhost:5000"
echo "📱 Para testar no celular, use: http://SEU_IP:5000"
echo ""
echo "👤 Usuário teste: admin@santuario.com"
echo "🔑 Senha: senha123"
echo ""
echo "Pressione Ctrl+C para parar o servidor"
echo ""

python app.py
