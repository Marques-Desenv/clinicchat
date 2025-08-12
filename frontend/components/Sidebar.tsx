'use client'
import { cn } from '@/lib/utils'
import { MessageSquare, LayoutGrid, Users, BookOpen, BarChart2, Settings } from 'lucide-react'

export function Sidebar() {
  return (
    <aside className="hidden lg:flex lg:flex-col lg:fixed lg:inset-y-0 lg:w-[280px] border-r border-border bg-card">
      <div className="h-16 flex items-center px-5 border-b border-border">
        <span className="text-xl font-semibold">Chatvolt</span>
      </div>

      <nav className="flex-1 overflow-y-auto p-3 space-y-1">
        {[
          { label: 'Conversas', icon: MessageSquare, active: true },
          { label: 'FluxVolt CRM', icon: LayoutGrid },
          { label: 'Contatos', icon: Users },
          { label: 'Agentes', icon: Users },
          { label: 'Bases de conhecimento', icon: BookOpen },
          { label: 'Métricas', icon: BarChart2 },
          { label: 'Documentação', icon: BookOpen },
          { label: 'Configurações', icon: Settings }
        ].map((item, idx) => (
          <a
            key={idx}
            href="#"
            className={cn(
              'flex items-center gap-3 rounded-2xl px-3 py-2 text-sm hover:bg-primary/10',
              item.active ? 'bg-primary/10 font-semibold' : 'text-foreground'
            )}
          >
            <item.icon className="h-4 w-4" />
            <span>{item.label}</span>
          </a>
        ))}
      </nav>

      {/* Workspace + usage card */}
      <div className="p-3 border-t border-border space-y-3">
        <div className="rounded-xl border border-border p-3">
          <div className="text-sm font-medium mb-2">marques-desenvolv...</div>
          <div className="space-y-2 text-sm">
            <Row label="Créditos" value="3 / 200" />
            <Row label="MM palavras" value="0.00 / 0.02" />
            <Row label="Agentes" value="1 / 1" underline />
            <Row label="Bases conhecimento" value="1 / 1" underline />
          </div>
        </div>
        <button className="w-full rounded-2xl bg-green-600 text-white py-2 text-sm font-medium shadow-card">
          Fazer Upgrade
        </button>
        <div className="text-xs text-muted text-center">v3.0.91 • Status do Sistema</div>
      </div>
    </aside>
  )
}

function Row({ label, value, underline }: { label: string; value: string; underline?: boolean }) {
  return (
    <div className={cn('flex items-center justify-between', underline && 'border-b border-red-500/80 pb-1') }>
      <span className="text-muted">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  )
}

