'use client';

import { useEffect, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import { useConversationStore } from '@/hooks/useConversationStore';
import { Sidebar } from '@/components/Sidebar';
import { Topbar } from '@/components/Topbar';
import { FilterBar } from '@/components/FilterBar';
import { useMessagesQuery } from '@/lib2/api';
import { ConversationCard } from '@/components/ConversationCard';
import { ChatBubble } from '@/components/ChatBubble';
import { useTranslations } from 'next-intl';

export default function ConversasPage() {
  const t = useTranslations('ConversationsPage');
  const { isAuthenticated, token } = useAuth();
  const router = useRouter();
  const { selectedConversationId, setSelectedConversationId, filter } = useConversationStore();

  const { data: messages, isLoading, error } = useMessagesQuery();

  const conversations = useMemo(() => {
    if (!messages) return [];
    const conversationsMap = new Map();
    messages.forEach((msg: any) => {
      if (!conversationsMap.has(msg.phone)) {
        conversationsMap.set(msg.phone, []);
      }
      conversationsMap.get(msg.phone).push(msg);
    });
    return Array.from(conversationsMap.entries()).map(([phone, messages]) => ({
      id: phone,
      name: phone,
      messages,
      lastMessage: messages[0].content,
      time: new Date(messages[0].timestamp).toLocaleTimeString(),
      avatar: `https://i.pravatar.cc/40?u=${phone}`
    }));
  }, [messages]);

  const filteredConversations = useMemo(() => {
    if (filter === 'all') {
      return conversations;
    }
    // TODO: Implement other filters
    return conversations;
  }, [conversations, filter]);

  const selectedConversation = useMemo(() => {
    return conversations.find(c => c.id === selectedConversationId);
  }, [conversations, selectedConversationId]);

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, router]);

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="min-h-screen">
      <Topbar />
      <Sidebar />

      <main className="lg:pl-[280px]">
        <FilterBar />
        <div className="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-4 h-[calc(100vh-120px)]">
          {/* Left Column: Conversation List */}
          <div className="col-span-1 overflow-y-auto border-r border-gray-200 dark:border-gray-700">
            {isLoading && <p className="p-4">{t('loading')}</p>}
            {error && <p className="p-4 text-red-500">{t('error')}</p>}
            {filteredConversations.map((c) => (
              <div key={c.id} onClick={() => setSelectedConversationId(c.id)}>
                <ConversationCard c={c} />
              </div>
            ))}
          </div>

          {/* Center Column: Chat */}
          <div className="col-span-2 xl:col-span-2 bg-gray-50 dark:bg-gray-900 flex flex-col">
            {selectedConversation ? (
              <div className="flex-1 overflow-y-auto p-4">
                {selectedConversation.messages.map((msg: any) => (
                  <ChatBubble key={msg.id} message={msg} />
                ))}
              </div>
            ) : (
              <div className="flex-1 flex items-center justify-center">
                <h2 className="text-xl font-bold">{t('selectConversation')}</h2>
              </div>
            )}
            {/* Message input */}
            <div className="p-4 border-t border-gray-200 dark:border-gray-700">
              <input
                type="text"
                placeholder={t('typeMessage')}
                className="w-full px-3 py-2 text-gray-900 bg-white border border-gray-300 rounded-md shadow-sm dark:bg-gray-800 dark:border-gray-600 dark:text-white dark:placeholder-gray-400 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>
          </div>

          {/* Right Column: Contact Details */}
          <div className="hidden xl:block col-span-1 overflow-y-auto border-l border-gray-200 dark:border-gray-700">
            {selectedConversation ? (
              <div className="p-4">
                <h2 className="text-xl font-bold">{t('contactDetails')}</h2>
                <p>{t('name')}: {selectedConversation.name}</p>
              </div>
            ) : (
              <div className="p-4">
                <h2 className="text-xl font-bold">{t('contactDetails')}</h2>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
