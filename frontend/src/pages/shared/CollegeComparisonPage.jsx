import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function CollegeComparisonPage() {
  const [colleges, setColleges] = useState([]);
  const [selectedIds, setSelectedIds] = useState([1, 2, 4, 5]);
  const [compared, setCompared] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get('/colleges?limit=50').then((res) => setColleges(res.data.items || []));
  }, []);

  useEffect(() => {
    if (selectedIds.length === 0) {
      setCompared([]);
      return;
    }
    setLoading(true);
    api.get(`/colleges/compare?ids=${selectedIds.join(',')}`)
      .then((res) => setCompared(res.data))
      .finally(() => setLoading(false));
  }, [selectedIds]);

  const toggleCollege = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id)
        ? prev.filter((x) => x !== id)
        : prev.length < 4
        ? [...prev, id]
        : prev
    );
  };

  return (
    <DashboardLayout title="College Comparison">
      <div className="space-y-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
            Select up to 4 Colleges to Compare ({selectedIds.length}/4 selected)
          </p>
          <div className="flex flex-wrap gap-2 max-h-40 overflow-y-auto">
            {colleges.map((c) => {
              const active = selectedIds.includes(c.id);
              return (
                <button
                  key={c.id}
                  onClick={() => toggleCollege(c.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                    active
                      ? 'bg-navy-900 text-white border-navy-900'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-blue-50'
                  }`}
                >
                  {c.college_name} ({c.entrance_exam})
                </button>
              );
            })}
          </div>
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : (
          <>
            {/* Comparison Table */}
            <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="p-4">Metric</th>
                    {compared.map((c) => (
                      <th key={c.id} className="p-4 text-navy-900 font-bold">{c.college_name}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Location</td>
                    {compared.map((c) => <td key={c.id} className="p-4">{c.city}, {c.state}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Entrance Exam</td>
                    {compared.map((c) => <td key={c.id} className="p-4">{c.entrance_exam}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">NIRF Ranking</td>
                    {compared.map((c) => <td key={c.id} className="p-4 font-bold">#{c.nirf_ranking || 'N/A'}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Annual Tuition Fees</td>
                    {compared.map((c) => <td key={c.id} className="p-4 font-semibold">{c.tuition_fees > 0 ? `INR ${c.tuition_fees.toLocaleString()}` : 'Not Published'}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Placement Rate</td>
                    {compared.map((c) => <td key={c.id} className="p-4 text-emerald-700 font-bold">{c.placement_rate > 0 ? `${c.placement_rate}%` : 'Not Published'}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Avg Package (LPA)</td>
                    {compared.map((c) => <td key={c.id} className="p-4 font-bold text-blue-600">{c.avg_package_lpa > 0 ? `${c.avg_package_lpa} LPA` : 'Not Published'}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">2025 Sample Closing Rank</td>
                    {compared.map((c) => <td key={c.id} className="p-4">{c.sample_closing_rank_2025?.toLocaleString() || 'N/A'}</td>)}
                  </tr>
                  <tr>
                    <td className="p-4 font-semibold text-slate-600">Hostel Available</td>
                    {compared.map((c) => <td key={c.id} className="p-4">{c.hostel_available ? 'Yes' : 'No'}</td>)}
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Chart */}
            {compared.length > 0 && (
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                <h3 className="text-sm font-bold text-navy-900 mb-4">Placement Rate (%) &amp; Avg Package (LPA) Comparison</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={compared}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="college_code" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} />
                      <Tooltip cursor={{ fill: 'rgba(148, 163, 184, 0.15)' }} />
                      <Legend />
                      <Bar dataKey="placement_rate" name="Placement Rate (%)" fill="#2563eb" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="avg_package_lpa" name="Avg Package (LPA)" fill="#10b981" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
