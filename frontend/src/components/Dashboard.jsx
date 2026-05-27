import React, { useState, useEffect } from 'react';
import { CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { getRecords, reviewRecord } from '../services/api';

const Dashboard = () => {
  const [records, setRecords] = useState([]);
  const [filter, setFilter] = useState('PENDING'); // Default view is what needs work
  const [loading, setLoading] = useState(true);

  const fetchRecords = async () => {
    setLoading(true);
    try {
      const data = await getRecords(filter);
      setRecords(data);
    } catch (error) {
      console.error("Failed to fetch records:", error);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchRecords();
  }, [filter]);

  const handleReview = async (id, status) => {
    try {
      await reviewRecord(id, status);
      // Remove the reviewed record from the current view to keep the inbox clean
      setRecords(records.filter(record => record.id !== id));
    } catch (error) {
      alert("Failed to update record status. Check console.");
      console.error(error);
    }
  };

  return (
    <div style={{ padding: '2rem', fontFamily: 'system-ui, sans-serif' }}>
      <header style={{ borderBottom: '2px solid #eaeaea', paddingBottom: '1rem', marginBottom: '2rem' }}>
        <h1 style={{ marginBottom: '20px' }}>Unified Data Pipeline</h1>
        <p style={{ color: '#666' }}>Review and approve normalized emissions data for final audit.</p>
      </header>

      {/* Navigation Tabs */}
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
        {['PENDING', 'APPROVED', 'REJECTED'].map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            style={{
              padding: '0.5rem 1rem',
              fontWeight: 'bold',
              border: 'none',
              borderBottom: filter === status ? '3px solid #2563eb' : '3px solid transparent',
              background: 'none',
              cursor: 'pointer',
              color: filter === status ? '#2563eb' : '#666'
            }}
          >
            {status}
          </button>
        ))}
      </div>

      {/* Data Table */}
      {loading ? (
        <p>Loading records...</p>
      ) : records.length === 0 ? (
        <div style={{ padding: '3rem', textAlign: 'center', backgroundColor: '#f9fafb', borderRadius: '8px' }}>
          <AlertCircle style={{ color: '#9ca3af', marginBottom: '1rem' }} size={32} />
          <p style={{ margin: 0, color: '#4b5563' }}>No records found in this queue.</p>
        </div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
          <thead>
            <tr style={{ backgroundColor: '#f3f4f6', borderBottom: '2px solid #e5e7eb' }}>
              <th style={{ padding: '1rem' }}>Scope</th>
              <th style={{ padding: '1rem' }}>Activity</th>
              <th style={{ padding: '1rem' }}>Normalized Value</th>
              <th style={{ padding: '1rem' }}>Activity Date</th>
              <th style={{ padding: '1rem' }}>Analyst Notes</th>
              {filter === 'PENDING' && <th style={{ padding: '1rem', textAlign: 'right' }}>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.id} style={{ borderBottom: '1px solid #e5e7eb' }}>
                <td style={{ padding: '1rem' }}>
                  <span style={{ 
                    backgroundColor: '#dbeafe', color: '#1e40af', 
                    padding: '0.25rem 0.5rem', borderRadius: '9999px', fontSize: '0.875rem' 
                  }}>
                    Scope {record.scope}
                  </span>
                </td>
                <td style={{ padding: '1rem', fontWeight: '500' }}>{record.activity_type}</td>
                <td style={{ padding: '1rem' }}>
                  {Number(record.consumption_value).toLocaleString()} {record.consumption_unit}
                </td>
                <td style={{ padding: '1rem', color: '#4b5563' }}>{record.date_of_activity}</td>
                <td style={{ padding: '1rem', color: '#6b7280', fontSize: '0.875rem', maxWidth: '300px' }}>
                  {record.notes || '-'}
                </td>
                
                {filter === 'PENDING' && (
                  <td style={{ padding: '1rem', textAlign: 'right', display: 'flex', justifyContent: 'flex-end', gap: '0.5rem' }}>
                    <button 
                      onClick={() => handleReview(record.id, 'APPROVED')}
                      style={{ background: '#10b981', color: 'white', border: 'none', padding: '0.5rem', borderRadius: '4px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
                      title="Approve for Audit"
                    >
                      <CheckCircle size={18} />
                    </button>
                    <button 
                      onClick={() => handleReview(record.id, 'REJECTED')}
                      style={{ background: '#ef4444', color: 'white', border: 'none', padding: '0.5rem', borderRadius: '4px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
                      title="Reject Data"
                    >
                      <XCircle size={18} />
                    </button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
};

export default Dashboard;