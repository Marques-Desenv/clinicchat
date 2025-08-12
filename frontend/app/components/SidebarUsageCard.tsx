export default function SidebarUsageCard() {
  return (
    <div className="mt-2 rounded-2xl border shadow-sm p-3 text-sm bg-white dark:bg-surface-dark2">
      <div className="flex items-center justify-between mb-1"><span>Créditos</span><span>3 / 200</span></div>
      <div className="flex items-center justify-between mb-1"><span>MM palavras</span><span>0.00 / 0.02</span></div>
      <div className="flex items-center justify-between mb-1"><span>Agentes</span><span>1/1</span></div>
      <div className="flex items-center justify-between"><span>Bases conhecimento</span><span>1/1</span></div>
      <button className="mt-2 w-full rounded-md bg-[#7C3AED] text-white py-2 text-sm">Fazer Upgrade</button>
    </div>
  )
}

