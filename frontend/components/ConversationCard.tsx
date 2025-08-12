'use client'
import type { Conversation } from '@/lib/types'
import { MessageSquare, MoreHorizontal, Pin } from 'lucide-react'

export function ConversationCard({ c }: { c: Conversation }) {
  return (
    <button className="w-full text-left rounded-2xl border border-border bg-card p-4 shadow-card hover:shadow-md transition-shadow">
      <div className="flex items-start gap-3">
        <div className="rounded-xl border border-border p-2"><MessageSquare className="h-4 w-4" /></div>
        <div className="flex-1">
          <div className="flex items-center justify-between">
            <div className="text-sm font-semibold">{c.title}</div>
            <div className="flex items-center gap-1 text-muted">
              {c.pinned && <Pin className="h-4 w-4" />}
              <MoreHorizontal className="h-4 w-4" />
            </div>
          </div>
          <div className="text-sm mt-1 text-muted">{c.preview}</div>
          <div className="text-xs mt-2 text-muted">{c.agentLabel} • {c.ageLabel}</div>
        </div>
      </div>
    </button>
  )
}

