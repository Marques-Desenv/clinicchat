import { Sidebar } from '@/components/Sidebar'
import { Topbar } from '@/components/Topbar'
import { Tabs } from '@/components/Tabs'
import { SearchInput } from '@/components/SearchInput'
import { KpiTile } from '@/components/KpiTile'
import { ConversationCard } from '@/components/ConversationCard'
import { conversations, kpis } from '@/data/mock'

export default function ConversasPage() {
  return (
    <div className="min-h-screen">
      <Topbar />
      <Sidebar />

      <main className="lg:pl-[280px]">
        {/* Tabs */}
        <Tabs />

        {/* Search */}
        <div className="px-4 py-4">
          <SearchInput />
        </div>

        {/* Content: left list + center KPIs */}
        <section className="px-4 pb-10">
          <div className="grid grid-cols-1 xl:grid-cols-[420px_1fr] gap-6">
            <div className="space-y-3">
              {conversations.map((c) => (
                <ConversationCard key={c.id} c={c} />
              ))}
            </div>

            <div className="flex items-center justify-center">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-3xl">
                {kpis.map((k) => (
                  <KpiTile key={k.id} {...k} />
                ))}
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

