import React from 'react';
import { 
  LayoutDashboard, 
  UploadCloud, 
  Users, 
  Settings, 
  LogOut, 
  TrendingUp 
} from 'lucide-react';
import { api } from '../utils/api';

export default function Sidebar({ currentPage, setCurrentPage, user, onLogout }) {
  const isRole = (roles) => roles.includes(user?.role);

  const menuItems = [
    { id: 'dashboard', name: 'Tableau de bord', icon: LayoutDashboard, show: true },
    { id: 'prospects', name: 'Prospects', icon: Users, show: isRole(['admin', 'manager', 'analyst']) },
    { id: 'ingest', name: 'Importation', icon: UploadCloud, show: isRole(['admin']) },
    { id: 'settings', name: 'Configurations', icon: Settings, show: isRole(['admin']) },
  ];

  return (
    <aside className="sidebar glass">
      <div className="sidebar-logo">
        <TrendingUp size={28} className="sidebar-logo-icon" />
        <span>Moustachir</span> Analytics
      </div>

      <ul className="sidebar-menu">
        {menuItems.map((item) => {
          if (!item.show) return null;
          const Icon = item.icon;
          const activeClass = currentPage === item.id ? 'active' : '';
          return (
            <li key={item.id}>
              <button 
                onClick={() => setCurrentPage(item.id)}
                className={`sidebar-link ${activeClass}`}
                style={{ width: '100%', textAlign: 'left' }}
              >
                <Icon size={20} />
                {item.name}
              </button>
            </li>
          );
        })}
      </ul>

      <div className="sidebar-user">
        <div className="user-info">
          <span className="user-name">{user?.full_name || 'Utilisateur'}</span>
          <span className="user-role">Rôle: {user?.role === 'admin' ? 'Administrateur' : user?.role}</span>
        </div>
        <button onClick={onLogout} className="logout-btn">
          <LogOut size={16} />
          Se déconnecter
        </button>
      </div>
    </aside>
  );
}
