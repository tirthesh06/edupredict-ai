import React, { useState, useEffect } from 'react';
import { History } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner, EmptyState } from '../../components/UI';
import api from '../../services/api';

export default function StudentHistoryPage() {
  const [predictions, setPredictions] = useState([]);
  const [counselling, setCounselling] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/predictions/history').catch(() => ({ data: [] })),
      api.get('/students/counselling/history').catch(() => ({ data: [] })),
    ])
      .then(([pr, co]) => {
        setPredictions(pr.data || []);
        setCounselling(co.data || []);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <DashboardLayout title="Admission & Counselling History"><LoadingSpinner /></DashboardLayout>;

  return (
    <DashboardLayout title="Admission & Counselling History">
      <div className="space-y-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h3 className="text-sm font-bold text-navy-900 mb-3 flex items-center gap-2">
            <History className="w-4 h-4 text-blue-600" /> Recent ML Predictions
          </h3>
          {predictions.length === 0 ? (
            <EmptyState title="No predictions yet" description="Run an Admission Prediction to view your history here." />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                  <tr>
                    <th className="p-3">Exam</th>
                    <th className="p-3">Score / Rank</th>
                    <th className="p-3">Branch</th>
                    <th className="p-3">Probability</th>
                    <th className="p-3">Model Version</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {predictions.map((p) => (
                    <tr key={p.id}>
                      <td className="p-3 font-semibold">{p.entrance_exam}</td>
                      <td className="p-3">{p.score} / Rank {p.rank.toLocaleString()}</td>
                      <td className="p-3">{p.preferred_branch}</td>
                      <td className="p-3 font-bold text-blue-600">{p.predicted_probability}%</td>
                      <td className="p-3 text-slate-500">{p.model_version}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h3 className="text-sm font-bold text-navy-900 mb-3">Counselling Notes</h3>
          {counselling.length === 0 ? (
            <p className="text-xs text-slate-500">No counselling sessions recorded yet.</p>
          ) : (
            <div className="space-y-3">
              {counselling.map((c) => (
                <div key={c.id} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                  <p className="font-bold text-navy-900">{c.topic}</p>
                  <p className="text-slate-600 mt-1">{c.notes}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
