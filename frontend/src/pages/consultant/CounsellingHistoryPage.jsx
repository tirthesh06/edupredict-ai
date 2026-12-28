import React, { useState, useEffect } from 'react';
import { History, Plus } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function CounsellingHistoryPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ student_id: 1, topic: '', notes: '', recommended_tier_summary: '2 Dream, 3 Target, 2 Safe' });

  const load = () => {
    setLoading(true);
    api.get('/students/counselling/history')
      .then((res) => setItems(res.data || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    await api.post('/students/counselling/history', {
      ...form,
      student_id: Number(form.student_id),
    });
    setForm({ ...form, topic: '', notes: '' });
    load();
  };

  return (
    <DashboardLayout title="Counselling History">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <form onSubmit={handleAdd} className="lg:col-span-4 bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-3 h-fit">
          <h3 className="text-sm font-bold text-navy-900 flex items-center gap-2">
            <Plus className="w-4 h-4 text-blue-600" /> Log Counselling Session
          </h3>
          <input type="number" min="1" required placeholder="Student ID" value={form.student_id} onChange={(e) => setForm({ ...form, student_id: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          <input required placeholder="Session Topic (e.g. CAP Round 1)" value={form.topic} onChange={(e) => setForm({ ...form, topic: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          <input placeholder="Recommended Summary" value={form.recommended_tier_summary} onChange={(e) => setForm({ ...form, recommended_tier_summary: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          <textarea required rows={3} placeholder="Counselling notes..." value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          <button type="submit" className="w-full py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold">Save Session</button>
        </form>

        <div className="lg:col-span-8 space-y-3">
          {loading ? (
            <LoadingSpinner />
          ) : (
            items.map((item) => (
              <div key={item.id} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-bold text-navy-900 flex items-center gap-2">
                    <History className="w-4 h-4 text-blue-600" /> {item.topic}
                  </h4>
                  <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 font-semibold">{item.status}</span>
                </div>
                <p className="text-xs text-slate-600 mt-2">{item.notes}</p>
                <p className="text-[11px] text-slate-400 mt-2">
                  Student ID #{item.student_id} • {item.recommended_tier_summary} • {new Date(item.session_date).toLocaleDateString()}
                </p>
              </div>
            ))
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
