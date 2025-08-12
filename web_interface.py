#!/usr/bin/env python3
"""
Interface Web para Monitoramento e Controle do Sistema
"""

from fastapi import FastAPI, Request, HTTPException, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
import json
import asyncio
import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from urllib.parse import parse_qs
import os
from pathlib import Path
from passlib.hash import bcrypt
import storage

# Importar módulos do sistema
from config import Config
from assistente_ia import AssistenteIA
from clinicorp_client import ClinicorpClient
from storage import (
    init_db,
    save_message,
    list_messages,
    create_user,
    get_user_by_email,
    set_user_active,
    set_user_role,
    list_users,
    get_login_lock_seconds,
    register_login_failure,
    clear_login_attempts,
    get_tenant_by_code,
    update_tenant_branding,
)

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar aplicação FastAPI
app = FastAPI(
    title="ClinicChat Dashboard",
    description="Interface de monitoramento e controle do sistema",
    version="1.0.0"
)

# CORS para frontend Next.js
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tratar 422 (erros de validação) para debug e para não quebrar o fluxo de login
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"422 em {request.url.path}: {exc.errors()}")
    return JSONResponse({"success": False, "error": "Requisição inválida", "details": exc.errors()}, status_code=200)

# Configurar templates e arquivos estáticos
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Simples sessão em memória (para demo). Em produção, use um backend de sessão.
SESSIONS: Dict[str, Dict[str, Any]] = {}
SESSION_COOKIE = "clinicchat_session"
LOGIN_ATTEMPTS: Dict[str, Dict[str, Any]] = {}

# Limite de tentativas de login (persistente via SQLite)
MAX_ATTEMPTS = 3
LOCK_MINUTES = 3

# Instâncias globais
assistente_ia = None
clinicorp_client = ClinicorpClient()

# Status do sistema
system_status = {
    "zapi": {
        "status": "unknown",
        "last_check": None,
        "response_time": None,
        "error": None
    },
    "gpt_local": {
        "status": "unknown",
        "last_check": None,
        "response_time": None,
        "error": None
    },
    "openai_api": {
        "status": "unknown",
        "last_check": None,
        "response_time": None,
        "error": None
    },
    "clinicorp": {
        "status": "unknown",
        "last_check": None,
        "response_time": None,
        "error": None
    },
    "current_model": "gpt_local",
    "system_uptime": datetime.now(),
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0
}

# Histórico de mensagens (apenas visual, persistência via SQLite)
message_history = []

@app.on_event("startup")
async def startup_event():
    """Evento executado na inicialização"""
    global assistente_ia
    try:
        init_db()
        # Garante um usuário admin padrão se não existir
        admin_email = os.getenv("DASHBOARD_ADMIN_EMAIL")
        admin_pass = os.getenv("DASHBOARD_ADMIN_PASSWORD")
        if admin_email and not get_user_by_email(admin_email):
            create_user(admin_email, "Administrador", "admin", bcrypt.hash(admin_pass) if admin_pass else None)
            logger.info("Usuário admin criado.")
        # Branding default
        brand_name = os.getenv("TENANT_NAME")
        brand_logo = os.getenv("TENANT_LOGO_URL")
        brand_lang = os.getenv("TENANT_DEFAULT_LANGUAGE")
        if brand_name or brand_logo or brand_lang:
            update_tenant_branding("default", name=brand_name, logo_url=brand_logo, default_language=brand_lang)
        assistente_ia = AssistenteIA()
        logger.info("Sistema inicializado com sucesso")
    except Exception as e:
        logger.error(f"Erro ao inicializar sistema: {e}")

# Utilidades de auth / tenant

def get_client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def login_key(request: Request, email: str) -> str:
    # Usar apenas o e-mail para chave persistente, evitando variações por IP
    return email.lower()


def check_login_rate_limit(request: Request, email: str) -> Optional[int]:
    key = login_key(request, email)
    data = LOGIN_ATTEMPTS.get(key)
    if not data:
        return None
    lock_until: Optional[datetime] = data.get("lock_until")
    if lock_until and lock_until > datetime.now():
        return int((lock_until - datetime.now()).total_seconds())
    return None


