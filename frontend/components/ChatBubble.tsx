'use client';

import { clsx } from 'clsx';

interface ChatBubbleProps {
  message: {
    content: string;
    direction: 'in' | 'out';
    timestamp: string;
  };
}

export function ChatBubble({ message }: ChatBubbleProps) {
  const isIncoming = message.direction === 'in';
  const bubbleClasses = clsx(
    'max-w-xs md:max-w-md lg:max-w-lg px-4 py-2 rounded-lg',
    {
      'bg-gray-200 dark:bg-gray-700 text-gray-900 dark:text-white self-start': isIncoming,
      'bg-indigo-500 text-white self-end': !isIncoming,
    }
  );

  const containerClasses = clsx('flex flex-col mb-4', {
    'items-start': isIncoming,
    'items-end': !isIncoming,
  });

  return (
    <div className={containerClasses}>
      <div className={bubbleClasses}>
        <p className="text-sm">{message.content}</p>
      </div>
      <span className="text-xs text-gray-500 dark:text-gray-400 mt-1">
        {new Date(message.timestamp).toLocaleTimeString()}
      </span>
    </div>
  );
}
