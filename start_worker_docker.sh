#!/bin/bash

# Script para iniciar o worker Celery quando Redis está no Docker do Laravel
echo "Iniciando worker Celery para jobs Python-Laravel..."
echo "Redis configurado para Docker do Laravel"
echo ""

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
    echo "  docker-compose up -d"
    echo ""
    echo "Tentando conectar mesmo assim..."
else
    echo "✓ Container Redis 'lestjam_redis' encontrado"
fi

# Verificar se as dependências estão instaladas
echo "Verificando dependências..."
python3 -c "import celery, redis, requests" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERRO: Dependências não estão instaladas. Execute:"
    echo "  pip install -r requirements.txt"
    exit 1
fi
echo "✓ Dependências estão instaladas"

# Testar conexão com Redis
echo "Testando conexão com Redis (Docker)..."
python3 -c "
import redis
try:
    r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=5)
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
    echo "1. Verifique se o Laravel está rodando: docker-compose ps"
    echo "2. Verifique se a porta 6379 está mapeada: docker-compose port redis 6379"
    echo "3. Teste a conexão: redis-cli -h localhost -p 6379 ping"
    echo ""
    echo "Tentando iniciar o worker mesmo assim..."
fi

# Iniciar o worker
echo ""
echo "Iniciando worker..."
echo "Para parar o worker, pressione Ctrl+C"
echo ""

celery -A job_worker worker --loglevel=info --concurrency=4
