# ⚡ Início Rápido - ClinicChat

## 🚀 Setup em 5 Minutos

### 1. Clone e Configure
```bash
git clone https://github.com/seu-usuario/clinicchat.git
cd clinicchat
```

### 2. Backend (Python)
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 3. Frontend (Node.js)
```bash
cd frontend
npm install
```

### 4. Configurar Banco
```bash
# Criar banco PostgreSQL
createdb clinicchat

# Configurar .env
cp config_example.env .env
# Editar .env com suas credenciais
```

### 5. Iniciar Tudo
```bash
.\start_services.bat
```

## 🌐 Acessos
- **Novo Dashboard**: http://localhost:3001/conversas
- **Dashboard Antigo**: http://localhost:8080

## 📁 Estrutura
```
clinicchat/
├── main.py              # API principal
├── web_interface.py     # Dashboard FastAPI
├── storage.py           # Banco PostgreSQL
├── frontend/            # Next.js 14
├── start_services.bat   # Iniciar tudo
└── README.md           # Documentação completa
```

## 🔧 Comandos Úteis
```bash
# Backend
python main.py
uvicorn web_interface:app --reload

# Frontend
cd frontend
npm run dev

# Scripts
.\start_services.bat    # Tudo
.\start_frontend.bat    # Só frontend
```

---
**⚡ Pronto! Seu sistema está rodando!**
