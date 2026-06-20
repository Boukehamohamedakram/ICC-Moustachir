import { create } from 'zustand';

interface UserProfile {
  id: string;
  email: string;
  name: string;
  role: 'admin' | 'manager' | 'analyst' | 'salesman' | 'viewer';
  departmentId: string | null;
}

interface AuthState {
  token: string | null;
  user: UserProfile | null;
  isAuthenticated: boolean;
  login: (token: string, user: UserProfile) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => {
  // Try to load initial state from localStorage
  const savedToken = localStorage.getItem('token');
  let savedUser: UserProfile | null = null;
  try {
    const raw = localStorage.getItem('user');
    if (raw) savedUser = JSON.parse(raw);
  } catch (e) {
    savedUser = null;
  }

  return {
    token: savedToken,
    user: savedUser,
    isAuthenticated: !!savedToken,
    login: (token, user) => {
      localStorage.setItem('token', token);
      localStorage.setItem('user', JSON.stringify(user));
      set({ token, user, isAuthenticated: true });
    },
    logout: () => {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      set({ token: null, user: null, isAuthenticated: false });
    },
  };
});
