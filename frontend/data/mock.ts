import type { Conversation, Kpi } from '@/lib/types'

export const kpis: Kpi[] = [
  { id: 'total', value: 1, label: 'Total de Conversas', tone: 'primary' },
  { id: 'agents', value: 1, label: 'Agentes Distintos', tone: 'success' },
  { id: 'channels', value: 1, label: 'Canais Distintos', tone: 'warning' }
]

export const conversations: Conversation[] = [
  {
    id: 'conv-1',
    title: 'Gabriel Porto Marques',
    preview: 'O usuário deseja agendar uma consulta.',
    agentLabel: 'Agente de agendamento',
    ageLabel: 'há 4 dias',
    pinned: false
  }
]

