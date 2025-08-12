# ClinicChat - Sistema de Chat Inteligente para Clínicas

Sistema completo de chat inteligente desenvolvido para clínicas médicas, com dashboard moderno e integração com APIs de IA.

## 🚀 Características

- **Backend FastAPI** com PostgreSQL
- **Frontend Next.js 14** com design moderno
- **Sistema Multi-tenant** para múltiplas clínicas
- **Dashboard Responsivo** com tema claro/escuro
- **Integração com APIs** (OpenAI, Z-API, Clinicorp)
- **Autenticação e Autorização**
- **Sistema de Conversas** com KPIs em tempo real

## 🛠️ Stack Tecnológica

### Backend
- **FastAPI** - Framework web
- **PostgreSQL** - Banco de dados
- **SQLAlchemy** - ORM
- **Pydantic** - Validação de dados
- **Python 3.11+**

### Frontend
- **Next.js 14** - Framework React
- **TypeScript** - Tipagem estática
- **Tailwind CSS** - Estilização
- **next-themes** - Tema claro/escuro
- **lucide-react** - Ícones
- **Zustand** - Gerenciamento de estado

## 📁 Estrutura do Projeto

```
ClinicChat/
├── backend/                 # Backend FastAPI
│   ├── main.py             # API principal
│   ├── web_interface.py    # Dashboard FastAPI
│   ├── storage.py          # Banco de dados
│   ├── config.py           # Configurações
│   └── requirements.txt    # Dependências Python
├── frontend/               # Frontend Next.js
│   ├── app/               # App Router
│   ├── components/        # Componentes React
│   ├── lib/              # Utilitários
│   ├── data/             # Dados mock
│   └── package.json      # Dependências Node.js
├── start_services.bat    # Script de inicialização
├── start_frontend.bat    # Script frontend
└── README.md            # Este arquivo
```

## 🚀 Instalação e Configuração

### Pré-requisitos
- Python 3.11+
- Node.js 18+
- PostgreSQL
- Git

### 1. Clone o Repositório
```bash
git clone https://github.com/seu-usuario/clinicchat.git
cd clinicchat
```

### 2. Configurar Backend
```bash
# Criar ambiente virtual
python -m venv .venv

# Ativar ambiente (Windows)
.venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configurar Banco de Dados
```bash
# Criar banco PostgreSQL
createdb clinicchat

# Configurar variáveis de ambiente
cp config_example.env .env
# Editar .env com suas configurações
```

### 4. Configurar Frontend
```bash
cd frontend
npm install
```

### 5. Iniciar Serviços
```bash
# Opção 1: Script automático
.\start_services.bat

# Opção 2: Manual
# Terminal 1 - Backend
python main.py
uvicorn web_interface:app --host 0.0.0.0 --port 8080 --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

## 🌐 Acessos

- **Frontend (Novo Dashboard)**: http://localhost:3001/conversas
- **Backend (Dashboard Antigo)**: http://localhost:8080
- **API Principal**: http://localhost:8000

## 📊 Funcionalidades

### Dashboard Moderno
- ✅ Sidebar com navegação
- ✅ Topbar com filtros
- ✅ Tabs para diferentes tipos de conversas
- ✅ Cards de conversas
- ✅ KPIs em tempo real
- ✅ Tema claro/escuro
- ✅ Design responsivo

### Sistema de Conversas
- ✅ Listagem de conversas
- ✅ Filtros por status
- ✅ Busca por texto
- ✅ KPIs: Total, Agentes, Canais
- ✅ Integração com APIs externas

### Multi-tenancy
- ✅ Suporte a múltiplas clínicas
- ✅ Separação de dados por tenant
- ✅ Branding personalizado
- ✅ Configurações por tenant

## 🔧 Configuração de Variáveis de Ambiente

Crie um arquivo `.env` baseado no `config_example.env`:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_USER=clinicchat
DB_PASSWORD=clinicchat
DB_NAME=clinicchat

# APIs
OPENAI_API_KEY=sua_chave_openai
WEBHOOK_URL=sua_url_webhook

# Admin
DASHBOARD_ADMIN_EMAIL=admin@clinica.com
DASHBOARD_ADMIN_PASSWORD=senha_forte
```

## 📝 Scripts Disponíveis

### Backend
```bash
# Iniciar API principal
python main.py

# Iniciar dashboard FastAPI
uvicorn web_interface:app --host 0.0.0.0 --port 8080 --reload
```

### Frontend
```bash
# Desenvolvimento
npm run dev

# Build
npm run build

# Produção
npm start
```

### Scripts Batch (Windows)
```bash
# Iniciar tudo
.\start_services.bat

# Apenas frontend
.\start_frontend.bat
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Suporte

Para suporte, envie um email para suporte@clinicchat.com ou abra uma issue no GitHub.

## 🔄 Changelog

### v1.0.0
- ✅ Sistema completo de chat inteligente
- ✅ Dashboard moderno com Next.js
- ✅ Integração com PostgreSQL
- ✅ Sistema multi-tenant
- ✅ Tema claro/escuro
- ✅ KPIs em tempo real

---

**Desenvolvido com ❤️ para revolucionar o atendimento em clínicas médicas**
