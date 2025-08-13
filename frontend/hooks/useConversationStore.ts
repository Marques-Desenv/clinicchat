import { create } from 'zustand';

interface ConversationState {
  selectedConversationId: string | null;
  setSelectedConversationId: (id: string | null) => void;
  filter: string;
  setFilter: (filter: string) => void;
}

export const useConversationStore = create<ConversationState>((set) => ({
  selectedConversationId: null,
  setSelectedConversationId: (id) => set({ selectedConversationId: id }),
  filter: 'all',
  setFilter: (filter) => set({ filter }),
}));
