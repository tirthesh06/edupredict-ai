import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Users, UserPlus, Brain, Sparkles, History } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { KpiCard, LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function ConsultantDashboardPage() {
  const [overview, setOverview] = useState(null);
  const [recentStudents, setRecentStudents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get('/analytics/overview'), api.get('/students?limit=6')])
      .then(([ov, st]) => {
        setOverview(ov.data);
        setRecentStudents(st.data.items || []);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <DashboardLayout title="Consultant Dashboard"><LoadingSpinner /></DashboardLayout>;

  const kpis = overview?.kpis || {};
  return (
    <DashboardLayout title="Consultant Dashboard">
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <KpiCard title="Total Students" value={kpis.total_students || 0} subtitle="In Counselling Pool" icon={Users} accent="blue" />
          <KpiCard title="Colleges Indexed" value={kpis.total_colleges || 0} subtitle="Across 5 Exams" icon={Sparkles} accent="navy" />
          <KpiCard title="Applications" value={kpis.applications_under_process || 0} subtitle="Predictions & Profiles" icon={Brain} accent="indigo" />
          <KpiCard title="Success Rate" value={`${kpis.admission_success_rate || 0}%`} subtitle="Historical Demo" icon={History} accent="emerald" />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Link to="/consultant/students/new" className="p-5 bg-navy-900 text-white rounded-xl hover:bg-navy-800 transition-colors flex items-center gap-3">
            <UserPlus className="w-6 h-6 text-blue-400" />
            <div>
              <p className="text-sm font-bold">Register New Student</p>
              <p className="text-xs text-slate-300">Add exam score, rank &amp; preferences</p>
            </div>
          </Link>
          <Link to="/consultant/prediction" className="p-5 bg-white border border-slate-200 rounded-xl hover:border-blue-400 transition-colors flex items-center gap-3">
            <Brain className="w-6 h-6 text-blue-600" />
            <div>
              <p className="text-sm font-bold text-navy-900">Run ML Prediction</p>
              <p className="text-xs text-slate-500">Estimate admission probability</p>
            </div>
          </Link>
          <Link to="/consultant/recommendations" className="p-5 bg-white border border-slate-200 rounded-xl hover:border-blue-400 transition-colors flex items-center gap-3">
            <Sparkles className="w-6 h-6 text-emerald-600" />
            <div>
              <p className="text-sm font-bold text-navy-900">College Recommendations</p>
              <p className="text-xs text-slate-500">Dream, Target &amp; Safe shortlists</p>
            </div>
          </Link>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-navy-900">Recent Students</h3>
            <Link to="/consultant/students" className="text-xs font-semibold text-blue-600 hover:underline">View All</Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                <tr>
                  <th className="p-3">Student</th>
                  <th className="p-3">Exam</th>
                  <th className="p-3">Score / Rank</th>
                  <th className="p-3">Category</th>
                  <th className="p-3">Branch</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recentStudents.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50">
                    <td className="p-3 font-bold text-navy-900">
                      <Link to={`/consultant/students/${s.id}`} className="hover:text-blue-600">{s.full_name}</Link>
                    </td>
                    <td className="p-3">{s.entrance_exam}</td>
                    <td className="p-3">{s.entrance_score} / Rank {s.entrance_rank.toLocaleString()}</td>
                    <td className="p-3">{s.category}</td>
                    <td className="p-3">{s.preferred_branch}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
