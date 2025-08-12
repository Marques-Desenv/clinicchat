# 🚀 Configuração e Execução do Sistema

## 📋 Pré-requisitos

- Python 3.8 ou superior
- **GPT-OSS-20B rodando localmente** (porta 1234)
- Conta no Z-API para integração com WhatsApp
- Acesso à API do Clinicorp

## ⚙️ Configuração Inicial

### 1. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 2. Configurar GPT-OSS-20B Local
Certifique-se de que o modelo GPT-OSS-20B está rodando localmente:

```bash
# Exemplo de comando para rodar o modelo (ajuste conforme sua instalação)
ollama run gpt-oss-20b
# ou
python -m llama_cpp.server --model gpt-oss-20b.gguf --port 1234
```

### 3. Configurar Variáveis de Ambiente
Copie o arquivo `config_example.env` para `.env` e preencha com suas credenciais:

```bash
cp config_example.env .env
```

Edite o arquivo `.env` com suas informações:
```env
# Configurações da API Clinicorp
CLINICORP_API_URL=https://sistema.clinicorp.com/api
CLINICORP_API_KEY=sua_chave_api_aqui
CLINICORP_CLINIC_ID=seu_id_clinica_aqui

# Configurações do GPT-OSS-20B Local
OPENAI_API_KEY=local
OPENAI_MODEL=gpt-oss-20b
OPENAI_BASE_URL=http://localhost:1234/v1

# Configurações da aplicação
APP_ENV=development
LOG_LEVEL=INFO

# Configurações do servidor
HOST=0.0.0.0
PORT=8000

# Configurações de timezone
TIMEZONE=America/Sao_Paulo

# Configurações do webhook Z-API
WEBHOOK_URL=https://n8n.cmcursos.com.br/webhook/zapi
```

### 4. Configurar Webhook no Z-API

No painel do Z-API, configure o webhook para:
- **URL**: `https://n8n.cmcursos.com.br/webhook/zapi`
- **Método**: POST
- **Eventos**: Mensagens recebidas

## 🏃‍♂️ Executando o Sistema

### Opção 1: Executar Diretamente
```bash
python main.py
```

### Opção 2: Usar Uvicorn
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Opção 3: Executar Exemplos
```bash
python examples.py
```

## 🌐 Endpoints Disponíveis

- **GET** `/` - Página inicial
- **GET** `/health` - Status da aplicação
- **POST** `/webhook/zapi` - Webhook do Z-API
- **POST** `/processar-mensagem` - Processar mensagem diretamente
- **POST** `/executar-acao` - Executar ação específica

## 📱 Testando o Sistema

### 1. Verificar Status
```bash
curl http://localhost:8000/health
```

### 2. Testar Processamento de Mensagem
```bash
curl -X POST "http://localhost:8000/processar-mensagem" \
  -H "Content-Type: application/json" \
  -d '{
    "id_mensagem": "test_001",
    "tipo": "texto",
    "conteudo": "Quero marcar uma consulta de ortodontia",
    "telefone_remetente": "5511999999999",
    "timestamp": "2024-01-15T10:00:00"
  }'
```

### 3. Testar Exemplos
```bash
python examples.py
```

## 🔧 Configuração do Z-API

### 1. Criar Conta
- Acesse [z-api.io](https://z-api.io)
- Crie uma conta e conecte seu WhatsApp

### 2. Configurar Webhook
- No painel, vá em "Configurações" > "Webhooks"
- Adicione nova URL: `https://n8n.cmcursos.com.br/webhook/zapi`
- Selecione eventos: "Mensagem recebida"
- Salve as configurações

### 3. Testar Conexão
- Envie uma mensagem para o número conectado
- Verifique os logs da aplicação para confirmar recebimento

## 🤖 Configuração do GPT-OSS-20B Local

### 1. Instalação do Ollama (Recomendado)
```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Windows (WSL2)
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Baixar e Executar o Modelo
```bash
# Baixar o modelo
ollama pull gpt-oss-20b

# Executar o modelo
ollama serve gpt-oss-20b
```

### 3. Verificar Funcionamento
```bash
# Testar se está respondendo
curl http://localhost:1234/v1/models
```

## 🚨 Solução de Problemas

### Erro de Conexão com GPT-OSS-20B
- Verifique se o modelo está rodando na porta 1234
- Confirme se o endpoint `/v1/chat/completions` está acessível
- Verifique os logs do modelo local

### Erro de Conexão com Clinicorp
- Confirme se a URL da API está correta
- Verifique se a API key tem permissões adequadas
- Confirme se o ID da clínica está correto

### Webhook não recebe mensagens
- Verifique se a URL está acessível publicamente
- Confirme se o Z-API está ativo
- Verifique os logs da aplicação

### Erro de Dependências
```bash
pip install --upgrade -r requirements.txt
```

## 📊 Monitoramento

### Logs da Aplicação
Os logs são exibidos no console e incluem:
- Mensagens recebidas
- Processamento de IA
- Chamadas para API Clinicorp
- Erros e exceções

### Métricas de Saúde
- Endpoint `/health` retorna status geral
- Verifique logs para detalhes de funcionamento

## 🔒 Segurança

- Nunca compartilhe suas API keys
- Use HTTPS em produção
- Configure firewall adequadamente
- Monitore logs para atividades suspeitas

## 🚀 Deploy em Produção

### 1. Servidor
- Use um servidor com Python 3.8+
- Configure nginx como proxy reverso
- Use PM2 ou systemd para gerenciar processos

### 2. SSL/HTTPS
- Configure certificado SSL válido
- Atualize URL do webhook no Z-API

### 3. Variáveis de Ambiente
- Configure variáveis de produção
- Use gerenciador de segredos se disponível

### 4. GPT-OSS-20B em Produção
- Use um servidor dedicado para o modelo
- Configure balanceamento de carga se necessário
- Monitore uso de recursos (GPU/RAM)

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs da aplicação
2. Consulte a documentação da API Clinicorp
3. Verifique a documentação do Z-API
4. Teste com exemplos fornecidos
5. Verifique se o GPT-OSS-20B está rodando

## 🎯 Próximos Passos

1. **Teste Local**: Execute os exemplos e teste endpoints
2. **Configuração Z-API**: Configure webhook e teste recebimento
3. **Integração Clinicorp**: Teste conexão com API externa
4. **Deploy**: Configure servidor de produção
5. **Monitoramento**: Implemente alertas e métricas

---

**🎉 Sistema configurado e pronto para uso com GPT-OSS-20B local!**
