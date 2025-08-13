'use client';

import { useTranslations } from 'next-intl';
import { useConversationStore } from '@/hooks/useConversationStore';
import { clsx } from 'clsx';

export function FilterBar() {
  const t = useTranslations('FilterBar');
  const { filter, setFilter } = useConversationStore();
  const filters = ['all', 'unread', 'unsolved', 'requestedHuman', 'solved'];

  return (
    <div className="px-4 py-2 bg-white border-b border-gray-200 dark:bg-gray-800 dark:border-gray-700">
      <div className="flex space-x-2">
        {filters.map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={clsx(
              'px-3 py-1 text-sm font-medium rounded-full',
              {
                'bg-indigo-600 text-white': filter === f,
                'text-gray-700 bg-gray-100 dark:text-gray-300 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600': filter !== f,
              }
            )}
          >
            {t(f)}
          </button>
        ))}
      </div>
    </div>
  );
}
