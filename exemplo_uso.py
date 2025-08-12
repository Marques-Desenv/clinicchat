#!/usr/bin/env python3
"""
Exemplo de uso do Assistente Virtual Macro Odontologia
"""

import asyncio
import json
from datetime import datetime
from models import MensagemEntrada, TipoMensagem, DadosPaciente
from assistente_ia import AssistenteIA
from clinicorp_client import ClinicorpClient

async def exemplo_agendamento():
    """Exemplo de agendamento de consulta"""
    print("🦷 Exemplo: Agendamento de Consulta")
    print("=" * 50)
    
    # Cria instância do assistente
    assistente = AssistenteIA()
    
    # Simula mensagem do paciente
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_001",
        tipo=TipoMensagem.TEXTO,
        conteudo="Quero marcar uma consulta de ortodontia para amanhã às 14h",
        telefone_remetente="5511999999999",
        timestamp=datetime.now()
    )
    
    print(f"📱 Mensagem recebida: {mensagem.conteudo}")
    print(f"📞 De: {mensagem.telefone_remetente}")
    print()
    
    # Processa a mensagem
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()
    
    if resposta.acao:
        print(f"🔧 Ação identificada: {resposta.acao}")
        if resposta.dados:
            print("📋 Dados extraídos:")
            dados = resposta.dados
            if dados.especialidade:
                print(f"   - Especialidade: {dados.especialidade}")
            if dados.data:
                print(f"   - Data: {dados.data}")
            if dados.hora:
                print(f"   - Hora: {dados.hora}")
    
    print()

async def exemplo_consulta():
    """Exemplo de consulta de agendamento"""
    print("🔍 Exemplo: Consulta de Agendamento")
    print("=" * 50)
    
    assistente = AssistenteIA()
    
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_002",
        tipo=TipoMensagem.TEXTO,
        conteudo="Quero verificar meu agendamento de amanhã",
        telefone_remetente="5511999999999",
        timestamp=datetime.now(),
        dados_paciente=DadosPaciente(
            nome="João da Silva",
            cpf="12345678900"
        )
    )
    
    print(f"📱 Mensagem recebida: {mensagem.conteudo}")
    print(f"👤 Paciente: {mensagem.dados_paciente.nome} (CPF: {mensagem.dados_paciente.cpf})")
    print()
    
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()
    
    if resposta.acao:
        print(f"🔧 Ação identificada: {resposta.acao}")

async def exemplo_informacao():
    """Exemplo de solicitação de informação"""
    print("ℹ️ Exemplo: Solicitação de Informação")
    print("=" * 50)
    
    assistente = AssistenteIA()
    
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_003",
        tipo=TipoMensagem.TEXTO,
        conteudo="Qual o horário de funcionamento da clínica?",
        telefone_remetente="5511888888888",
        timestamp=datetime.now()
    )
    
    print(f"📱 Mensagem recebida: {mensagem.conteudo}")
    print()
    
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()
    
    if resposta.acao:
        print(f"🔧 Ação identificada: {resposta.acao}")

async def exemplo_remarcacao():
    """Exemplo de remarcação de consulta"""
    print("🔄 Exemplo: Remarcação de Consulta")
    print("=" * 50)
    
    assistente = AssistenteIA()
    
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_004",
        tipo=TipoMensagem.TEXTO,
        conteudo="Preciso remarcar minha consulta de amanhã para a próxima segunda às 10h",
        telefone_remetente="5511777777777",
        timestamp=datetime.now(),
        dados_paciente=DadosPaciente(
            nome="Maria Santos",
            cpf="98765432100"
        )
    )
    
    print(f"📱 Mensagem recebida: {mensagem.conteudo}")
    print(f"👤 Paciente: {mensagem.dados_paciente.nome}")
    print()
    
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()
    
    if resposta.acao:
        print(f"🔧 Ação identificada: {resposta.acao}")
        if resposta.dados:
            print("📋 Dados para remarcação:")
            dados = resposta.dados
            if dados.data:
                print(f"   - Nova data: {dados.data}")
            if dados.hora:
                print(f"   - Nova hora: {dados.hora}")