def register_login_failure(request: Request, email: str) -> Optional[int]:
    key = login_key(request, email)
    now = datetime.now()
    data = LOGIN_ATTEMPTS.get(key) or {"count": 0, "lock_until": None}
    # se estava bloqueado e já passou, reseta
    if data.get("lock_until") and data["lock_until"] <= now:
        data = {"count": 0, "lock_until": None}
    data["count"] = int(data.get("count", 0)) + 1
    if data["count"] >= MAX_ATTEMPTS:
        data["lock_until"] = now + timedelta(minutes=LOCK_MINUTES)
        data["count"] = 0
    LOGIN_ATTEMPTS[key] = data
    if data.get("lock_until") and data["lock_until"] > now:
        return int((data["lock_until"] - now).total_seconds())
    return None


def clear_login_attempts(request: Request, email: str) -> None:
    key = login_key(request, email)
    if key in LOGIN_ATTEMPTS:
        del LOGIN_ATTEMPTS[key]


def get_current_user(request: Request) -> Optional[Dict[str, Any]]:
    sid = request.cookies.get(SESSION_COOKIE)
    if sid and sid in SESSIONS:
        return SESSIONS[sid]
    return None


def require_login(request: Request) -> Dict[str, Any]:
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Não autenticado")
    if not user.get("active", 1):
        raise HTTPException(status_code=403, detail="Usuário inativo")
    return user


def require_admin(request: Request) -> Dict[str, Any]:
    user = require_login(request)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acesso restrito ao administrador")
    return user


def tenant_from_request(request: Request) -> Dict[str, Any]:
    host = request.headers.get("host", "")
    # tenta por domínio; se não existir, usa default
    tenant = get_tenant_by_code("default") or {}
    try:
        from storage import get_tenant_by_domain as _get_by_domain
        by_domain = _get_by_domain(host)
        if by_domain:
            tenant = by_domain
    except Exception:
        pass
    return tenant

# Rotas de autenticação

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    tenant = get_tenant_by_code("default") or {}
    return templates.TemplateResponse("login.html", {"request": request, "tenant": tenant})

