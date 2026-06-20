import React, { useState, useRef } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle, Loader, HelpCircle } from 'lucide-react';
import { api } from '../utils/api';

export default function FileUploader({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [sourceType, setSourceType] = useState("");
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragging(true);
  };

  const handleDragLeave = () => {
    setDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError("");
      setResult(null);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError("");
      setResult(null);
    }
  };

  const triggerFileSelect = () => {
    fileInputRef.current.click();
  };

  const handleUploadSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      // If sourceType is empty, let backend auto-detect
      const res = await api.uploadFile(file, sourceType || null);
      setResult(res);
      setFile(null);
      setSourceType("");
      if (onUploadSuccess) onUploadSuccess(res);
    } catch (err) {
      setError(err.message || "L'importation a échoué. Veuillez vérifier le format de votre fichier.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <form onSubmit={handleUploadSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div 
          className={`upload-zone ${dragging ? 'dragging' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={triggerFileSelect}
          style={{ cursor: 'pointer' }}
        >
          <input 
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            style={{ display: 'none' }}
            accept=".csv, .xlsx"
          />
          <Upload className="upload-icon" size={48} />
          
          {file ? (
            <div>
              <p style={{ fontWeight: 'bold', color: '#fff', fontSize: '1.1rem' }}>{file.name}</p>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                {(file.size / 1024).toFixed(1)} KB — Cliquez pour changer
              </p>
            </div>
          ) : (
            <div>
              <p style={{ fontWeight: 'bold', color: '#fff', fontSize: '1.1rem' }}>
                Glissez-déposez votre fichier ici, ou cliquez pour parcourir
              </p>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '4px' }}>
                Accepte les fichiers XLSX et CSV (encodage UTF-16, tab-sep)
              </p>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <div className="form-group" style={{ flex: 1, marginBottom: 0 }}>
            <select 
              className="form-control"
              value={sourceType}
              onChange={(e) => setSourceType(e.target.value)}
            >
              <option value="">Détecter le canal automatiquement (depuis le nom du fichier)</option>
              <option value="marketing_campaign">Source 1: Campagnes Marketing (Facebook/Google Ads)</option>
              <option value="event">Source 2: Prospection Événementielle (Salon)</option>
              <option value="outbound">Source 3: Prospection CRM (Outbound Sales)</option>
              <option value="website">Source 4: Website (Workshop Registrations)</option>
            </select>
          </div>

          <button 
            type="submit" 
            className="btn-primary" 
            disabled={!file || loading}
            style={{ opacity: (!file || loading) ? 0.6 : 1 }}
          >
            {loading ? (
              <>
                <Loader className="animate-spin" size={18} style={{ animation: 'spin 1.5s linear infinite' }} />
                <span>Traitement...</span>
              </>
            ) : (
              <>
                <Upload size={18} />
                <span>Importer le fichier</span>
              </>
            )}
          </button>
        </div>
      </form>

      {/* Error alert */}
      {error && (
        <div className="alert-banner alert-banner-danger glass">
          <AlertCircle size={20} />
          <div>
            <h4 style={{ fontWeight: 'bold' }}>Erreur d'importation</h4>
            <p style={{ fontSize: '0.85rem', marginTop: '2px' }}>{error}</p>
          </div>
        </div>
      )}

      {/* Result stats */}
      {result && (
        <div className="card glass" style={{ borderLeft: '4px solid var(--success)', gap: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--success)', fontWeight: 'bold' }}>
            <CheckCircle size={24} />
            <span>Fichier importé avec statut : {result.status === 'success' ? 'Succès complet' : 'Importation partielle'}</span>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', background: 'rgba(255,255,255,0.02)', padding: '1rem', borderRadius: '12px' }}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Lignes brutes</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#fff' }}>{result.row_count_raw}</div>
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Lignes importées</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--success)' }}>{result.row_count_cleaned}</div>
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Lignes rejetées</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: result.row_count_rejected > 0 ? 'var(--danger)' : 'var(--text-muted)' }}>
                {result.row_count_rejected}
              </div>
            </div>
          </div>

          {/* Row errors detail */}
          {result.errors && result.errors.length > 0 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <h5 style={{ color: '#fff', fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                <AlertCircle size={16} className="text-warning" />
                <span>Rapports d'anomalies de lignes ({result.errors.length}) :</span>
              </h5>
              <div style={{ maxHeight: '180px', overflowY: 'auto', border: '1px solid var(--border-color)', borderRadius: '8px', fontSize: '0.8rem' }}>
                <table className="data-table">
                  <thead>
                    <tr style={{ background: 'rgba(0,0,0,0.1)' }}>
                      <th>Ligne</th>
                      <th>Champ</th>
                      <th>Problème</th>
                      <th>Valeur brute</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.errors.slice(0, 100).map((err, idx) => (
                      <tr key={idx}>
                        <td style={{ fontWeight: 'bold', color: 'var(--accent)' }}>#{err.row}</td>
                        <td style={{ color: '#fff' }}>{err.field}</td>
                        <td>
                          <span className="badge badge-danger">
                            {err.issue === 'missing_email' ? 'Email absent' : 
                             err.issue === 'internal_batch_duplicate' ? 'Doublon interne' : 
                             err.issue === 'parsing_failed' ? 'Échec lecture' : err.issue}
                          </span>
                        </td>
                        <td style={{ fontStyle: 'italic', color: 'var(--text-muted)' }}>{String(err.raw_value)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
