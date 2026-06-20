import React, { useState, useEffect } from 'react';
import {
  Users,
  BarChart3,
  HelpCircle,
  Lock,
  Calendar,
  RefreshCw,
  FileText,
  CheckCircle,
  AlertCircle,
  ShieldAlert,
  Sparkles,
  Filter,
  Database,
  Play,
  CheckSquare,
  Plus,
  ArrowRight,
  DollarSign,
  Clock
} from 'lucide-react';
import { api } from './utils/api';
import Sidebar from './components/Sidebar';
import MetricCard from './components/MetricCard';
// ExecutiveSummary removed: top KPI panel hidden per request
import DataWarehouseHealth from './components/DataWarehouseHealth';
import { 
  TimelineChart, ServicePieChart, ServiceChannelMatrix, 
  SalesmanPerformanceChart, EventStageQualificationChart, WorkshopRegistrationsChart 
} from './components/Charts';
import FileUploader from './components/FileUploader';
import './styles/index.css';
import './styles/dashboard.css';

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('moustachir_token'));
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('moustachir_user')));
  const [currentPage, setCurrentPage] = useState('dashboard');
  
  // Date Filters
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [granularity, setGranularity] = useState("week");
  const [autoRefresh, setAutoRefresh] = useState(true);

  // Loading & Data States
  const [loading, setLoading] = useState(false);
  const [summaryData, setSummaryData] = useState(null);
  const [channelData, setChannelData] = useState([]);
  const [serviceData, setServiceData] = useState([]);
  const [salesmanData, setSalesmanData] = useState([]);
  const [timelineData, setTimelineData] = useState([]);
  const [qualificationData, setQualificationData] = useState([]);
  const [multichannelData, setMultichannelData] = useState(null);
  const [workshopData, setWorkshopData] = useState([]);
  const [healthData, setHealthData] = useState([]);

  // Login inputs
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [loginError, setLoginError] = useState('');

  // Prospects View states
  const [prospects, setProspects] = useState([]);
  const [prospectsTotal, setProspectsTotal] = useState(0);
  const [prospectsPage, setProspectsPage] = useState(1);
  const [prospectFilters, setProspectFilters] = useState({ source: '', service: '', salesman: '', stage: '' });
  const [selectedProspect, setSelectedProspect] = useState(null);
  const [selectedProspectSources, setSelectedProspectSources] = useState([]);
  
  // Ingest logs
  const [batches, setBatches] = useState([]);
  const [batchesTotal, setBatchesTotal] = useState(0);
  const [batchesPage, setBatchesPage] = useState(1);

  // Admin mappings
  const [mappings, setMappings] = useState([]);
  const [newRawName, setNewRawName] = useState("");
  const [newNormName, setNewNormName] = useState("");
  const [adminSuccess, setAdminSuccess] = useState("");
  const [adminError, setAdminError] = useState("");
  const [refreshingKpis, setRefreshingKpis] = useState(false);

  // Check login on startup
  useEffect(() => {
    if (token) {
      api.getMe()
        .then(u => {
          setUser(u);
          localStorage.setItem('moustachir_user', JSON.stringify(u));
        })
        .catch(() => {
          // Stale or invalid token — silently clear it without showing error
          api.logout();
          setToken(null);
          setUser(null);
        });
    }
  }, [token]);

  // Load KPI analytics
  const fetchKPIs = async () => {
    if (!token) return;
    setLoading(true);
    try {
      const [
        sum, chan, serv, sales, time, qual, multi, work, health
      ] = await Promise.all([
        api.getSummary(fromDate, toDate),
        api.getLeadsByChannel(fromDate, toDate),
        api.getLeadsByService(fromDate, toDate),
        api.getLeadsBySalesman(fromDate, toDate),
        api.getLeadsTimeline(granularity, fromDate, toDate),
        api.getLeadsQualification(fromDate, toDate),
        api.getLeadsMultichannel(fromDate, toDate),
        api.getWorkshopRegistrations(fromDate, toDate),
        api.getDataHealth(fromDate, toDate)
      ]);

      setSummaryData(sum.data);
      setChannelData(chan.data);
      setServiceData(serv.data);
      setSalesmanData(sales.data);
      setTimelineData(time.data);
      setQualificationData(qual.data);
      setMultichannelData(multi.data);
      setWorkshopData(work.data);
      setHealthData(health.data);
    } catch (err) {
      console.error("Error fetching analytics", err);
    } finally {
      setLoading(false);
    }
  };

  // Load KPI catalog (enforced 4 segments)
  const [kpiCatalog, setKpiCatalog] = useState(null);
  useEffect(() => {
    const loadCatalog = async () => {
      try {
        const res = await api.getKpiCatalog();
        setKpiCatalog(res.data || res);
      } catch (err) {
        console.warn('KPI catalog not available', err.message || err);
      }
    };
    loadCatalog();
  }, []);

  // Auto-refresh hook
  useEffect(() => {
    fetchKPIs();
    if (!autoRefresh) return;
    const interval = setInterval(fetchKPIs, 5 * 60 * 1000); // 5 minutes
    return () => clearInterval(interval);
  }, [fromDate, toDate, granularity, token, autoRefresh]);

  // Load Prospects
  const fetchProspects = async () => {
    if (currentPage !== 'prospects') return;
    try {
      const res = await api.getProspects(prospectsPage, 10, prospectFilters);
      setProspects(res.data);
      setProspectsTotal(res.meta.total);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchProspects();
  }, [currentPage, prospectsPage, prospectFilters]);

  // Load Ingestion Logs
  const fetchBatches = async () => {
    if (currentPage !== 'ingest') return;
    try {
      const res = await api.getIngestionBatches(batchesPage, 10);
      setBatches(res.data);
      setBatchesTotal(res.meta.total);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchBatches();
  }, [currentPage, batchesPage]);

  // Load Admin config mappings
  const fetchMappings = async () => {
    if (currentPage !== 'settings') return;
    try {
      const res = await api.getSalesmanMappings();
      setMappings(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchMappings();
  }, [currentPage]);

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setLoginError('');
    try {
      const res = await api.login(loginEmail, loginPassword);
      setToken(res.access_token);
      setUser({ email: res.email, role: res.role, full_name: res.full_name });
      setCurrentPage('dashboard');
    } catch (err) {
      setLoginError(err.message || 'Identifiants invalides');
    }
  };

  const handleLogout = () => {
    api.logout();
    setToken(null);
    setUser(null);
  };

  const handleInspectProspect = async (p) => {
    setSelectedProspect(p);
    try {
      const res = await api.getProspectSources(p.prospect_id);
      setSelectedProspectSources(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleAddMapping = async (e) => {
    e.preventDefault();
    if (!newRawName || !newNormName) return;
    setAdminError("");
    setAdminSuccess("");
    try {
      // Append mapping rule
      const updated = [...mappings.map(m => ({ raw_name: m.raw_name, normalized_name: m.normalized_name })), { raw_name: newRawName, normalized_name: newNormName }];
      const res = await api.updateSalesmanMappings(updated);
      setMappings(res.data);
      setNewRawName("");
      setNewNormName("");
      setAdminSuccess("Mappage enregistré avec succès !");
    } catch (err) {
      setAdminError(err.message);
    }
  };

  const triggerKpisRefresh = async () => {
    setRefreshingKpis(true);
    setAdminError("");
    setAdminSuccess("");
    try {
      await api.refreshKPIs();
      setAdminSuccess("Les données agrégées ont été recalculées en base avec succès !");
      fetchKPIs();
    } catch (err) {
      setAdminError(err.message);
    } finally {
      setRefreshingKpis(false);
    }
  };

  // Helper: check if any source has not been updated in >7 days
  const checkHealthAlerts = () => {
    const alerts = [];
    healthData.forEach(source => {
      const lastIng = new Date(source.last_ingestion);
      const diffTime = Math.abs(new Date() - lastIng);
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      if (diffDays > 7) {
        let frName = source.source_type;
        if (source.source_type === 'marketing_campaign') frName = 'Campagnes Marketing';
        if (source.source_type === 'event') frName = 'Salon (Prospection Événementielle)';
        if (source.source_type === 'outbound') frName = 'CRM Outbound';
        if (source.source_type === 'website') frName = 'Inscriptions Site Web';
        
        alerts.push(`Attention : la source ${frName} n'a pas été mise à jour depuis ${diffDays} jours.`);
      }
    });
    return alerts;
  };

  if (!token) {
    return (
      <div className="login-container">
        <div className="login-card glass glow-hover">
          <div className="login-header">
            <div className="login-logo" style={{ color: 'var(--accent)' }}>
              📊 Moustachir Analytics
            </div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
              Connectez-vous pour accéder au DWH décisionnel de Moustachir
            </p>
          </div>
          
          {loginError && (
            <div className="alert-banner alert-banner-danger" style={{ padding: '0.75rem' }}>
              <AlertCircle size={16} />
              <span style={{ fontSize: '0.8rem' }}>{loginError}</span>
            </div>
          )}

          <form onSubmit={handleLoginSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="form-group">
              <label>Adresse e-mail</label>
              <input 
                type="email" 
                className="form-control" 
                placeholder="admin@moustachir.dz" 
                value={loginEmail}
                onChange={e => setLoginEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>Mot de passe</label>
              <input 
                type="password" 
                className="form-control" 
                placeholder="••••••••••••" 
                value={loginPassword}
                onChange={e => setLoginPassword(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="btn-primary" style={{ justifyContent: 'center', padding: '0.8rem' }}>
              Se connecter
            </button>
          </form>

          <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '1rem', fontSize: '0.75rem', color: 'var(--text-muted)', textAlign: 'center' }}>
            Identifiants démo : <span style={{ color: 'var(--accent)' }}>admin@moustachir.dz</span> / <span style={{ color: 'var(--accent)' }}>admin_password_2026</span>
          </div>
        </div>
      </div>
    );
  }

  const healthAlerts = checkHealthAlerts();

  return (
    <div className="app-container">
      <Sidebar 
        currentPage={currentPage} 
        setCurrentPage={setCurrentPage} 
        user={user} 
        onLogout={handleLogout}
      />
      
      <main className="main-content">
        {/* Top Header Row */}
        <div className="dashboard-header">
          <div className="dashboard-title">
            <h1>{currentPage === 'dashboard' ? 'Tableau de bord décisionnel' : 
                 currentPage === 'prospects' ? 'Explorateur de prospects' : 
                 currentPage === 'ingest' ? 'Importation de leads' : 'Configurations système'}</h1>
            <p>Moustachir Consulting CRM & DWH Module</p>
          </div>

          {/* Global Date Filter Controls (dashboard only) */}
          {currentPage === 'dashboard' && (
            <div className="filters-row">
              <div className="date-input-group">
                <label>Du</label>
                <input type="date" value={fromDate} onChange={e => setFromDate(e.target.value)} />
              </div>
              <div className="date-input-group">
                <label>Au</label>
                <input type="date" value={toDate} onChange={e => setToDate(e.target.value)} />
              </div>
              <select 
                className="form-control" 
                style={{ width: '130px', padding: '0.4rem 0.8rem' }}
                value={granularity}
                onChange={e => setGranularity(e.target.value)}
              >
                <option value="day">Jour</option>
                <option value="week">Semaine</option>
                <option value="month">Mois</option>
              </select>
              <button 
                onClick={fetchKPIs} 
                className="btn-secondary" 
                style={{ padding: '0.4rem 0.8rem' }}
                disabled={loading}
              >
                <RefreshCw size={16} className={loading ? 'animate-spin' : ''} style={{ animation: loading ? 'spin 1s linear infinite' : 'none' }} />
              </button>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                <input type="checkbox" checked={autoRefresh} onChange={e => setAutoRefresh(e.target.checked)} />
                Auto 5m
              </label>
            </div>
          )}
        </div>

        {/* Health Alerts */}
        {healthAlerts.length > 0 && currentPage === 'dashboard' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {healthAlerts.map((alt, idx) => (
              <div key={idx} className="alert-banner alert-banner-warning glass">
                <ShieldAlert size={20} />
                <span>{alt}</span>
              </div>
            ))}
          </div>
        )}

        {/* ------------------------------------
            DASHBOARD VIEW
            ------------------------------------ */}
        {currentPage === 'dashboard' && (
          <>
            {/* Enforce exactly 4 segments UI. ExecutiveSummary is shown inside Agent Commercial segment. */}

            {/* 1) Agent Commercial */}
            <div className="segment" style={{ marginBottom: '1.5rem' }}>
              <h2 className="segment-title">Agent Commercial</h2>
              <div className="segment-body">
                <div className="metrics-grid">
                  <MetricCard title="Taux de conversion" value={summaryData?.segments?.agent_commercial?.sales_conversion_pct != null ? `${summaryData.segments.agent_commercial.sales_conversion_pct.toFixed(2)}%` : '...'} subtitle="Ventes / Pipeline" icon={BarChart3} />
                  <MetricCard title="Cycle de vente moyen" value={summaryData?.segments?.agent_commercial?.avg_sales_cycle_days != null ? `${summaryData.segments.agent_commercial.avg_sales_cycle_days.toFixed(1)} jours` : '...'} icon={Clock} />
                  <MetricCard title="Non assignés" value={summaryData?.segments?.agent_commercial?.unassigned_count ?? '...'} subtitle="À traiter" icon={AlertCircle} />
                </div>

                <div className="charts-row">
                  <div className="card glass">
                    <div className="card-title">Performance commerciale (CRM Outbound)</div>
                    <SalesmanPerformanceChart data={salesmanData} />
                  </div>
                  <div className="card glass">
                    <div className="card-title">Alertes d'attribution</div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', height: '300px', overflowY: 'auto' }}>
                      {summaryData?.segments?.agent_commercial?.unassigned_count > 0 ? (
                        <div className="alert-banner alert-banner-danger glass">Il y a {summaryData.segments.agent_commercial.unassigned_count} leads non assignés.</div>
                      ) : (
                        <div className="alert-banner alert-banner-success glass">Tous les leads commerciaux sont attribués.</div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* 2) Service */}
            <div className="segment" style={{ marginBottom: '1.5rem' }}>
              <h2 className="segment-title">Service</h2>
              <div className="segment-body">
                <div className="metrics-grid">
                  <MetricCard title="Total Revenue" value={summaryData?.segments?.service?.total_revenue_dzd != null ? `${summaryData.segments.service.total_revenue_dzd.toLocaleString('fr-FR')} DZD` : '...'} icon={DollarSign} />
                  <MetricCard title="LTV" value={summaryData?.segments?.service?.ltv_dzd != null ? `${summaryData.segments.service.ltv_dzd.toLocaleString('fr-FR')} DZD` : '...'} icon={Users} />
                  <MetricCard title="Margin by Service" value={'Voir détail'} subtitle="Cliquer pour plus" icon={BarChart3} />
                </div>

                <div className="charts-row">
                  <div className="card glass">
                    <div className="card-title">Répartition des services</div>
                    <ServicePieChart data={serviceData} />
                  </div>
                  <div className="card glass">
                    <div className="card-title">Matrice Canaux x Services</div>
                    <ServiceChannelMatrix data={serviceData} />
                  </div>
                </div>
              </div>
            </div>

            {/* 3) Canal */}
            <div className="segment" style={{ marginBottom: '1.5rem' }}>
              <h2 className="segment-title">Canal</h2>
              <div className="segment-body">
                <div className="metrics-grid">
                  <MetricCard title="Multi-Channel Prospects" value={summaryData?.segments?.canal ? `${summaryData.segments.canal.multichannel_count} (${summaryData.segments.canal.multichannel_pct.toFixed(2)}%)` : '...'} icon={Sparkles} />
                  <MetricCard title="Top Channel" value={summaryData?.segments?.canal?.top_channel_name ?? '...'} icon={Database} />
                </div>

                <div className="charts-row">
                  <div className="card glass">
                    <div className="card-title">Flux d'acquisition</div>
                    <TimelineChart data={timelineData} />
                  </div>
                  <div className="card glass">
                    <div className="card-title">Leads par canal</div>
                    {/* reuse service chart for channel breakdown if required */}
                    <ServicePieChart data={channelData} />
                  </div>
                </div>
              </div>
            </div>

            {/* 4) Campagne */}
            <div className="segment" style={{ marginBottom: '1.5rem' }}>
              <h2 className="segment-title">Campagne</h2>
              <div className="segment-body">
                <div className="metrics-grid">
                  <MetricCard title="CAC" value={summaryData?.segments?.campagne?.cac_dzd != null ? `${summaryData.segments.campagne.cac_dzd.toLocaleString('fr-FR')} DZD` : (summaryData?.cac_dzd != null ? `${summaryData.cac_dzd.toLocaleString('fr-FR')} DZD` : '...')} icon={DollarSign} />
                  <MetricCard title="Campaign ROI" value={summaryData?.segments?.campagne?.campaignROI ?? '...'} icon={TrendingUp} />
                  <MetricCard title="Daily Campaign Volume" value={'Voir timeline'} icon={BarChart3} />
                </div>

                <div className="charts-row">
                  <div className="card glass">
                    <div className="card-title">Campagnes - Volume journalier</div>
                    <TimelineChart data={timelineData} />
                  </div>
                  <div className="card glass">
                    <div className="card-title">Inscriptions Workshops</div>
                    <WorkshopRegistrationsChart data={workshopData} />
                  </div>
                </div>
              </div>
            </div>
          </>
        )}

        {/* ------------------------------------
            PROSPECTS EXPLORER VIEW
            ------------------------------------ */}
        {currentPage === 'prospects' && (
          <div className="card glass" style={{ gap: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
              <div>
                <h2 style={{ fontSize: '1.3rem', color: '#fff' }}>Recherche de prospects</h2>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Liste consolidée dédoublée par e-mail</p>
              </div>

              {/* Filters */}
              <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                <select 
                  className="form-control"
                  style={{ width: '150px' }}
                  value={prospectFilters.source}
                  onChange={e => setProspectFilters({...prospectFilters, source: e.target.value})}
                >
                  <option value="">Tous les canaux</option>
                  <option value="marketing_campaign">Campagnes Marketing</option>
                  <option value="event">Prospection Événementielle</option>
                  <option value="outbound">CRM Outbound</option>
                  <option value="website">Workshop Registrations</option>
                </select>

                <select 
                  className="form-control"
                  style={{ width: '150px' }}
                  value={prospectFilters.service}
                  onChange={e => setProspectFilters({...prospectFilters, service: e.target.value})}
                >
                  <option value="">Tous les services</option>
                  <option value="consulting">Moustachir Consulting</option>
                  <option value="COM">Moustachir COM</option>
                  <option value="academy">Moustachir Academy</option>
                  <option value="rentabilite">Moustachir Rentabilité</option>
                  <option value="idarati">Idarati</option>
                </select>

                <select 
                  className="form-control"
                  style={{ width: '150px' }}
                  value={prospectFilters.stage}
                  onChange={e => setProspectFilters({...prospectFilters, stage: e.target.value})}
                >
                  <option value="">Tous les projets</option>
                  <option value="idea_only">Idée seule</option>
                  <option value="founding">En création</option>
                  <option value="existing">Entreprise existante</option>
                  <option value="seeking_funding">Recherche financement</option>
                </select>
                
                <button 
                  onClick={() => setProspectFilters({ source: '', service: '', salesman: '', stage: '' })}
                  className="btn-secondary"
                  style={{ padding: '0.5rem 1rem' }}
                >
                  Réinitialiser
                </button>
              </div>
            </div>

            {/* Prospects grid */}
            <div className="table-container">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Email</th>
                    <th>Nom Complet</th>
                    <th>Téléphone Normalisé</th>
                    <th>Canal d'origine</th>
                    <th>Date d'inscription</th>
                    <th>Statut</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {prospects.map(p => (
                    <tr key={p.prospect_id}>
                      <td style={{ color: '#fff', fontWeight: '500' }}>
                        {p.email}
                        {!p.email_valid && (
                          <span className="badge badge-danger" style={{ marginLeft: '6px', fontSize: '0.65rem' }}>Gmail Typo / Invalide</span>
                        )}
                      </td>
                      <td>{p.full_name || 'N/A'}</td>
                      <td>{p.phone_normalized || p.phone_raw || 'N/A'}</td>
                      <td style={{ textTransform: 'capitalize' }}>
                        {p.first_source === 'marketing_campaign' ? 'Campagne Ads' : 
                         p.first_source === 'event' ? 'Événement Salon' : 
                         p.first_source === 'outbound' ? 'CRM Outbound' : 
                         p.first_source === 'website' ? 'Workshop Web' : p.first_source}
                      </td>
                      <td>{new Date(p.first_seen_at).toLocaleDateString('fr-FR')}</td>
                      <td>
                        {p.multi_channel ? (
                          <span className="badge badge-success">Multi-canal 🔥</span>
                        ) : (
                          <span className="badge badge-info">Standard</span>
                        )}
                      </td>
                      <td>
                        <button 
                          onClick={() => handleInspectProspect(p)}
                          className="btn-secondary"
                          style={{ padding: '0.3rem 0.6rem', fontSize: '0.75rem' }}
                        >
                          Touchpoints →
                        </button>
                      </td>
                    </tr>
                  ))}
                  {prospects.length === 0 && (
                    <tr>
                      <td colSpan={7} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>
                        Aucun prospect ne correspond aux filtres appliqués.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div className="pagination">
              <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                Affichage de {prospects.length} sur {prospectsTotal} prospects
              </span>
              <div className="pagination-controls">
                <button 
                  className="btn-secondary" 
                  disabled={prospectsPage === 1}
                  onClick={() => setProspectsPage(p => Math.max(1, p - 1))}
                  style={{ padding: '0.4rem 0.8rem' }}
                >
                  Précédent
                </button>
                <button 
                  className="btn-secondary"
                  disabled={prospectsPage * 10 >= prospectsTotal}
                  onClick={() => setProspectsPage(p => p + 1)}
                  style={{ padding: '0.4rem 0.8rem' }}
                >
                  Suivant
                </button>
              </div>
            </div>

            {/* Modal for touchpoints sidebar details */}
            {selectedProspect && (
              <div style={{ position: 'fixed', top: 0, right: 0, bottom: 0, width: '460px', background: 'var(--bg-surface)', borderLeft: '1px solid var(--border-color)', boxShadow: '-10px 0 30px rgba(0,0,0,0.5)', padding: '2rem', zIndex: 1000, display: 'flex', flexDirection: 'column', gap: '1.5rem', overflowY: 'auto' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3 style={{ color: '#fff', fontSize: '1.2rem' }}>Historique du Prospect</h3>
                  <button onClick={() => setSelectedProspect(null)} style={{ color: 'var(--danger)', fontWeight: 'bold' }}>Fermer</button>
                </div>

                <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
                  <h4 style={{ color: 'var(--accent)', fontSize: '1.1rem' }}>{selectedProspect.full_name || 'Prospect Anonyme'}</h4>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '4px' }}>Email : {selectedProspect.email}</p>
                  {selectedProspect.phone_normalized && (
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>Téléphone : {selectedProspect.phone_normalized}</p>
                  )}
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginTop: '8px' }}>DWH Prospect ID : {selectedProspect.prospect_id}</p>
                </div>

                <h4 style={{ color: '#fff', fontSize: '1rem' }}>Flux de conversion et sources ({selectedProspectSources.length})</h4>
                
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  {selectedProspectSources.map((src, idx) => (
                    <div key={idx} className="card glass" style={{ padding: '1rem', borderLeft: '3px solid var(--accent)', gap: '0.5rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        <span style={{ fontWeight: 'bold', color: 'var(--accent)', textTransform: 'uppercase' }}>{src.channel_name_fr}</span>
                        <span>{new Date(src.lead_date).toLocaleDateString('fr-FR')}</span>
                      </div>
                      
                      {src.service_name_fr && (
                        <div style={{ fontSize: '0.85rem', color: '#fff' }}>
                          Service demandé : <strong>{src.service_name_fr}</strong>
                        </div>
                      )}

                      {src.salesman_name && (
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                          Commercial assigné : <strong>{src.salesman_name}</strong>
                        </div>
                      )}

                      {src.project_name && (
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', background: 'rgba(0,0,0,0.1)', padding: '0.4rem', borderRadius: '4px' }}>
                          Projet : {src.project_name} {src.company_name ? `(${src.company_name})` : ''}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ------------------------------------
            INGEST (FILE UPLOAD) VIEW
            ------------------------------------ */}
        {currentPage === 'ingest' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <div className="card glass">
              <h2 style={{ fontSize: '1.3rem', color: '#fff' }}>Importer un fichier de leads</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1rem' }}>
                Chargez des fichiers bruts CSV ou XLSX. Les transformations, validations et dédoublonnages s'exécutent en temps réel.
              </p>
              
              <FileUploader onUploadSuccess={() => {
                fetchBatches();
                fetchKPIs();
              }} />
            </div>

            {/* Ingestion Batch logs */}
            <div className="card glass">
              <h3 style={{ fontSize: '1.1rem', color: '#fff' }}>Historique des importations de fichiers (DWH logs)</h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '0.5rem' }}>Trassabilité opérationnelle des lots d'ingestion</p>

              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Date d'import</th>
                      <th>Nom du fichier</th>
                      <th>Source Type</th>
                      <th>Chargé par</th>
                      <th>Brutes</th>
                      <th>Valides</th>
                      <th>Rejetées</th>
                      <th>Statut</th>
                    </tr>
                  </thead>
                  <tbody>
                    {batches.map(b => (
                      <tr key={b.batch_id}>
                        <td>{new Date(b.ingested_at).toLocaleString('fr-FR')}</td>
                        <td style={{ color: '#fff', fontWeight: '500' }}>{b.filename}</td>
                        <td style={{ textTransform: 'capitalize' }}>{b.source_type}</td>
                        <td>{b.uploaded_by}</td>
                        <td style={{ fontWeight: 'bold' }}>{b.row_count_raw}</td>
                        <td style={{ color: 'var(--success)' }}>{b.row_count_cleaned}</td>
                        <td style={{ color: b.row_count_rejected > 0 ? 'var(--danger)' : 'inherit' }}>{b.row_count_rejected}</td>
                        <td>
                          {b.status === 'success' ? (
                            <span className="badge badge-success">Succès</span>
                          ) : b.status === 'partial' ? (
                            <span className="badge badge-warning">Partiel</span>
                          ) : (
                            <span className="badge badge-danger">Échec</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div className="pagination">
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Affichage de {batches.length} sur {batchesTotal} lots
                </span>
                <div className="pagination-controls">
                  <button 
                    className="btn-secondary" 
                    disabled={batchesPage === 1}
                    onClick={() => setBatchesPage(p => Math.max(1, p - 1))}
                    style={{ padding: '0.4rem 0.8rem' }}
                  >
                    Précédent
                  </button>
                  <button 
                    className="btn-secondary"
                    disabled={batchesPage * 10 >= batchesTotal}
                    onClick={() => setBatchesPage(p => p + 1)}
                    style={{ padding: '0.4rem 0.8rem' }}
                  >
                    Suivant
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ------------------------------------
            SETTINGS (ADMIN CONFIGS) VIEW
            ------------------------------------ */}
        {currentPage === 'settings' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            {/* Status alerts */}
            {adminSuccess && (
              <div className="alert-banner alert-banner-warning glass" style={{ borderLeftColor: 'var(--success)', color: 'var(--success)', background: 'var(--success-bg)' }}>
                <CheckCircle size={20} />
                <span>{adminSuccess}</span>
              </div>
            )}
            {adminError && (
              <div className="alert-banner alert-banner-danger glass">
                <AlertCircle size={20} />
                <span>{adminError}</span>
              </div>
            )}

            {/* Materialized views recache trigger */}
            <div className="card glass">
              <h2 style={{ fontSize: '1.3rem', color: '#fff' }}>Indexation et Cache KPI</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                Les vues matérialisées de la couche KPI se rafraîchissent automatiquement toutes les heures en base de données.
                En tant qu'administrateur, vous pouvez forcer la reconstruction immédiate du cache.
              </p>
              <button 
                onClick={triggerKpisRefresh}
                className="btn-primary"
                style={{ width: 'fit-content', marginTop: '0.5rem' }}
                disabled={refreshingKpis}
              >
                <RefreshCw size={18} className={refreshingKpis ? 'animate-spin' : ''} style={{ animation: refreshingKpis ? 'spin 1s linear infinite' : 'none' }} />
                <span>{refreshingKpis ? 'Recalcul en cours...' : 'Forcer le rafraîchissement des KPIs (Materialized Views)'}</span>
              </button>
            </div>

            {/* Commercial mappings */}
            <div className="charts-row">
              <div className="card glass">
                <h3 style={{ fontSize: '1.1rem', color: '#fff' }}>Dictionnaire de Normalisation Commerciale</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1rem' }}>
                  Configuration des règles de redressement pour associer les fautes de frappe de noms de vendeurs vers des vendeurs canoniques.
                </p>

                <div style={{ maxHeight: '400px', overflowY: 'auto', border: '1px solid var(--border-color)', borderRadius: '12px' }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Texte brut trouvé dans le fichier</th>
                        <th>Nom canonique normalisé (DIM_SALESMAN)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {mappings.map(m => (
                        <tr key={m.mapping_id}>
                          <td style={{ color: 'var(--accent)', fontWeight: 'bold' }}>{m.raw_name}</td>
                          <td style={{ color: '#fff' }}>{m.normalized_name}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Add Mapping rule form */}
              <div className="card glass" style={{ height: 'fit-content' }}>
                <h3 style={{ fontSize: '1.1rem', color: '#fff' }}>Ajouter une règle de redressement</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Associer un nouveau variant d'orthographe vendeur</p>
                
                <form onSubmit={handleAddMapping} style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '0.5rem' }}>
                  <div className="form-group">
                    <label>Nom brut (tel que lu dans le fichier)</label>
                    <input 
                      type="text" 
                      className="form-control" 
                      placeholder="Ex: Hadjira variant" 
                      value={newRawName}
                      onChange={e => setNewRawName(e.target.value)}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>Nom normalisé cible</label>
                    <input 
                      type="text" 
                      className="form-control" 
                      placeholder="Ex: Hadjira" 
                      value={newNormName}
                      onChange={e => setNewNormName(e.target.value)}
                      required
                    />
                  </div>
                  
                  <button type="submit" className="btn-primary" style={{ justifyContent: 'center' }}>
                    <Plus size={16} />
                    Enregistrer la règle
                  </button>
                </form>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