async def exemplo_audio_transcrito():
    """Exemplo de mensagem de áudio transcrita"""
    print("🎵 Exemplo: Áudio Transcrito")
    print("=" * 50)
    
    assistente = AssistenteIA()
    
    # Simula áudio transcrito pelo sistema Python
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_005",
        tipo=TipoMensagem.AUDIO,
        conteudo="Oi, gostaria de saber se vocês atendem pelo meu convênio Unimed",
        telefone_remetente="5511666666666",
        timestamp=datetime.now()
    )
    
    print(f"🎵 Áudio transcrito: {mensagem.conteudo}")
    print(f"📞 De: {mensagem.telefone_remetente}")
    print()
    
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()

async def exemplo_imagem_ocr():
    """Exemplo de imagem com texto extraído via OCR"""
    print("🖼️ Exemplo: Imagem com OCR")
    print("=" * 50)
    
    assistente = AssistenteIA()
    
    # Simula imagem processada pelo sistema Python
    mensagem = MensagemEntrada(
        id_mensagem="exemplo_006",
        tipo=TipoMensagem.IMAGEM,
        conteudo="Recebi um documento que diz: Consulta marcada para 20/01 às 15h com Dr. Pedro",
        telefone_remetente="5511555555555",
        timestamp=datetime.now()
    )
    
    print(f"🖼️ Texto extraído da imagem: {mensagem.conteudo}")
    print(f"📞 De: {mensagem.telefone_remetente}")
    print()
    
    print("🤖 Processando com IA...")
    resposta = assistente.processar_mensagem(mensagem)
    
    print("💬 Resposta do assistente:")
    print(f"   {resposta.mensagem}")
    print()
    
    if resposta.dados:
        print("📋 Dados extraídos da imagem:")
        dados = resposta.dados
        if dados.data:
            print(f"   - Data: {dados.data}")
        if dados.hora:
            print(f"   - Hora: {dados.hora}")

async def exemplo_clinicorp_integration():
    """Exemplo de integração com Clinicorp"""
    print("🔗 Exemplo: Integração Clinicorp")
    print("=" * 50)
    
    client = ClinicorpClient()
    
    # Verifica se a API está configurada
    if not client.api_key:
        print("⚠️ API Clinicorp não configurada")
        print("   Configure CLINICORP_API_KEY no arquivo .env")
        return
    
    print("🔍 Buscando informações da clínica...")
    
    try:
        info_clinica = client.obter_informacoes_clinica()
        if info_clinica:
            print("✅ Informações da clínica obtidas com sucesso")
            print(f"   Nome: {info_clinica.get('nome', 'N/A')}")
            print(f"   Endereço: {info_clinica.get('endereco', 'N/A')}")
        else:
            print("❌ Não foi possível obter informações da clínica")
    except Exception as e:
        print(f"❌ Erro na integração: {e}")
    
    print()

async def main():
    """Função principal que executa todos os exemplos"""
    print("🚀 Assistente Virtual Macro Odontologia - Exemplos de Uso")
    print("=" * 70)
    print()
    
    # Executa todos os exemplos
    await exemplo_agendamento()
    await exemplo_consulta()
    await exemplo_informacao()
    await exemplo_remarcacao()
    await exemplo_audio_transcrito()
    await exemplo_imagem_ocr()
    await exemplo_clinicorp_integration()
    
    print("✨ Todos os exemplos foram executados!")
    print()
    print("💡 Para testar o sistema completo:")
    print("   1. Configure as variáveis de ambiente no arquivo .env")
    print("   2. Execute: python main.py")
    print("   3. Acesse: http://localhost:8000")
    print("   4. Use os endpoints para testar as funcionalidades")

if __name__ == "__main__":
    # Executa os exemplos
    asyncio.run(main())
