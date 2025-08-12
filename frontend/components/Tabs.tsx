'use client'
import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { cn } from '@/lib/utils'

const TAB_KEYS = [
  { key: 'nao-resolvidas', label: 'Não Resolvidas' },
  { key: 'nao-lidas', label: 'Não Lidas' },
  { key: 'humano-solicitado', label: 'Humano Solicitado' },
  { key: 'resolvidas', label: 'Resolvidas' },
  { key: 'todas', label: 'Todas conversas' }
] as const

export function Tabs() {
  const sp = useSearchParams()
  const router = useRouter()
  const pathname = usePathname()
  const active = sp.get('tab') ?? 'nao-resolvidas'

  const select = (key: string) => {
    const q = new URLSearchParams(sp.toString())
    q.set('tab', key)
    router.push(`${pathname}?${q.toString()}`)
  }

  return (
    <div className="border-b border-border">
      <div className="flex items-center gap-6 h-12 px-4">
        {TAB_KEYS.map(t => (
          <button
            key={t.key}
            onClick={() => select(t.key)}
            className={cn(
              'relative h-full text-sm font-medium text-muted hover:text-foreground',
              active === t.key && 'text-foreground'
            )}
          >
            {t.label}
            <span
              className={cn(
                'absolute bottom-0 left-0 right-0 h-0.5 bg-primary scale-x-0 transition-transform',
                active === t.key && 'scale-x-100'
              )}
            />
          </button>
        ))}
      </div>
    </div>
  )
}

