#!/usr/bin/env python3
"""
Exemplo de uso do sistema de jobs Python-Laravel
"""

import time
from job_dispatcher import JobDispatcher
from laravel_client import LaravelClient

def main():
    """Função principal com exemplos de uso"""
    
    print("=== Sistema de Jobs Python-Laravel ===\n")
    
    # Criar instância do despachador
    dispatcher = JobDispatcher()
    
    # Verificar saúde do sistema
    print("1. Verificando saúde do sistema...")
    health = dispatcher.health_check()
    print(f"Status: {health}\n")
    
    # Exemplo 1: Despachar job de email para Laravel
    print("2. Despachando job de email para Laravel...")
    email_payload = {
        'to': 'usuario@exemplo.com',
        'subject': 'Teste de Job Python',
        'body': 'Este é um teste de job enviado do Python para o Laravel'
    }
    
    try:
        email_result = dispatcher.dispatch_to_laravel('email', email_payload, queue='emails')
        print(f"Resultado: {email_result}\n")
    except Exception as e:
        print(f"Erro: {e}\n")
    
    # Exemplo 2: Despachar job de notificação
    print("3. Despachando job de notificação...")
    notification_payload = {
        'user_id': 123,
        'message': 'Nova notificação do sistema Python',
        'type': 'info'
    }
    
    try:
        notif_result = dispatcher.dispatch_to_laravel('notification', notification_payload)
        print(f"Resultado: {notif_result}\n")
    except Exception as e:
        print(f"Erro: {e}\n")
    
    # Exemplo 3: Processar job localmente (fallback)
    print("4. Processando job localmente...")
    data_payload = {
        'operation': 'data_analysis',
        'input_size': 1000,
        'parameters': {'algorithm': 'kmeans', 'clusters': 5}
    }
    
    local_result = dispatcher.process_locally('data_processing', data_payload)
    print(f"Resultado: {local_result}\n")
    
    # Exemplo 4: Verificar status de filas
    print("5. Verificando status das filas...")
    queue_status = dispatcher.get_queue_status()
    print(f"Status das filas: {queue_status}\n")
    
    # Exemplo 5: Listar jobs locais
    print("6. Jobs locais ativos:")
    local_jobs = dispatcher.list_local_jobs()
    for job in local_jobs:
        print(f"  - {job['job_id']}: {job['type']}")
    print()
    
    # Exemplo 6: Aguardar processamento de jobs locais
    print("7. Aguardando processamento de jobs locais...")
    time.sleep(5)  # Aguardar alguns segundos para processamento
    
    # Exemplo 7: Verificar status de um job específico
    if local_jobs:
        job_id = local_jobs[0]['job_id']
        print(f"8. Verificando status do job {job_id}...")
        job_status = dispatcher.get_job_status(job_id, source='local')
        print(f"Status: {job_status}\n")
    
    print("=== Exemplo concluído ===")

def example_with_custom_laravel():
    """Exemplo com configuração customizada do Laravel"""
    
    print("\n=== Exemplo com Laravel Customizado ===\n")
    
    # Criar cliente Laravel customizado
    custom_laravel = LaravelClient(
        base_url='http://meu-laravel.com',
        api_token='meu-token-secreto'
    )
    
    # Criar despachador com cliente customizado
    custom_dispatcher = JobDispatcher(custom_laravel)
    
    # Testar conexão
    print("Testando conexão com Laravel customizado...")
    is_healthy = custom_laravel.health_check()
    print(f"Laravel disponível: {is_healthy}\n")
    
    if is_healthy:
        # Despachar job customizado
        custom_payload = {
            'action': 'custom_operation',
            'data': {'custom': 'value'},
            'priority': 'high'
        }
        
        try:
            result = custom_dispatcher.dispatch_to_laravel('custom', custom_payload, queue='priority')
            print(f"Job customizado despachado: {result}")
        except Exception as e:
            print(f"Erro ao despachar job customizado: {e}")

if __name__ == "__main__":
    # Executar exemplo principal
    main()
    
    # Executar exemplo com Laravel customizado
    example_with_custom_laravel()
