#!/bin/bash

# Script de ajuda para gerenciar o ambiente Docker do Laravel

echo "=== Gerenciador Docker Laravel + Python ==="
echo ""

case "$1" in
    "status")
        echo "📊 Status dos containers:"
        docker-compose ps
        echo ""
        echo "🔍 Verificando Redis:"
        docker-compose port redis 6379
        echo ""
        echo "💾 Testando conexão Redis:"
        redis-cli -h localhost -p 6379 ping
        ;;
    
    "start")
        echo "🚀 Iniciando Laravel + Redis..."
        docker-compose up -d
        echo ""
        echo "⏳ Aguardando serviços iniciarem..."
        sleep 5
        echo ""
        echo "✅ Serviços iniciados!"
        docker-compose ps
        ;;
    
    "stop")
        echo "🛑 Parando serviços..."
        docker-compose down
        echo "✅ Serviços parados"
        ;;
    
    "restart")
        echo "🔄 Reiniciando serviços..."
        docker-compose restart
        echo "✅ Serviços reiniciados"
        ;;
    
    "logs")
        echo "📝 Logs do Redis:"
        docker-compose logs redis
        ;;
    
    "redis-cli")
        echo "🔧 Acessando Redis CLI..."
        docker exec -it lestjam_redis redis-cli
        ;;
    
    "test-connection")
        echo "🧪 Testando conexão Python -> Redis..."
        python3 -c "
import redis
try:
    r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=5)
    r.ping()
    print('✅ Conexão Redis OK')
    print(f'Host: localhost:6379')
    print(f'DB: 0')
except Exception as e:
    print(f'❌ Erro na conexão: {e}')
    print('Verifique se o container Redis está rodando')
"
        ;;
    
    *)
        echo "Uso: $0 {status|start|stop|restart|logs|redis-cli|test-connection}"
        echo ""
        echo "Comandos disponíveis:"
        echo "  status         - Mostra status dos containers"
        echo "  start          - Inicia Laravel + Redis"
        echo "  stop           - Para todos os serviços"
        echo "  restart        - Reinicia os serviços"
        echo "  logs           - Mostra logs do Redis"
        echo "  redis-cli      - Acessa Redis CLI"
        echo "  test-connection- Testa conexão Python -> Redis"
        echo ""
        echo "Exemplo:"
        echo "  $0 status"
        echo "  $0 start"
        echo "  $0 test-connection"
        ;;
esac
