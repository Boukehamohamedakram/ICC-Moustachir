import { useQuery } from '@tanstack/react-query';
import api from '../lib/api';
import { useUiStore } from '../stores/uiStore';

export function useDashboard(dashboardType: string, extraParams?: Record<string, string>) {
  const { dateRange } = useUiStore();

  return useQuery({
    queryKey: ['dashboard', dashboardType, dateRange.from, dateRange.to, extraParams],
    queryFn: async () => {
      const params = new URLSearchParams({
        from: dateRange.from,
        to: dateRange.to,
        ...extraParams,
      });
      const response = await api.get(`/dashboard/${dashboardType}?${params.toString()}`);
      return response.data.data;
    },
    enabled: !!dashboardType,
  });
}
