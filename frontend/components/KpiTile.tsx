import { cn } from '@/lib/utils'
import type { Kpi } from '@/lib/types'
import { MessageSquare, Users, Share2 } from 'lucide-react'

const icons = {
  total: MessageSquare,
  agents: Users,
  channels: Share2
} as const

export function KpiTile({ id, value, label, tone }: Kpi) {
  const Icon = icons[id]
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center rounded-2xl border bg-card px-8 py-6 shadow-card',
        tone === 'primary' && 'border-primary',
        tone === 'success' && 'border-success',
        tone === 'warning' && 'border-warning'
      )}
    >
      <Icon className="h-6 w-6 mb-2" />
      <div className="text-3xl font-bold leading-none">{value}</div>
      <div className="mt-1 text-xs font-medium tracking-wide text-muted uppercase text-center">
        {label}
      </div>
    </div>
  )
}