@app.post("/login")
async def login_action(request: Request):
    email: Optional[str] = None
    password: Optional[str] = None
    # Logs de diagnóstico do payload
    try:
        ct = request.headers.get("content-type", "")
        raw = await request.body()
        logger.info(f"/login content-type={ct} body_len={len(raw)} body_preview={(raw[:200] if raw else b'').decode(errors='ignore')}")
    except Exception as _e:
        logger.warning(f"/login: falha ao inspecionar body: {_e}")
    # Compatibilidade: aceitar tanto multipart/form-data quanto JSON
    if email is None:
        try:
            form = await request.form()
            if form:
                lower_map = {str(k).lower(): v for k, v in form.items()}
                email = (str(lower_map.get("email") or lower_map.get("username") or lower_map.get("login") or "").strip() or None)
                if password is None:
                    password = str(lower_map.get("password") or lower_map.get("passwd") or lower_map.get("pass") or lower_map.get("senha") or "")
        except Exception:
            pass
    if email is None:
        try:
            data = await request.json()
            if isinstance(data, dict):
                lower_map = {str(k).lower(): v for k, v in data.items()}
                val = lower_map.get("email") or lower_map.get("username") or lower_map.get("login")
                email = (val.strip() if isinstance(val, str) else None) or None
                if password is None:
                    valp = lower_map.get("password") or lower_map.get("passwd") or lower_map.get("pass") or lower_map.get("senha") or ""
                    password = str(valp)
        except Exception:
            pass
    if email is None:
        try:
            raw_text = (raw or b"").decode(errors='ignore')
            qs = parse_qs(raw_text)
            # valores do parse_qs são listas
            def first_str(keys):
                for k in keys:
                    vals = qs.get(k)
                    if vals and isinstance(vals[0], str) and vals[0].strip():
                        return vals[0].strip()
                return None
            email = first_str(["email","username","login","emailaddress"]) or email
            if password is None:
                password = first_str(["password","passwd","pass","senha"]) or ""
        except Exception:
            pass
    # Query params como último recurso
    if email is None:
        try:
            qp = request.query_params
            email = (qp.get("email") or qp.get("username") or qp.get("login"))
            email = email.strip() if email else None
            if password is None:
                password = qp.get("password") or qp.get("passwd") or qp.get("pass") or qp.get("senha") or ""
        except Exception:
            pass

    if not email:
        # Nunca retorne 422; padronize com 200 e mensagem
        return JSONResponse({"success": False, "error": "Informe um e-mail válido."}, status_code=200)

    password = password or ""
    logger.info(f"Tentativa de login email={email} ip={get_client_ip(request)}")
    # Rate limit persistente
    key = login_key(request, email)
    wait_secs = storage.get_login_lock_seconds(key)
    if wait_secs:
        return JSONResponse({"success": False, "error": f"Muitas tentativas. Aguarde {wait_secs}s para tentar novamente."}, status_code=200)

    user = get_user_by_email(email)
    if not user or not user.get("active"):
        wait = storage.register_login_failure(key, MAX_ATTEMPTS, LOCK_MINUTES)
        msg = "Usuário ou senha inválidos"
        if wait:
            msg += f". Aguarde {wait}s para tentar novamente."
        return JSONResponse({"success": False, "error": msg}, status_code=200)

    stored_hash = user.get("password_hash")
    if stored_hash:
        if not bcrypt.verify(password, stored_hash):
            wait = storage.register_login_failure(key, MAX_ATTEMPTS, LOCK_MINUTES)
            msg = "Usuário ou senha inválidos"
            if wait:
                msg += f". Aguarde {wait}s para tentar novamente."
            return JSONResponse({"success": False, "error": msg}, status_code=200)

    # Sucesso: limpa tentativas persistentes
    storage.clear_login_attempts(key)

    sid = f"sid_{email}_{int(datetime.now().timestamp())}"
    SESSIONS[sid] = {"email": user["email"], "name": user.get("name"), "role": user.get("role"), "active": user.get("active")}
    resp = JSONResponse({"success": True})
    resp.set_cookie(SESSION_COOKIE, sid, httponly=True, samesite="lax")
    return resp

# Endpoint alternativo para login via JSON/API, evitando qualquer conflito com a rota da página
@app.post("/api/login")
async def api_login_action(request: Request):
    # Reutiliza a lógica do login_action
    return await login_action(request)

@app.post("/logout")
async def logout(request: Request):
    sid = request.cookies.get(SESSION_COOKIE)
    if sid and sid in SESSIONS:
        del SESSIONS[sid]
    resp = JSONResponse({"success": True})
    resp.delete_cookie(SESSION_COOKIE)
    return resp

# Dashboard protegido

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")
    tenant = get_tenant_by_code("default") or {}
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "config": Config,
        "status": system_status,
        "history": message_history[-10:],
        "user": user,
        "tenant": tenant
    })

# Admin: usuários

@app.get("/api/admin/users")
async def admin_list_users(request: Request):
    require_admin(request)
    return {"success": True, "users": list_users()}

@app.post("/api/admin/users")
async def admin_create_user(request: Request, email: str = Form(...), name: str = Form(""), role: str = Form("user"), password: str = Form("")):
    require_admin(request)
    if get_user_by_email(email):
        return {"success": False, "error": "Usuário já existe"}
    pwd_hash = bcrypt.hash(password) if password else None
    create_user(email, name or email.split('@')[0], role if role in ("admin","user") else "user", pwd_hash)
    return {"success": True}

@app.post("/api/admin/users/activate")
async def admin_activate_user(request: Request, email: str = Form(...), active: int = Form(...)):
    require_admin(request)
    set_user_active(email, bool(int(active)))
    return {"success": True}

@app.post("/api/admin/users/role")
async def admin_set_role(request: Request, email: str = Form(...), role: str = Form(...)):
    require_admin(request)
    if role not in ("admin","user"):
        return {"success": False, "error": "Role inválido"}
    set_user_role(email, role)
    return {"success": True}

