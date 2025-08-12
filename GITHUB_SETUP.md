# 🚀 Configuração do GitHub para ClinicChat

## 📋 Passos para Subir o Projeto no GitHub

### 1. Instalar Git (se não tiver)
```bash
# Windows - Baixar de: https://git-scm.com/download/win
# Ou usar winget:
winget install Git.Git
```

### 2. Configurar Git
```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

### 3. Criar Repositório no GitHub
1. Acesse: https://github.com
2. Clique em "New repository"
3. Nome: `clinicchat`
4. Descrição: "Sistema de Chat Inteligente para Clínicas"
5. Público ou Privado (sua escolha)
6. **NÃO** inicialize com README (já temos)
7. Clique em "Create repository"

### 4. Inicializar Git Local
```bash
# No diretório do projeto
git init
git add .
git commit -m "Initial commit: Sistema ClinicChat completo"
```

### 5. Conectar ao GitHub
```bash
# Substitua 'seu-usuario' pelo seu nome de usuário do GitHub
git remote add origin https://github.com/seu-usuario/clinicchat.git
git branch -M main
git push -u origin main
```

## 📁 Arquivos Incluídos no Repositório

### ✅ Incluídos
- `main.py` - API principal
- `web_interface.py` - Dashboard FastAPI
- `storage.py` - Banco de dados
- `config.py` - Configurações
- `requirements.txt` - Dependências Python
- `frontend/` - Todo o frontend Next.js
- `start_services.bat` - Script de inicialização
- `start_frontend.bat` - Script do frontend
- `README.md` - Documentação completa
- `LICENSE` - Licença MIT
- `.gitignore` - Arquivos ignorados

### ❌ Excluídos (por segurança)
- `.env` - Variáveis de ambiente
- `.venv/` - Ambiente virtual
- `frontend/node_modules/` - Dependências Node.js
- `frontend/.next/` - Build do Next.js
- `__pycache__/` - Cache Python
- `*.db` - Bancos de dados
- `*.log` - Logs

## 🔧 Configuração Após Clone

### 1. Clonar Repositório
```bash
git clone https://github.com/seu-usuario/clinicchat.git
cd clinicchat
```

### 2. Configurar Backend
```bash
# Criar ambiente virtual
python -m venv .venv

# Ativar (Windows)
.venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configurar Frontend
```bash
cd frontend
npm install
```

### 4. Configurar Variáveis de Ambiente
```bash
# Copiar exemplo
cp config_example.env .env

# Editar com suas configurações
notepad .env
```

### 5. Iniciar Serviços
```bash
# Voltar para raiz
cd ..

# Iniciar tudo
.\start_services.bat
```

## 🌐 URLs Após Configuração

- **Frontend**: http://localhost:3001/conversas
- **Backend**: http://localhost:8080
- **API**: http://localhost:8000

## 📝 Comandos Git Úteis

```bash
# Ver status
git status

# Adicionar mudanças
git add .

# Commit
git commit -m "Descrição da mudança"

# Push
git push

# Pull (atualizar)
git pull

# Ver histórico
git log --oneline
```

## 🔒 Segurança

### Arquivos Sensíveis (NÃO commitar)
- `.env` - Credenciais
- `*.key` - Chaves privadas
- `*.pem` - Certificados
- `config_example.env` - Exemplo (pode commitar)

### Arquivos Seguros (commitar)
- `README.md` - Documentação
- `requirements.txt` - Dependências
- `package.json` - Dependências Node.js
- Código fonte

## 🚀 Deploy

### Opção 1: Vercel (Frontend)
1. Conecte o repositório ao Vercel
2. Configure build: `cd frontend && npm run build`
3. Deploy automático

### Opção 2: Railway/Heroku (Backend)
1. Conecte o repositório
2. Configure variáveis de ambiente
3. Deploy automático

### Opção 3: VPS
1. Clone no servidor
2. Configure nginx/apache
3. Use PM2 para Node.js
4. Use systemd para Python

## 📞 Suporte

Se tiver problemas:
1. Verifique se o Git está instalado
2. Confirme as credenciais do GitHub
3. Verifique se o repositório foi criado
4. Confirme se todos os arquivos estão no `.gitignore`

---

**🎉 Seu projeto ClinicChat está pronto para o GitHub!**
