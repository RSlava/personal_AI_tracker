import api from './client';

export interface Board {
  id: number;
  title: string;
  description: string;
  owner_id: number;
  created_at: string;
  updated_at: string;
}

export interface Column {
  id: number;
  board_id: number;
  title: string;
  position: number;
  created_at: string;
}

export interface Card {
  id: number;
  column_id: number;
  title: string;
  description: string;
  due_date: string | null;
  position: number;
  created_at: string;
  updated_at: string;
}

export interface UserOut {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

export interface TokenOut {
  access_token: string;
  token_type: string;
}

export const authApi = {
  register: (data: { username: string; email: string; password: string }) =>
    api.post<UserOut>('/auth/register', data),
  login: (data: { username: string; password: string }) =>
    api.post<TokenOut>('/auth/login', data),
  me: () => api.get<UserOut>('/auth/me'),
};

export const boardsApi = {
  list: () => api.get<Board[]>('/boards'),
  get: (id: number) => api.get<Board>(`/boards/${id}`),
  create: (data: { title: string }) => api.post<Board>('/boards', data),
  update: (id: number, data: { title?: string }) => api.patch<Board>(`/boards/${id}`, data),
  delete: (id: number) => api.delete(`/boards/${id}`),
};

export const columnsApi = {
  list: (boardId: number) => api.get<Column[]>(`/boards/${boardId}/columns`),
  create: (boardId: number, data: { title: string; position?: number }) =>
    api.post<Column>(`/boards/${boardId}/columns`, data),
  update: (boardId: number, columnId: number, data: { title?: string; position?: number }) =>
    api.patch<Column>(`/boards/${boardId}/columns/${columnId}`, data),
  delete: (boardId: number, columnId: number) =>
    api.delete(`/boards/${boardId}/columns/${columnId}`),
};

export const cardsApi = {
  list: (boardId: number, columnId: number) =>
    api.get<Card[]>(`/boards/${boardId}/columns/${columnId}/cards`),
  create: (boardId: number, columnId: number, data: { title: string; description?: string; position?: number }) =>
    api.post<Card>(`/boards/${boardId}/columns/${columnId}/cards`, data),
  update: (boardId: number, columnId: number, cardId: number, data: { title?: string; description?: string; position?: number; column_id?: number }) =>
    api.patch<Card>(`/boards/${boardId}/columns/${columnId}/cards/${cardId}`, data),
  delete: (boardId: number, columnId: number, cardId: number) =>
    api.delete(`/boards/${boardId}/columns/${columnId}/cards/${cardId}`),
};

export interface AIActionOut {
  action_type: string;
  description: string;
  result: string;
}

export const aiApi = {
  suggest: (boardId: number, data: { prompt: string; api_base: string; api_key: string; model: string }) =>
    api.post<{ reply: string; actions: AIActionOut[] }>(`/boards/${boardId}/ai/suggest`, data),
};
