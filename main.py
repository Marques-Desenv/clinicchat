from fastapi import FastAPI, HTTPException, Request, BackgroundTasks, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from models import MensagemEntrada, RespostaAssistente, TipoAcao, DadosAgendamento
from assistente_ia import AssistenteIA
from clinicorp_client import ClinicorpClient
from zapi_client import ZAPIClient
from config import Config
from storage import init_db, save_message, get_user_by_email, create_user
import auth

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicialização da aplicação
app = FastAPI(
    title=Config.APP_NAME,
    version=Config.APP_VERSION,
    description="Assistente virtual integrado ao WhatsApp para a clínica Macro Odontologia"
)

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instâncias globais
init_db()
assistente_ia = AssistenteIA()
clinicorp_client = ClinicorpClient()
zapi_client = ZAPIClient()

@app.get("/")
async def root():
    """Endpoint de saúde da aplicação"""
    return {
        "app": Config.APP_NAME,
        "version": Config.APP_VERSION,
        "status": "online",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Endpoint de verificação de saúde"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "assistente_ia": "online",
            "clinicorp_client": "online" if clinicorp_client.api_key else "offline"
        }
    }

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/register")
async def register_user(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(email=form_data.username)
    if user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    hashed_password = auth.get_password_hash(form_data.password)
    create_user(email=form_data.username, name=form_data.username, role="user", password_hash=hashed_password)

    return {"status": "success", "message": "User created successfully"}

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    email = auth.verify_token(token, credentials_exception)
    user = get_user_by_email(email)
    if user is None:
        raise credentials_exception
    return user


@app.post("/webhook/zapi")
async def webhook_zapi(request: Request, background_tasks: BackgroundTasks):
    """Webhook para receber mensagens do Z-API (WhatsApp)"""
    try:
        body = await request.json()
        logger.info(f"Webhook recebido: {body}")
        background_tasks.add_task(processar_mensagem_webhook, body)
        return {"status": "success", "message": "Mensagem recebida e processada"}
    except Exception as e:
        logger.error(f"Erro no webhook: {e}")
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.post("/processar-mensagem")
async def processar_mensagem(mensagem: MensagemEntrada, current_user: dict = Depends(get_current_user)):
    """Endpoint para processar mensagens diretamente"""
    try:
        logger.info(f"Processando mensagem: {mensagem.conteudo}")
        save_message(direction='in', content=mensagem.conteudo, phone=mensagem.telefone_remetente, status='received')

        resposta = await assistente_ia.processar_mensagem(mensagem)

        if resposta.acao:
            resultado_acao = await executar_acao(resposta.acao, resposta.dados)
            if resultado_acao:
                resposta.mensagem += f"\n\n{resultado_acao}"

        save_message(direction='out', content=resposta.mensagem, phone=mensagem.telefone_remetente, status='completed')
        return resposta

    except Exception as e:
        logger.error(f"Erro ao processar mensagem: {e}")
        save_message(direction='out', content=str(e), phone=mensagem.telefone_remetente, status='error')
        raise HTTPException(status_code=500, detail="Erro ao processar mensagem")

@app.post("/executar-acao")
async def executar_acao_endpoint(acao: TipoAcao, dados: DadosAgendamento, current_user: dict = Depends(get_current_user)):
    """Endpoint para executar ações específicas"""
    try:
        resultado = await executar_acao(acao, dados)
        return {"status": "success", "resultado": resultado}
    except Exception as e:
        logger.error(f"Erro ao executar ação: {e}")
        raise HTTPException(status_code=500, detail="Erro ao executar ação")

async def processar_mensagem_webhook(webhook_data: Dict[str, Any]):
    """Processa mensagem recebida via webhook em background"""
    try:
        mensagem = extrair_mensagem_webhook(webhook_data)
        if not mensagem:
            logger.warning("Não foi possível extrair mensagem do webhook")
            return

        save_message(direction='in', content=mensagem.conteudo, phone=mensagem.telefone_remetente, status='received')

        resposta = await assistente_ia.processar_mensagem(mensagem)

        if resposta.acao:
            resultado_acao = await executar_acao(resposta.acao, resposta.dados)
            if resultado_acao:
                resposta.mensagem += f"\n\n{resultado_acao}"

        await enviar_resposta_whatsapp(mensagem.telefone_remetente, resposta.mensagem)
        save_message(direction='out', content=resposta.mensagem, phone=mensagem.telefone_remetente, status='completed')

        logger.info(f"Mensagem processada com sucesso: {resposta.mensagem[:100]}...")

    except Exception as e:
        logger.error(f"Erro ao processar mensagem webhook: {e}")

def extrair_mensagem_webhook(webhook_data: Dict[str, Any]) -> Optional[MensagemEntrada]:
    """Extrai mensagem do formato do webhook do Z-API"""
    try:
        # Estrutura esperada do webhook do Z-API
        if "data" not in webhook_data:
            return None
        
        data = webhook_data["data"]
        
        # Extrai informações básicas
        telefone = data.get("from", "")
        conteudo = data.get("text", "")
        tipo_mensagem = data.get("type", "texto")
        timestamp = datetime.now()  # Z-API pode fornecer timestamp específico
        
        # Cria objeto de mensagem
        mensagem = MensagemEntrada(
            id_mensagem=data.get("id", ""),
            tipo=tipo_mensagem,
            conteudo=conteudo,
            telefone_remetente=telefone,
            timestamp=timestamp
        )
        
        return mensagem
        
    except Exception as e:
        logger.error(f"Erro ao extrair mensagem do webhook: {e}")
        return None

async def executar_acao(acao: TipoAcao, dados: Optional[DadosAgendamento]) -> Optional[str]:
    """Executa ação específica baseada no tipo"""
    try:
        if not dados:
            return "Dados insuficientes para executar a ação"
        
        if acao == TipoAcao.CRIAR_AGENDAMENTO:
            return await criar_agendamento(dados)
        
        elif acao == TipoAcao.CONSULTAR_AGENDAMENTO:
            return await consultar_agendamento(dados)
        
        elif acao == TipoAcao.REMARCAR_AGENDAMENTO:
            return await remarcar_agendamento(dados)
        
        elif acao == TipoAcao.CANCELAR_AGENDAMENTO:
            return await cancelar_agendamento(dados)
        
        elif acao == TipoAcao.CONSULTAR_HORARIOS:
            return await consultar_horarios(dados)
        
        elif acao == TipoAcao.CONSULTAR_PROFISSIONAIS:
            return await consultar_profissionais(dados)
        
        else:
            return "Ação não implementada"
            
    except Exception as e:
        logger.error(f"Erro ao executar ação {acao}: {e}")
        return f"Erro ao executar ação: {str(e)}"

async def criar_agendamento(dados: DadosAgendamento) -> str:
    """Cria novo agendamento"""
    try:
        resultado = await clinicorp_client.criar_agendamento(dados)
        
        if resultado:
            return f"✅ Agendamento criado com sucesso! ID: {resultado.get('id', 'N/A')}"
        else:
            return "❌ Não foi possível criar o agendamento. Por favor, tente novamente ou entre em contato com a clínica."
            
    except Exception as e:
        logger.error(f"Erro ao criar agendamento: {e}")
        return "❌ Erro técnico ao criar agendamento. Por favor, tente novamente."

async def consultar_agendamento(dados: DadosAgendamento) -> str:
    """Consulta agendamentos existentes"""
    try:
        if not dados.cpf:
            return "❌ CPF é necessário para consultar agendamentos."
        
        agendamentos = await clinicorp_client.consultar_agendamento(dados.cpf)
        
        if not agendamentos:
            return "📅 Nenhum agendamento encontrado para este CPF."
        
        # Formata a resposta
        resposta = "📅 Seus agendamentos:\n\n"
        for agendamento in agendamentos:
            data = agendamento.get("data", "")
            hora = agendamento.get("hora", "")
            especialidade = agendamento.get("especialidade", "")
            status = agendamento.get("status", "")
            
            resposta += f"📋 {data} às {hora} - {especialidade} ({status})\n"
        
        return resposta
        
    except Exception as e:
        logger.error(f"Erro ao consultar agendamento: {e}")
        return "❌ Erro técnico ao consultar agendamentos. Por favor, tente novamente."

async def remarcar_agendamento(dados: DadosAgendamento) -> str:
    """Remarca agendamento existente"""
    try:
        if not dados.cpf or not dados.data or not dados.hora:
            return "❌ CPF, nova data e hora são necessários para remarcar."
        
        # Primeiro consulta o agendamento existente
        agendamentos = await clinicorp_client.consultar_agendamento(dados.cpf)
        
        if not agendamentos:
            return "❌ Nenhum agendamento encontrado para remarcar."
        
        # Pega o primeiro agendamento (pode ser melhorado para seleção específica)
        agendamento = agendamentos[0]
        agendamento_id = agendamento.get("id")
        
        if not agendamento_id:
            return "❌ ID do agendamento não encontrado."
        
        resultado = await clinicorp_client.remarcar_agendamento(agendamento_id, dados.data, dados.hora)
        
        if resultado:
            return f"✅ Agendamento remarcado com sucesso para {dados.data} às {dados.hora}!"
        else:
            return "❌ Não foi possível remarcar o agendamento. Por favor, tente novamente."
            
    except Exception as e:
        logger.error(f"Erro ao remarcar agendamento: {e}")
        return "❌ Erro técnico ao remarcar agendamento. Por favor, tente novamente."

async def cancelar_agendamento(dados: DadosAgendamento) -> str:
    """Cancela agendamento existente"""
    try:
        if not dados.cpf:
            return "❌ CPF é necessário para cancelar agendamentos."
        
        # Primeiro consulta o agendamento existente
        agendamentos = await clinicorp_client.consultar_agendamento(dados.cpf)
        
        if not agendamentos:
            return "❌ Nenhum agendamento encontrado para cancelar."
        
        # Pega o primeiro agendamento (pode ser melhorado para seleção específica)
        agendamento = agendamentos[0]
        agendamento_id = agendamento.get("id")
        
        if not agendamento_id:
            return "❌ ID do agendamento não encontrado."
        
        resultado = await clinicorp_client.cancelar_agendamento(agendamento_id)
        
        if resultado:
            return "✅ Agendamento cancelado com sucesso!"
        else:
            return "❌ Não foi possível cancelar o agendamento. Por favor, tente novamente."
            
    except Exception as e:
        logger.error(f"Erro ao cancelar agendamento: {e}")
        return "❌ Erro técnico ao cancelar agendamento. Por favor, tente novamente."

async def consultar_horarios(dados: DadosAgendamento) -> str:
    """Consulta horários disponíveis"""
    try:
        if not dados.especialidade:
            return "❌ Especialidade é necessária para consultar horários."
        
        # Busca horários para a próxima semana
        from datetime import timedelta
        data_inicio = datetime.now().date()
        data_fim = data_inicio + timedelta(days=7)
        
        horarios = []
        data_atual = data_inicio
        
        while data_atual <= data_fim:
            horarios_dia = await clinicorp_client.verificar_horarios_disponiveis(
                data_atual, dados.especialidade
            )
            horarios.extend(horarios_dia)
            data_atual += timedelta(days=1)
        
        if not horarios:
            return f"❌ Nenhum horário disponível para {dados.especialidade} na próxima semana."
        
        # Formata a resposta
        resposta = f"🕐 Horários disponíveis para {dados.especialidade}:\n\n"
        
        # Agrupa por data
        horarios_por_data = {}
        for horario in horarios:
            if horario.disponivel:
                data_str = horario.data.strftime("%d/%m")
                if data_str not in horarios_por_data:
                    horarios_por_data[data_str] = []
                horarios_por_data[data_str].append(horario.hora.strftime("%H:%M"))
        
        for data_str, horas in horarios_por_data.items():
            resposta += f"📅 {data_str}: {', '.join(horas)}\n"
        
        return resposta
        
    except Exception as e:
        logger.error(f"Erro ao consultar horários: {e}")
        return "❌ Erro técnico ao consultar horários. Por favor, tente novamente."

async def consultar_profissionais(dados: DadosAgendamento) -> str:
    """Consulta profissionais disponíveis"""
    try:
        especialidade = dados.especialidade if dados.especialidade else None
        
        profissionais = await clinicorp_client.listar_profissionais(especialidade)
        
        if not profissionais:
            especialidade_msg = f" para {especialidade}" if especialidade else ""
            return f"❌ Nenhum profissional encontrado{especialidade_msg}."
        
        # Formata a resposta
        resposta = "👨‍⚕️ Profissionais disponíveis:\n\n"
        
        for profissional in profissionais:
            resposta += f"👨‍⚕️ {profissional.nome} - {profissional.especialidade}\n"
        
        return resposta
        
    except Exception as e:
        logger.error(f"Erro ao consultar profissionais: {e}")
        return "❌ Erro técnico ao consultar profissionais. Por favor, tente novamente."

async def enviar_resposta_whatsapp(telefone: str, mensagem: str):
    """Envia resposta de volta para o WhatsApp via Z-API"""
    try:
        logger.info(f"Enviando resposta para {telefone}: {mensagem[:100]}...")
        resultado = await zapi_client.enviar_mensagem(telefone, mensagem)
        if resultado:
            logger.info(f"Resposta enviada com sucesso via Z-API: {resultado}")
        else:
            logger.error(f"Falha ao enviar resposta via Z-API para {telefone}")
    except Exception as e:
        logger.error(f"Erro ao enviar resposta WhatsApp: {e}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
