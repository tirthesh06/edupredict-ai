import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function CutoffAnalyticsPage() {
  const [exam, setExam] = useState('MHT CET');
  const [category, setCategory] = useState('OPEN');
  const [year, setYear] = useState('2024');
  const [round, setRound] = useState('ALL');
  const [instituteType, setInstituteType] = useState('ALL');
  const [sourceFilter, setSourceFilter] = useState('OFFICIAL');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    const yParam = year !== 'ALL' ? `&year=${year}` : '';
    api.get(`/analytics/cutoffs?exam=${encodeURIComponent(exam)}&category=${encodeURIComponent(category)}&counselling_round=${encodeURIComponent(round)}&institute_type=${encodeURIComponent(instituteType)}&source_filter=${encodeURIComponent(sourceFilter)}${yParam}`)
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, [exam, category, year, round, instituteType, sourceFilter]);

  return (
    <DashboardLayout title="Historical Cutoff Analytics">
      <div className="space-y-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-wrap gap-4 items-end">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Entrance Examination</label>
            <select value={exam} onChange={(e) => setExam(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>MHT CET</option>
              <option>JEE Main</option>
              <option>JEE Advanced</option>
              <option>NEET</option>
              <option>CUET</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Reservation Category</label>
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>OPEN</option>
              <option>OBC</option>
              <option>EWS</option>
              <option>SC</option>
              <option>ST</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Academic Year</label>
            <select value={year} onChange={(e) => setYear(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option value="ALL">All Years</option>
              <option value="2024">2024</option>
              <option value="2023">2023</option>
              <option value="2022">2022</option>
              <option value="2025">2025 (Demo)</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Round</label>
            <select value={round} onChange={(e) => setRound(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option value="ALL">All Rounds</option>
              <option value="Round 1">Round 1</option>
              <option value="Round 2">Round 2</option>
              <option value="Round 3">Round 3</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Institute Type (JoSAA)</label>
            <select value={instituteType} onChange={(e) => setInstituteType(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option value="ALL">All Institutes</option>
              <option value="IIT">IIT</option>
              <option value="NIT">NIT</option>
              <option value="IIIT">IIIT</option>
              <option value="GFTI">GFTI / State</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Data Source</label>
            <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option value="OFFICIAL">VERIFIED_OFFICIAL (CET / JoSAA)</option>
              <option value="VERIFIED_OFFICIAL_JOSAA">VERIFIED_OFFICIAL_JOSAA Only</option>
              <option value="ALL">All Sources</option>
              <option value="SYNTHETIC_DEMO">SYNTHETIC_DEMO</option>
            </select>
          </div>
        </div>

        {loading || !data ? (
          <LoadingSpinner />
        ) : (
          <>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                <h3 className="text-sm font-bold text-navy-900 mb-4">Year-Wise Average Closing Rank ({exam} • {category})</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data.yearly_trends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="year" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="avg_closing_rank" name="Avg Closing Rank" stroke="#2563eb" strokeWidth={2.5} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                <h3 className="text-sm font-bold text-navy-900 mb-4">2025 Counselling Round Comparison</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.round_comparison}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="round" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} />
                      <Tooltip cursor={{ fill: 'rgba(148, 163, 184, 0.15)' }} />
                      <Bar dataKey="avg_closing_rank" name="Avg Closing Rank" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                  <tr>
                    <th className="p-2.5">College</th>
                    <th className="p-2.5">Branch</th>
                    <th className="p-2.5">Year / Round</th>
                    <th className="p-2.5">Category (Quota)</th>
                    <th className="p-2.5">Closing Rank</th>
                    <th className="p-2.5">Cutoff Score</th>
                    <th className="p-2.5">Provenance</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.records.slice(0, 30).map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50">
                      <td className="p-2.5 font-semibold text-navy-900">{r.college_name}</td>
                      <td className="p-2.5">{r.branch}</td>
                      <td className="p-2.5">{r.academic_year} • {r.counselling_round}</td>
                      <td className="p-2.5">{r.raw_category || r.category} ({r.seat_quota})</td>
                      <td className="p-2.5 font-bold text-blue-600">{r.closing_rank.toLocaleString()}</td>
                      <td className="p-2.5">{r.cutoff_score}</td>
                      <td className="p-2.5">
                        <span className={`px-2 py-0.5 rounded font-medium ${r.verification_status === 'VERIFIED_OFFICIAL' ? 'bg-emerald-50 text-emerald-800' : 'bg-amber-50 text-amber-800'}`}>
                          {r.verification_status || r.data_source}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