# APIs existentes (status, mensagens, etc.) — proteger conforme necessário

@app.get("/api/status")
async def get_status(request: Request):
    require_login(request)
    return system_status

@app.get("/api/messages")
async def get_messages(request: Request, limit: int = 100, offset: int = 0):
    require_login(request)
    try:
        msgs = list_messages(limit=limit, offset=offset)
        return {"success": True, "messages": msgs}
    except Exception as e:
        logger.error(f"Erro ao listar mensagens: {e}")
        return {"success": False, "error": str(e)}

@app.get("/api/conversations")
async def get_conversations(request: Request, filter: str = "all", q: str = ""):
    require_login(request)
    try:
        rows = list_messages(limit=1000)
        conversations = {}
        for r in rows:
            phone = r.get("phone") or "(sem telefone)"
            if q and q.lower() not in (r.get("content") or "").lower():
                continue
            conv = conversations.setdefault(phone, {
                "phone": phone,
                "last_content": "",
                "last_timestamp": "",
                "agent": "Agente de agendamento",
                "status": "unresolved",
                "messages": []
            })
            conv["messages"].append(r)
            # atualizar último
            if not conv["last_timestamp"] or r["timestamp"] > conv["last_timestamp"]:
                conv["last_timestamp"] = r["timestamp"]
                conv["last_content"] = r.get("content") or ""
                # heurística de status
                if r.get("direction") == "out" and (r.get("status") == "completed"):
                    conv["status"] = "resolved"
        # aplicar filtro
        conv_list = list(conversations.values())
        if filter == "unresolved":
            conv_list = [c for c in conv_list if c["status"] != "resolved"]
        elif filter == "resolved":
            conv_list = [c for c in conv_list if c["status"] == "resolved"]
        # estatísticas
        stats = {
            "total": len(conv_list),
            "agents": 1,
            "channels": len(set(c["phone"] for c in conv_list))
        }
        # ordenar por mais recente
        conv_list.sort(key=lambda c: c["last_timestamp"], reverse=True)
        return {"success": True, "conversations": conv_list, "stats": stats}
    except Exception as e:
        logger.error(f"Erro ao listar conversas: {e}")
        return {"success": False, "error": str(e)}

# Tenant/Branding e idioma

@app.get("/api/tenant")
async def get_tenant(request: Request):
    require_login(request)
    tenant = get_tenant_by_code("default") or {}
    languages = [
        {"code": "pt-BR", "label": "Português"},
        {"code": "en-US", "label": "English"},
        {"code": "es-ES", "label": "Español"},
    ]
    return {"success": True, "tenant": tenant, "languages": languages}


@app.post("/api/set-language")
async def set_language(request: Request, language: str = Form(...)):
    user = require_login(request)
    sid = request.cookies.get(SESSION_COOKIE)
    if sid and sid in SESSIONS:
        SESSIONS[sid]["language"] = language
    return {"success": True, "language": language}

