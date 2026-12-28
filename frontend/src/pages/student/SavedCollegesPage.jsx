import React, { useState, useEffect } from 'react';
import { Trash2, ExternalLink } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner, EmptyState } from '../../components/UI';
import api from '../../services/api';

export default function SavedCollegesPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get('/colleges/saved/list')
      .then((res) => setItems(res.data || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleRemove = async (savedId) => {
    await api.delete(`/colleges/saved/${savedId}`);
    load();
  };

  return (
    <DashboardLayout title="Saved Colleges">
      {loading ? (
        <LoadingSpinner />
      ) : items.length === 0 ? (
        <EmptyState title="No saved colleges yet" description="Save colleges from the Recommended Colleges page to track them here." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {items.map((item) => (
            <div key={item.saved_id} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col justify-between">
              <div>
                <h3 className="text-base font-bold text-navy-900">{item.college.college_name}</h3>
                <p className="text-xs text-slate-500">{item.college.city}, {item.college.state} • {item.college.entrance_exam}</p>
                <div className="mt-3 flex gap-4 text-xs text-slate-700">
                  <span>NIRF: <strong>#{item.college.nirf_ranking}</strong></span>
                  <span>Fees: <strong>INR {item.college.tuition_fees.toLocaleString()}</strong></span>
                  <span>Placement: <strong>{item.college.placement_rate}%</strong></span>
                </div>
                {item.notes && <p className="mt-2 text-xs text-slate-600 bg-slate-50 p-2 rounded">{item.notes}</p>}
              </div>
              <div className="mt-4 pt-3 border-t border-slate-100 flex justify-between items-center">
                <a href={item.college.official_website} target="_blank" rel="noreferrer" className="text-xs font-semibold text-blue-600 flex items-center gap-1 hover:underline">
                  Website <ExternalLink className="w-3 h-3" />
                </a>
                <button onClick={() => handleRemove(item.saved_id)} className="text-xs text-red-600 font-semibold flex items-center gap-1 hover:underline">
                  <Trash2 className="w-3.5 h-3.5" /> Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
