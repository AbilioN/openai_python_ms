#!/usr/bin/env python3
"""
Monitor de fila Redis em tempo real
Monitora a fila openai_requests para ver quando mensagens chegam
"""

import redis
import json
import time
from datetime import datetime
from config import Config

def monitor_queue():
    """Monitora a fila Redis em tempo real"""
    
    print("🔍 Monitor de Fila Redis - openai_requests")
    print("=" * 50)
    
    # Conectar ao Redis
    redis_client = redis.Redis(
        host=Config.REDIS_HOST,
        port=Config.REDIS_PORT,
        db=Config.REDIS_DB,
        password=Config.REDIS_PASSWORD,
        decode_responses=True
    )
    
    # Verificar conexão
    try:
        redis_client.ping()
        print(f"✅ Conectado ao Redis: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
    except Exception as e:
        print(f"❌ Erro ao conectar ao Redis: {e}")
        return
    
    print(f"📊 Monitorando fila: openai_requests")
    print(f"⏰ Iniciado em: {datetime.now().strftime('%H:%M:%S')}")
    print("🔄 Aguardando mensagens... (Ctrl+C para parar)")
    print("-" * 50)
    
    last_count = 0
    
    try:
        while True:
            current_time = datetime.now().strftime('%H:%M:%S')
            
            # Verificar tamanho da fila
            queue_size = redis_client.llen('openai_requests')
            
            # Se o tamanho mudou, mostrar detalhes
            if queue_size != last_count:
                if queue_size > last_count:
                    print(f"📨 [{current_time}] Nova mensagem detectada!")
                    print(f"   📊 Tamanho da fila: {queue_size}")
                    
                    # Mostrar a mensagem mais recente
                    if queue_size > 0:
                        latest_message = redis_client.lindex('openai_requests', 0)
                        try:
                            parsed = json.loads(latest_message)
                            print(f"   📝 Última mensagem:")
                            print(f"      ID: {parsed.get('id', 'N/A')}")
                            print(f"      Tipo: {parsed.get('type', 'N/A')}")
                            print(f"      Mensagem: {parsed.get('message', 'N/A')[:100]}...")
                            print(f"      Timestamp: {parsed.get('timestamp', 'N/A')}")
                        except:
                            print(f"   📄 Dados brutos: {latest_message[:200]}...")
                    
                    print("-" * 50)
                
                last_count = queue_size
            
            # Mostrar status a cada 5 segundos
            if int(time.time()) % 5 == 0:
                print(f"⏰ [{current_time}] Status: {queue_size} mensagens na fila")
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print(f"\n🛑 Monitoramento parado em: {datetime.now().strftime('%H:%M:%S')}")
        print(f"📊 Total de mensagens processadas: {last_count}")

def check_all_queues():
    """Verifica todas as filas disponíveis no Redis"""
    
    print("🔍 Verificando todas as filas Redis...")
    print("=" * 50)
    
    redis_client = redis.Redis(
        host=Config.REDIS_HOST,
        port=Config.REDIS_PORT,
        db=Config.REDIS_DB,
        password=Config.REDIS_PASSWORD,
        decode_responses=True
    )
    
    try:
        # Buscar por padrões de chaves
        all_keys = redis_client.keys('*')
        queue_keys = [key for key in all_keys if redis_client.type(key) == 'list']
        
        print(f"📋 Filas encontradas: {len(queue_keys)}")
        
        for key in queue_keys:
            size = redis_client.llen(key)
            print(f"   🗄️ {key}: {size} mensagens")
            
            if size > 0:
                # Mostrar primeira mensagem como exemplo
                first_msg = redis_client.lindex(key, 0)
                try:
                    parsed = json.loads(first_msg)
                    print(f"      📝 Exemplo: {json.dumps(parsed, indent=2)[:200]}...")
                except:
                    print(f"      📄 Dados brutos: {first_msg[:100]}...")
        
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ Erro ao verificar filas: {e}")

def test_laravel_connection():
    """Testa conexão com Laravel"""
    
    print("🔍 Testando conexão com Laravel...")
    print("=" * 50)
    
    try:
        import requests
        
        # Tentar conectar ao Laravel
        laravel_url = Config.LARAVEL_BASE_URL
        response = requests.get(f"{laravel_url}/api/health", timeout=5)
        
        print(f"🌐 URL do Laravel: {laravel_url}")
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Laravel está respondendo!")
            try:
                data = response.json()
                print(f"📊 Resposta: {data}")
            except:
                print(f"📄 Resposta: {response.text}")
        else:
            print(f"⚠️ Laravel respondeu com status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro ao conectar com Laravel: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "monitor":
            monitor_queue()
        elif command == "check":
            check_all_queues()
        elif command == "test":
            test_laravel_connection()
        else:
            print("Comandos disponíveis:")
            print("  python3 redis_monitor.py monitor  - Monitora fila em tempo real")
            print("  python3 redis_monitor.py check    - Verifica todas as filas")
            print("  python3 redis_monitor.py test     - Testa conexão Laravel")
    else:
        print("🔍 Monitor de Fila Redis")
        print("=" * 30)
        print("Comandos disponíveis:")
        print("  python3 redis_monitor.py monitor  - Monitora fila em tempo real")
        print("  python3 redis_monitor.py check    - Verifica todas as filas")
        print("  python3 redis_monitor.py test     - Testa conexão Laravel")
        print("\nExemplo:")
        print("  python3 redis_monitor.py monitor")
