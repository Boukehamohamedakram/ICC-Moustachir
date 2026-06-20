import { create } from 'zustand';

interface DateRange {
  from: string; // YYYY-MM-DD
  to: string;   // YYYY-MM-DD
}

interface UiState {
  theme: 'dark' | 'light';
  sidebarCollapsed: boolean;
  dateRange: DateRange;
  toggleTheme: () => void;
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setDateRange: (range: DateRange) => void;
}

export const useUiStore = create<UiState>((set) => {
  // Load saved preferences
  const savedTheme = localStorage.getItem('theme') as 'dark' | 'light' | null;
  const initialTheme = savedTheme || 'dark';

  // Apply class on load
  if (initialTheme === 'dark') {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }

  // Calculate default dates (past 30 days)
  const today = new Date();
  const thirtyDaysAgo = new Date(today.getTime() - 30 * 24 * 60 * 60 * 1000);
  const formatDateString = (d: Date) => d.toISOString().split('T')[0];

  return {
    theme: initialTheme,
    sidebarCollapsed: false,
    dateRange: {
      from: formatDateString(thirtyDaysAgo),
      to: formatDateString(today),
    },
    toggleTheme: () =>
      set((state) => {
        const newTheme = state.theme === 'dark' ? 'light' : 'dark';
        localStorage.setItem('theme', newTheme);
        if (newTheme === 'dark') {
          document.documentElement.classList.add('dark');
        } else {
          document.documentElement.classList.remove('dark');
        }
        return { theme: newTheme };
      }),
    toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
    setSidebarCollapsed: (sidebarCollapsed) => set({ sidebarCollapsed }),
    setDateRange: (dateRange) => set({ dateRange }),
  };
});
