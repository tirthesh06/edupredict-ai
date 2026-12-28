import React, { useState, useEffect } from 'react';
import { Users, Building2, UserCheck, TrendingUp, Cpu, CheckCircle2 } from 'lucide-react';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import DashboardLayout from '../../layouts/DashboardLayout';
import { KpiCard, LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

const COLORS = ['#0B192C', '#2563eb', '#0ea5e9', '#10b981', '#f59e0b'];

export default function AdminOverviewPage() {
  const [data, setData] = useState(null);
  const [mlData, setMlData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get('/analytics/overview'), api.get('/ml/models/metrics')])
      .then(([ov, ml]) => {
        setData(ov.data);
        setMlData(ml.data);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <DashboardLayout title="Admin Overview"><LoadingSpinner /></DashboardLayout>;

  const kpis = data?.kpis || {};
  return (
    <DashboardLayout title="Admin Overview">
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <KpiCard title="Total Students" value={kpis.total_students || 0} subtitle="Registered & Demo" icon={Users} accent="blue" />
          <KpiCard title="Total Colleges" value={kpis.total_colleges || 0} subtitle="5 Entrance Exams" icon={Building2} accent="navy" />
          <KpiCard title="Active Consultants" value={kpis.active_consultants || 0} subtitle="Verified Advisors" icon={UserCheck} accent="emerald" />
          <KpiCard title="Cutoff Records" value={(kpis.total_cutoff_records || 0).toLocaleString()} subtitle="2021–2025 Historical" icon={TrendingUp} accent="indigo" />
          <KpiCard title="Admission Rate" value={`${kpis.admission_success_rate || 0}%`} subtitle="Historical Demo Rate" icon={CheckCircle2} accent="amber" />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900 mb-4">Students by Entrance Examination</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.exam_distribution || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="exam" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563eb" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900 mb-4">Category-Wise Student Distribution</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data?.category_distribution || []} dataKey="count" nameKey="category" cx="50%" cy="50%" outerRadius={90} label>
                    {(data?.category_distribution || []).map((_, idx) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* ML Models Summary */}
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Cpu className="w-5 h-5 text-blue-600" />
              <h3 className="text-sm font-bold text-navy-900">Trained ML Models (Chronological 2025 Holdout Evaluation)</h3>
            </div>
            <span className="text-xs px-2.5 py-1 rounded bg-slate-100 text-slate-700 font-medium">
              Best: {mlData?.best_model || 'Pending'}
            </span>
          </div>
          {mlData?.models?.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                  <tr>
                    <th className="p-3">Model</th>
                    <th className="p-3">Accuracy</th>
                    <th className="p-3">Precision</th>
                    <th className="p-3">Recall</th>
                    <th className="p-3">F1 Score</th>
                    <th className="p-3">ROC-AUC</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {mlData.models.map((m) => (
                    <tr key={m.key}>
                      <td className="p-3 font-bold text-navy-900">{m.display_name}</td>
                      <td className="p-3">{(m.accuracy * 100).toFixed(2)}%</td>
                      <td className="p-3">{(m.precision * 100).toFixed(2)}%</td>
                      <td className="p-3">{(m.recall * 100).toFixed(2)}%</td>
                      <td className="p-3">{(m.f1_score * 100).toFixed(2)}%</td>
                      <td className="p-3 font-bold text-blue-600">{m.roc_auc}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-xs text-slate-500">No trained model metrics found yet.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
