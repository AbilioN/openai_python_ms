#!/usr/bin/env python3
"""
Script de teste para verificar se o sistema Python-Laravel está funcionando
"""

import sys
import time
from config import Config

def test_imports():
    """Testa se todas as importações estão funcionando"""
    print("1. Testando importações...")
    
    try:
        from laravel_client import LaravelClient
        print("  ✓ LaravelClient importado com sucesso")
    except ImportError as e:
        print(f"  ✗ Erro ao importar LaravelClient: {e}")
        return False
    
    try:
        from job_worker import celery_app
        print("  ✓ Celery app importado com sucesso")
    except ImportError as e:
        print(f"  ✗ Erro ao importar Celery app: {e}")
        return False
    
    try:
        from job_dispatcher import JobDispatcher
        print("  ✓ JobDispatcher importado com sucesso")
    except ImportError as e:
        print(f"  ✗ Erro ao importar JobDispatcher: {e}")
        return False
    
    return True

def test_config():
    """Testa se as configurações estão carregadas"""
    print("\n2. Testando configurações...")
    
    try:
        print(f"  Laravel URL: {Config.LARAVEL_BASE_URL}")
        print(f"  Redis Host: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
        print(f"  Queue Name: {Config.JOB_QUEUE_NAME}")
        print(f"  Worker Concurrency: {Config.WORKER_CONCURRENCY}")
        print("  ✓ Configurações carregadas com sucesso")
        return True
    except Exception as e:
        print(f"  ✗ Erro ao carregar configurações: {e}")
        return False

def test_redis_connection():
    """Testa conexão com Redis"""
    print("\n3. Testando conexão com Redis...")
    
    try:
        import redis
        r = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT,
            db=Config.REDIS_DB,
            password=Config.REDIS_PASSWORD,
            socket_connect_timeout=5
        )
        r.ping()
        print("  ✓ Conexão com Redis estabelecida")
        return True
    except Exception as e:
        print(f"  ✗ Erro ao conectar com Redis: {e}")
        print("  Dica: Certifique-se de que o Redis está rodando")
        return False

def test_laravel_connection():
    """Testa conexão com Laravel"""
    print("\n4. Testando conexão com Laravel...")
    
    try:
        from laravel_client import LaravelClient
        client = LaravelClient()
        
        # Testar health check
        is_healthy = client.health_check()
        if is_healthy:
            print("  ✓ Conexão com Laravel estabelecida")
            return True
        else:
            print("  ⚠ Laravel respondeu mas não está saudável")
            return False
            
    except Exception as e:
        print(f"  ⚠ Erro ao conectar com Laravel: {e}")
        print("  Dica: Isso é normal se o Laravel não estiver rodando")
        return True  # Não é crítico para o funcionamento local

def test_celery_setup():
    """Testa configuração do Celery"""
    print("\n5. Testando configuração do Celery...")
    
    try:
        from job_worker import celery_app
        print(f"  Broker: {celery_app.conf.broker_url}")
        print(f"  Backend: {celery_app.conf.result_backend}")
        print(f"  Serializer: {celery_app.conf.task_serializer}")
        print("  ✓ Celery configurado com sucesso")
        return True
    except Exception as e:
        print(f"  ✗ Erro na configuração do Celery: {e}")
        return False

def test_job_dispatcher():
    """Testa o despachador de jobs"""
    print("\n6. Testando despachador de jobs...")
    
    try:
        from job_dispatcher import JobDispatcher
        dispatcher = JobDispatcher()
        
        # Testar health check
        health = dispatcher.health_check()
        print(f"  Health check: {health}")
        
        print("  ✓ JobDispatcher funcionando")
        return True
    except Exception as e:
        print(f"  ✗ Erro no JobDispatcher: {e}")
        return False

def run_basic_test():
    """Executa um teste básico de job local"""
    print("\n7. Executando teste básico de job...")
    
    try:
        from job_dispatcher import JobDispatcher
        dispatcher = JobDispatcher()
        
        # Testar job local
        test_payload = {'test': 'data', 'timestamp': time.time()}
        result = dispatcher.process_locally('test', test_payload)
        
        print(f"  Job local criado: {result}")
        print("  ✓ Teste de job local funcionando")
        return True
    except Exception as e:
        print(f"  ✗ Erro no teste de job local: {e}")
        return False

def main():
    """Função principal de teste"""
    print("=== Teste do Sistema Python-Laravel ===\n")
    
    tests = [
        test_imports,
        test_config,
        test_redis_connection,
        test_laravel_connection,
        test_celery_setup,
        test_job_dispatcher,
        run_basic_test
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"  ✗ Teste falhou com exceção: {e}")
    
    print(f"\n=== Resultado dos Testes ===")
    print(f"Passou: {passed}/{total}")
    
    if passed == total:
        print("🎉 Todos os testes passaram! O sistema está funcionando.")
        print("\nPara usar o sistema:")
        print("1. Inicie o worker: ./start_worker.sh")
        print("2. Execute o exemplo: python example_usage.py")
    else:
        print("⚠ Alguns testes falharam. Verifique as configurações.")
        print("\nProblemas comuns:")
        print("- Redis não está rodando")
        print("- Dependências não instaladas")
        print("- Configurações incorretas no .env")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
