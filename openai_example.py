#!/usr/bin/env python3
"""
Exemplo de uso do worker OpenAI
"""

import time
import json
from openai_worker import create_openai_request
from config import Config
import redis

def test_openai_worker():
    """Testa o worker OpenAI"""
    
    print("=== Teste do Worker OpenAI ===\n")
    
    # Conectar ao Redis
    redis_client = redis.Redis(
        host=Config.REDIS_HOST,
        port=Config.REDIS_PORT,
        db=Config.REDIS_DB,
        password=Config.REDIS_PASSWORD,
        decode_responses=True
    )
    
    # Teste 1: Criar uma requisição simples
    print("1. Criando requisição OpenAI...")
    request_id = create_openai_request(
        message="Olá! Como você está hoje?",
        model="gpt-3.5-turbo",
        max_tokens=100,
        temperature=0.7
    )
    print(f"   Requisição criada com ID: {request_id}")
    
    # Teste 2: Criar uma requisição mais complexa
    print("\n2. Criando requisição complexa...")
    complex_request_id = create_openai_request(
        message="Explique o que é inteligência artificial em 3 parágrafos",
        model="gpt-3.5-turbo",
        max_tokens=300,
        temperature=0.5,
        system_prompt="Você é um professor especialista em tecnologia."
    )
    print(f"   Requisição complexa criada com ID: {complex_request_id}")
    
    # Teste 3: Monitorar status das requisições
    print("\n3. Monitorando status das requisições...")
    
    for i in range(10):  # Monitorar por 10 segundos
        print(f"   Verificação {i+1}/10:")
        
        # Verificar status da primeira requisição
        status_key = f"openai_status:{request_id}"
        status_data = redis_client.get(status_key)
        
        if status_data:
            status = json.loads(status_data)
            print(f"     {request_id}: {status.get('status', 'unknown')}")
        else:
            print(f"     {request_id}: não encontrado")
        
        # Verificar status da segunda requisição
        status_key = f"openai_status:{complex_request_id}"
        status_data = redis_client.get(status_key)
        
        if status_data:
            status = json.loads(status_data)
            print(f"     {complex_request_id}: {status.get('status', 'unknown')}")
        else:
            print(f"     {complex_request_id}: não encontrado")
        
        # Verificar se há respostas
        response_key = f"openai_response:{request_id}"
        response_data = redis_client.get(response_key)
        
        if response_data:
            response = json.loads(response_data)
            print(f"     ✅ Resposta recebida para {request_id}:")
            print(f"        {response.get('response', '')[:100]}...")
            break
        
        response_key = f"openai_response:{complex_request_id}"
        response_data = redis_client.get(response_key)
        
        if response_data:
            response = json.loads(response_data)
            print(f"     ✅ Resposta recebida para {complex_request_id}:")
            print(f"        {response.get('response', '')[:100]}...")
            break
        
        print("     Aguardando...")
        time.sleep(1)
    
    # Teste 4: Listar todas as requisições ativas
    print("\n4. Requisições ativas no Redis:")
    
    # Buscar por padrões de chaves
    status_keys = redis_client.keys("openai_status:*")
    response_keys = redis_client.keys("openai_response:*")
    
    print(f"   Status keys: {len(status_keys)}")
    print(f"   Response keys: {len(response_keys)}")
    
    for key in status_keys[:5]:  # Mostrar apenas as primeiras 5
        data = redis_client.get(key)
        if data:
            status = json.loads(data)
            print(f"     {key}: {status.get('status', 'unknown')}")
    
    print("\n=== Teste concluído ===")
    print("\nPara ver as respostas completas, verifique o Redis ou aguarde o worker processar.")

def create_custom_request():
    """Cria uma requisição customizada"""
    
    print("\n=== Criando Requisição Customizada ===\n")
    
    message = input("Digite sua mensagem: ")
    model = input("Modelo (gpt-3.5-turbo): ") or "gpt-3.5-turbo"
    max_tokens = input("Máximo de tokens (150): ") or "150"
    temperature = input("Temperatura (0.7): ") or "0.7"
    
    try:
        max_tokens = int(max_tokens)
        temperature = float(temperature)
    except ValueError:
        print("Valores inválidos, usando padrões")
        max_tokens = 150
        temperature = 0.7
    
    request_id = create_openai_request(
        message=message,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature
    )
    
    print(f"\n✅ Requisição criada com ID: {request_id}")
    print("Aguarde o worker processar e verifique o Redis para a resposta.")

if __name__ == "__main__":
    try:
        test_openai_worker()
        
        # Perguntar se quer criar uma requisição customizada
        response = input("\nDeseja criar uma requisição customizada? (s/n): ")
        if response.lower() in ['s', 'sim', 'y', 'yes']:
            create_custom_request()
            
    except KeyboardInterrupt:
        print("\n\nTeste interrompido pelo usuário")
    except Exception as e:
        print(f"\nErro durante o teste: {e}")
        print("Certifique-se de que:")
        print("1. O worker OpenAI está rodando")
        print("2. O Redis está acessível")
        print("3. As dependências estão instaladas")
