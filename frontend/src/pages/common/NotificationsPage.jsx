import React, { useState, useEffect } from 'react';
import { Bell, Check } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner, EmptyState } from '../../components/UI';
import api from '../../services/api';

export default function NotificationsPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get('/notifications')
      .then((res) => setItems(res.data || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const markRead = async (id) => {
    await api.put(`/notifications/${id}/read`);
    load();
  };

  return (
    <DashboardLayout title="Notifications">
      {loading ? (
        <LoadingSpinner />
      ) : items.length === 0 ? (
        <EmptyState title="All caught up" description="No new notifications." />
      ) : (
        <div className="max-w-3xl space-y-3">
          {items.map((n) => (
            <div key={n.id} className={`p-4 rounded-xl border flex items-start justify-between gap-4 ${n.is_read ? 'bg-white border-slate-200' : 'bg-blue-50/60 border-blue-200'}`}>
              <div className="flex items-start gap-3">
                <Bell className="w-4 h-4 text-blue-600 mt-1 shrink-0" />
                <div>
                  <h4 className="text-sm font-bold text-navy-900">{n.title}</h4>
                  <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
                </div>
              </div>
              {!n.is_read && (
                <button onClick={() => markRead(n.id)} className="px-2.5 py-1 rounded bg-white border border-slate-200 text-xs font-semibold text-navy-900 flex items-center gap-1 shrink-0">
                  <Check className="w-3 h-3" /> Mark Read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
