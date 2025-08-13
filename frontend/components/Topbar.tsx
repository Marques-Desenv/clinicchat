'use client';

import { Filter, MoreVertical, Sun, Moon } from 'lucide-react';
import { useTheme } from 'next-themes';

export function Topbar() {
  const { theme, setTheme } = useTheme();

  return (
    <header className="sticky top-0 z-30 h-16 border-b border-border bg-background/80 backdrop-blur">
      <div className="h-full flex items-center px-4 lg:pl-[300px] lg:pr-6">
        <div className="flex items-center gap-2 text-sm text-muted">
          <span className="font-medium text-foreground">Conversas</span>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-border"
          >
            {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
          <button className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-border">
            <Filter className="h-4 w-4" />
          </button>
          <button className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-border">
            <MoreVertical className="h-4 w-4" />
          </button>
        </div>
      </div>
    </header>
  );
}
