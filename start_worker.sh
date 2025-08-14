#!/bin/bash

# Script para iniciar o worker Celery
echo "Iniciando worker Celery para jobs Python-Laravel..."

# Verificar se o Redis está rodando
echo "Verificando conexão com Redis..."
redis-cli ping > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERRO: Redis não está rodando. Inicie o Redis primeiro:"
    echo "  redis-server"
    exit 1
fi
echo "✓ Redis está rodando"

# Verificar se as dependências estão instaladas
echo "Verificando dependências..."
python3 -c "import celery, redis, requests" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERRO: Dependências não estão instaladas. Execute:"
    echo "  pip install -r requirements.txt"
    exit 1
fi
echo "✓ Dependências estão instaladas"

# Iniciar o worker
echo "Iniciando worker..."
echo "Para parar o worker, pressione Ctrl+C"
echo ""

celery -A job_worker worker --loglevel=info --concurrency=4
