const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Get headers helper
const getHeaders = (multipart = false) => {
  const token = localStorage.getItem('moustachir_token');
  const headers = {};
  if (!multipart) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

// Generic request wrapper
async function request(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const response = await fetch(url, options);
  
  if (!response.ok) {
    let errorMessage = 'Une erreur est survenue';
    try {
      const json = await response.json();
      errorMessage = json.detail?.msg || json.detail || errorMessage;
    } catch (e) {
      // Response might not be JSON
    }
    
    // Only auto-logout on 401 if we're NOT on the login page
    if (response.status === 401 && !endpoint.includes('/auth/login')) {
      localStorage.removeItem('moustachir_token');
      localStorage.removeItem('moustachir_user');
      window.location.reload();
    }
    
    throw new Error(errorMessage);
  }

  const json = await response.json();
  return json;
}

export const api = {
  // Auth
  login: async (email, password) => {
    // We can use OAuth2 form-data content type
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const res = await request('/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData.toString()
    });
    
    if (res.access_token) {
      localStorage.setItem('moustachir_token', res.access_token);
      localStorage.setItem('moustachir_user', JSON.stringify({
        email: res.email,
        role: res.role,
        full_name: res.full_name
      }));
    }
    return res;
  },

  logout: () => {
    localStorage.removeItem('moustachir_token');
    localStorage.removeItem('moustachir_user');
  },

  getMe: () => request('/auth/me', { headers: getHeaders() }),

  // KPIs
  getSummary: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/summary?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsByChannel: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/by-channel?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsByService: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/by-service?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsBySalesman: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/by-salesman?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsTimeline: (granularity = 'week', from, to) => {
    const params = new URLSearchParams();
    params.append('granularity', granularity);
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/timeline?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsQualification: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/qualification?${params.toString()}`, { headers: getHeaders() });
  },

  getLeadsMultichannel: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/leads/multichannel?${params.toString()}`, { headers: getHeaders() });
  },

  getWorkshopRegistrations: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/workshops/registrations?${params.toString()}`, { headers: getHeaders() });
  },

  getDataHealth: (from, to) => {
    const params = new URLSearchParams();
    if (from) params.append('from', from);
    if (to) params.append('to', to);
    return request(`/kpis/quality/data-health?${params.toString()}`, { headers: getHeaders() });
  },

  // Catalog: segments + KPI definitions (enforces the 4 segments)
  getKpiCatalog: () => request('/kpi/catalog', { headers: getHeaders() }),

  // Prospects
  getProspects: (page = 1, limit = 20, filters = {}) => {
    const params = new URLSearchParams();
    params.append('page', page);
    params.append('limit', limit);
    Object.keys(filters).forEach(k => {
      if (filters[k]) params.append(k, filters[k]);
    });
    return request(`/prospects?${params.toString()}`, { headers: getHeaders() });
  },

  getProspectDetail: (id) => request(`/prospects/${id}`, { headers: getHeaders() }),

  getProspectSources: (id) => request(`/prospects/${id}/sources`, { headers: getHeaders() }),

  // Ingestion logs
  getIngestionBatches: (page = 1, limit = 20) => {
    const params = new URLSearchParams();
    params.append('page', page);
    params.append('limit', limit);
    return request(`/ingest/batches?${params.toString()}`, { headers: getHeaders() });
  },

  getIngestionBatchDetail: (id) => request(`/ingest/batches/${id}`, { headers: getHeaders() }),

  uploadFile: async (file, sourceType = null) => {
    const token = localStorage.getItem('moustachir_token');
    const headers = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    if (sourceType) {
      formData.append('source_type', sourceType);
    }

    const url = `${BASE_URL}/ingest/upload`;
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: formData
    });
    
    const json = await response.json();
    if (!response.ok) {
      throw new Error(json.detail?.msg || json.detail || 'Une erreur est survenue');
    }
    return json;
  },

  // Admin Config
  getSalesmanMappings: () => request('/admin/salesman/mappings', { headers: getHeaders() }),
  
  updateSalesmanMappings: (mappings) => request('/admin/salesman/mappings', {
    method: 'PUT',
    headers: getHeaders(),
    body: JSON.stringify(mappings)
  }),

  refreshKPIs: () => request('/admin/refresh-kpis', {
    method: 'POST',
    headers: getHeaders()
  }),

  getServices: () => request('/admin/services', { headers: getHeaders() }),
  getSectors: () => request('/admin/sectors', { headers: getHeaders() })
};