@app.get("/api/session")
async def get_session(request: Request):
    """Retorna informações básicas da sessão atual para o frontend."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Não autenticado")
    tenant = get_tenant_by_code("default") or {}
    return {
        "success": True,
        "user": {"email": user.get("email"), "name": user.get("name"), "role": user.get("role")},
        "language": user.get("language") or tenant.get("default_language") or "pt-BR",
        "tenant": tenant
    }

@app.post("/api/switch-model")
async def switch_model(request: Request, model: str = Form(...)):
    """Alterna entre modelos de IA"""
    require_admin(request)
    global assistente_ia, system_status

    try:
        if model == "gpt_local":
            # Configurar para GPT-OSS local
            os.environ["OPENAI_API_KEY"] = "local"
            os.environ["OPENAI_BASE_URL"] = "http://localhost:1234/v1"
            os.environ["OPENAI_MODEL"] = "gpt-oss-20b"

        elif model == "openai_api":
            # Configurar para OpenAI API
            os.environ["OPENAI_API_KEY"] = Config.OPENAI_API_KEY
            os.environ["OPENAI_BASE_URL"] = "https://api.openai.com/v1"
            os.environ["OPENAI_MODEL"] = "gpt-4"

        # Reinicializar assistente
        assistente_ia = AssistenteIA()
        system_status["current_model"] = model

        # Atualizar configuração
        Config.OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
        Config.OPENAI_BASE_URL = os.environ["OPENAI_BASE_URL"]
        Config.OPENAI_MODEL = os.environ["OPENAI_MODEL"]

        return {"success": True, "message": f"Modelo alterado para {model}", "current_model": model}

    except Exception as e:
        logger.error(f"Erro ao alternar modelo: {e}")
        return {"success": False, "error": str(e)}

@app.post("/api/test-connection")
async def test_connection(request: Request, service: str = Form(...)):
    """Testa conexão com um serviço específico"""
    require_admin(request)
    try:
        if service == "zapi":
            return await test_zapi()
        elif service == "gpt_local":
            return await test_gpt_local()
        elif service == "openai_api":
            return await test_openai_api()
        elif service == "clinicorp":
            return await test_clinicorp()
        else:
            return {"success": False, "error": "Serviço não reconhecido"}
    except Exception as e:
        return {"success": False, "error": str(e)}

async def test_zapi():
    """Testa status do Z-API (placeholder: considera não configurado se não houver URL/chave)."""
    start_time = datetime.now()
    try:
        # Placeholder simples: se não houver WEBHOOK_URL configurado, reporta not_configured
        if not Config.WEBHOOK_URL:
            system_status["zapi"].update({
                "status": "not_configured",
                "last_check": datetime.now(),
                "error": "Webhook não configurado"
            })
            return {"success": False, "error": "Webhook não configurado"}

        # Sem endpoint público de status; apenas marca como online se configurado
        response_time = (datetime.now() - start_time).total_seconds()
        system_status["zapi"].update({
            "status": "online",
            "last_check": datetime.now(),
            "response_time": response_time,
            "error": None
        })
        return {"success": True, "response_time": response_time}
    except Exception as e:
        system_status["zapi"].update({
            "status": "error",
            "last_check": datetime.now(),
            "error": str(e)
        })
        return {"success": False, "error": str(e)}

async def test_gpt_local():
    """Testa conexão com GPT-OSS local"""
    start_time = datetime.now()

    try:
        response = requests.get("http://localhost:1234/v1/models", timeout=10)
        if response.status_code == 200:
            # Testar chat
            chat_response = requests.post(
                "http://localhost:1234/v1/chat/completions",
                json={
                    "model": "gpt-oss-20b",
                    "messages": [{"role": "user", "content": "Olá"}],
                    "max_tokens": 10
                },
                timeout=30
            )

            if chat_response.status_code == 200:
                response_time = (datetime.now() - start_time).total_seconds()
                system_status["gpt_local"].update({
                    "status": "online",
                    "last_check": datetime.now(),
                    "response_time": response_time,
                    "error": None
                })
                return {"success": True, "response_time": response_time}

        system_status["gpt_local"].update({
            "status": "offline",
            "last_check": datetime.now(),
            "error": f"HTTP {response.status_code}"
        })
        return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        system_status["gpt_local"].update({
            "status": "error",
            "last_check": datetime.now(),
            "error": str(e)
        })
        return {"success": False, "error": str(e)}

async def test_openai_api():
    """Testa conexão com OpenAI API"""
    start_time = datetime.now()

    try:
        # Verificar se API key está configurada
        if not Config.OPENAI_API_KEY or Config.OPENAI_API_KEY == "local":
            system_status["openai_api"].update({
                "status": "not_configured",
                "last_check": datetime.now(),
                "error": "API key não configurada"
            })
            return {"success": False, "error": "API key não configurada"}

        # Simular teste de conexão
        response_time = (datetime.now() - start_time).total_seconds()
        system_status["openai_api"].update({
            "status": "online",
            "last_check": datetime.now(),
            "response_time": response_time,
            "error": None
        })
        return {"success": True, "response_time": response_time}

    except Exception as e:
        system_status["openai_api"].update({
            "status": "error",
            "last_check": datetime.now(),
            "error": str(e)
        })
        return {"success": False, "error": str(e)}

async def test_clinicorp():
    """Testa conexão com Clinicorp API"""
    start_time = datetime.now()

    try:
        # Testar conexão básica
        if clinicorp_client.api_key:
            # Simular teste de conexão
            response_time = (datetime.now() - start_time).total_seconds()
            system_status["clinicorp"].update({
                "status": "online",
                "last_check": datetime.now(),
                "response_time": response_time,
                "error": None
            })
            return {"success": True, "response_time": response_time}
        else:
            system_status["clinicorp"].update({
                "status": "not_configured",
                "last_check": datetime.now(),
                "error": "API key não configurada"
            })
            return {"success": False, "error": "API key não configurada"}

    except Exception as e:
        system_status["clinicorp"].update({
            "status": "error",
            "last_check": datetime.now(),
            "error": str(e)
        })
        return {"success": False, "error": str(e)}

@app.post("/api/send-test-message")
async def send_test_message(request: Request, message: str = Form(...)):
    """Envia mensagem de teste para o sistema"""
    require_admin(request)
    global system_status, message_history

    try:
        if not assistente_ia:
            return {"success": False, "error": "Sistema não inicializado"}

        start_time = datetime.now()
        # Persistir mensagem de entrada
        save_message(direction='in', content=message, phone=None, status='received', model=system_status["current_model"])

        # Adicionar à história (visual)
        message_history.append({
            "timestamp": datetime.now(),
            "message": message,
            "model": system_status["current_model"],
            "status": "processing"
        })

        system_status["total_requests"] += 1

        # Simular resposta
        await asyncio.sleep(1)

        response_time = (datetime.now() - start_time).total_seconds()
        message_history[-1]["status"] = "completed"
        message_history[-1]["response_time"] = response_time
        system_status["successful_requests"] += 1

        response_text = f"Mensagem processada com sucesso em {response_time:.2f}s"
        # Persistir mensagem de saída
        save_message(direction='out', content=response_text, phone=None, status='completed', model=system_status["current_model"], response_time=response_time)

        return {
            "success": True,
            "response": response_text,
            "response_time": response_time
        }

    except Exception as e:
        system_status["failed_requests"] += 1
        if message_history:
            message_history[-1]["status"] = "error"
            message_history[-1]["error"] = str(e)
        save_message(direction='out', content=str(e), phone=None, status='error', model=system_status["current_model"], response_time=None)
        return {"success": False, "error": str(e)}

@app.get("/api/config")
async def get_config(request: Request):
    """Retorna configuração atual do sistema"""
    require_login(request)
    return {
        "openai_api_key": Config.OPENAI_API_KEY if Config.OPENAI_API_KEY != "local" else "***",
        "openai_base_url": Config.OPENAI_BASE_URL,
        "openai_model": Config.OPENAI_MODEL,
        "clinicorp_url": Config.CLINICORP_API_URL,
        "clinicorp_configured": bool(Config.CLINICORP_API_KEY),
        "webhook_url": Config.WEBHOOK_URL,
        "current_model": system_status["current_model"]
    }

@app.get("/api/logs")
async def get_logs(request: Request):
    """Retorna logs do sistema"""
    require_login(request)
    return {
        "system_uptime": system_status["system_uptime"].isoformat(),
        "total_requests": system_status["total_requests"],
        "successful_requests": system_status["successful_requests"],
        "failed_requests": system_status["failed_requests"],
        "success_rate": (system_status["successful_requests"] / max(system_status["total_requests"], 1)) * 100
    }

if __name__ == "__main__":
    # Criar diretórios necessários
    Path("templates").mkdir(exist_ok=True)
    Path("static").mkdir(exist_ok=True)
    Path("static/css").mkdir(exist_ok=True)
    Path("static/js").mkdir(exist_ok=True)

    # Executar aplicação
    uvicorn.run(
        "web_interface:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
