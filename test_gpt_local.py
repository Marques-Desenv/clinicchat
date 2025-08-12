#!/usr/bin/env python3
"""
Script para testar a conexão com o GPT-OSS-20B local
"""

import requests
import json
import sys
from config import Config

def test_gpt_connection():
    """Testa a conexão com o GPT-OSS-20B local"""
    print("🤖 Testando conexão com GPT-OSS-20B Local")
    print("=" * 50)
    
    # Teste 1: Verificar se o servidor está rodando
    try:
        response = requests.get(f"{Config.OPENAI_BASE_URL}/models", timeout=10)
        if response.status_code == 200:
            print("✅ Servidor GPT-OSS-20B está rodando")
            models = response.json()
            print(f"📋 Modelos disponíveis: {models}")
        else:
            print(f"❌ Erro ao acessar modelos: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Não foi possível conectar ao servidor GPT-OSS-20B")
        print(f"🔗 URL tentada: {Config.OPENAI_BASE_URL}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False
    
    # Teste 2: Testar uma chamada de chat
    try:
        chat_data = {
            "model": Config.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": "Você é um assistente útil."},
                {"role": "user", "content": "Olá! Como você está?"}
            ],
            "max_tokens": 100,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{Config.OPENAI_BASE_URL}/chat/completions",
            json=chat_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Teste de chat funcionando!")
            print(f"💬 Resposta: {result['choices'][0]['message']['content']}")
        else:
            print(f"❌ Erro no teste de chat: {response.status_code}")
            print(f"📝 Resposta: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste de chat: {e}")
        return False
    
    print("\n🎉 Todos os testes passaram! GPT-OSS-20B está funcionando corretamente.")
    return True

def test_config():
    """Testa as configurações"""
    print("\n⚙️ Verificando configurações:")
    print(f"   Modelo: {Config.OPENAI_MODEL}")
    print(f"   API Base URL: {Config.OPENAI_BASE_URL}")
    print(f"   API Key: {Config.OPENAI_API_KEY}")
    print(f"   Webhook URL: {Config.WEBHOOK_URL}")

def main():
    """Função principal"""
    print("🚀 Teste de Conexão GPT-OSS-20B Local")
    print("=" * 50)
    
    # Verificar configurações
    test_config()
    
    # Testar conexão
    if test_gpt_connection():
        print("\n✅ Sistema pronto para uso!")
        print("\n💡 Para executar o sistema completo:")
        print("   python main.py")
        print("\n💡 Para executar exemplos:")
        print("   python examples.py")
    else:
        print("\n❌ Problemas detectados. Verifique:")
        print("   1. Se o GPT-OSS-20B está rodando na porta 1234")
        print("   2. Se as configurações no .env estão corretas")
        print("   3. Se não há firewall bloqueando a porta")
        sys.exit(1)

if __name__ == "__main__":
    main()
