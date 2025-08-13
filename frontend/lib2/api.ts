import { useQuery } from '@tanstack/react-query';
import { useAuth } from '@/hooks/useAuth';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function fetchMessages(token: string) {
  const response = await fetch(`${API_URL}/messages`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!response.ok) {
    throw new Error('Network response was not ok');
  }
  return response.json();
}

export function useMessagesQuery() {
  const { token } = useAuth();
  return useQuery({
    queryKey: ['messages', token],
    queryFn: () => fetchMessages(token!),
    enabled: !!token,
  });
}
