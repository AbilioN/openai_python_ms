#!/bin/bash

# Script para iniciar o worker OpenAI
echo "Iniciando OpenAI Worker para jobs Python-Laravel..."
echo "Redis configurado para Docker do Laravel"
echo ""

# Verificar se o ambiente virtual está ativo
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠ Ambiente virtual não está ativo."
    echo "Ativando ambiente virtual..."
    source venv/bin/activate
fi

# Verificar se o Docker está rodando
echo "Verificando se o Docker está rodando..."
if ! docker info > /dev/null 2>&1; then
    echo "ERRO: Docker não está rodando. Inicie o Docker primeiro."
    exit 1
fi
echo "✓ Docker está rodando"

# Verificar se o container Redis está rodando
echo "Verificando container Redis do Laravel..."
if ! docker ps | grep -q "lestjam_redis"; then
    echo "⚠ Container Redis 'lestjam_redis' não encontrado."
    echo "Certifique-se de que o Laravel está rodando com:"
    echo "  ./docker_helpers.sh start"
    echo ""
    echo "Tentando conectar mesmo assim..."
else
    echo "✓ Container Redis 'lestjam_redis' encontrado"
fi

# Verificar se as dependências estão instaladas
echo "Verificando dependências..."
python3 -c "import redis, openai" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERRO: Dependências não estão instaladas. Execute:"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi
echo "✓ Dependências estão instaladas"

# Verificar variável de ambiente OpenAI
if [[ -z "$OPENAI_API_KEY" ]]; then
    echo "⚠ OPENAI_API_KEY não está definida."
    echo "Defina a variável de ambiente ou adicione ao arquivo .env:"
    echo "  export OPENAI_API_KEY=sua-chave-aqui"
    echo "  # ou adicione OPENAI_API_KEY=sua-chave-aqui ao arquivo .env"
    echo ""
    echo "Tentando continuar..."
else
    echo "✓ OPENAI_API_KEY está configurada"
fi

# Testar conexão com Redis
echo "Testando conexão com Redis (Docker)..."
python3 -c "
import redis
from config import Config
try:
    r = redis.Redis(host=Config.REDIS_HOST, port=Config.REDIS_PORT, db=Config.REDIS_DB, socket_connect_timeout=5)
    r.ping()
    print('✓ Conexão com Redis estabelecida')
except Exception as e:
    print(f'✗ Erro ao conectar com Redis: {e}')
    print('Verifique se o container Redis está rodando na porta 6379')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo ""
    echo "Dicas para resolver problemas de conexão:"
    echo "1. Verifique se o Laravel está rodando: ./docker_helpers.sh status"
    echo "2. Inicie o Laravel: ./docker_helpers.sh start"
    echo "3. Teste a conexão: ./docker_helpers.sh test-connection"
    echo ""
    echo "Tentando iniciar o worker mesmo assim..."
fi

# Iniciar o worker OpenAI
echo ""
echo "Iniciando OpenAI Worker..."
echo "Para parar o worker, pressione Ctrl+C"
echo ""

python3 openai_worker.py
