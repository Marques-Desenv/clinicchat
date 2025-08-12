'use client'
import { useEffect, useMemo, useState } from 'react'
import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { Search } from 'lucide-react'

export function SearchInput() {
  const sp = useSearchParams()
  const router = useRouter()
  const pathname = usePathname()
  const [value, setValue] = useState(sp.get('q') ?? '')

  useEffect(() => setValue(sp.get('q') ?? ''), [sp])

  const commit = useMemo(
    () => {
      let handler: any
      return (next: string) => {
        clearTimeout(handler)
        handler = setTimeout(() => {
          const q = new URLSearchParams(sp.toString())
          if (next) q.set('q', next); else q.delete('q')
          router.push(`${pathname}?${q.toString()}`)
        }, 300)
      }
    },
    [pathname, router, sp]
  )

  return (
    <div className="relative">
      <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted" />
      <input
        value={value}
        onChange={(e) => { setValue(e.target.value); commit(e.target.value); }}
        placeholder="Filtro de Texto"
        className="w-full rounded-2xl border border-border bg-card pl-10 pr-3 py-2 text-sm outline-none focus:ring-2 focus:ring-primary"
      />
    </div>
  )
}

