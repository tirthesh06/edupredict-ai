import React, { useState, useEffect } from 'react';
import { Search } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function AdminCollegesPage() {
  const [colleges, setColleges] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [exam, setExam] = useState('ALL');
  const [sourceFilter, setSourceFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get(`/colleges?search=${encodeURIComponent(search)}&exam=${encodeURIComponent(exam)}&source_filter=${encodeURIComponent(sourceFilter)}&limit=50`)
      .then((res) => {
        setColleges(res.data.items || []);
        setTotal(res.data.total || 0);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [exam, sourceFilter]);

  return (
    <DashboardLayout title="College Database Management">
      <div className="space-y-5">
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && load()}
              placeholder="Search college name, city, or branch..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <select value={exam} onChange={(e) => setExam(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
            <option value="ALL">All Exams</option>
            <option>MHT CET</option>
            <option>JEE Main</option>
            <option>JEE Advanced</option>
            <option>NEET</option>
            <option>CUET</option>
          </select>
          <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
            <option value="ALL">All Sources ({total})</option>
            <option value="OFFICIAL">Official UGC / DoHE Only</option>
            <option value="SYNTHETIC_DEMO">Synthetic Demo Only</option>
          </select>
          <button onClick={load} className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold">
            Filter
          </button>
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : (
          <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                <tr>
                  <th className="p-3.5">College</th>
                  <th className="p-3.5">Location</th>
                  <th className="p-3.5">Exam</th>
                  <th className="p-3.5">NIRF</th>
                  <th className="p-3.5">Fees/Yr</th>
                  <th className="p-3.5">Placement</th>
                  <th className="p-3.5">Provenance</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {colleges.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50">
                    <td className="p-3.5">
                      <p className="font-bold text-navy-900">{c.college_name}</p>
                      <p className="text-[11px] text-slate-500">{c.college_code} • {c.institution_type}</p>
                    </td>
                    <td className="p-3.5">{c.city}, {c.state}</td>
                    <td className="p-3.5 font-medium">{c.entrance_exam}</td>
                    <td className="p-3.5 font-bold">{c.nirf_ranking ? `#${c.nirf_ranking}` : 'N/A'}</td>
                    <td className="p-3.5">{c.tuition_fees > 0 ? `INR ${c.tuition_fees.toLocaleString()}` : <span className="text-slate-400">Not published in source</span>}</td>
                    <td className="p-3.5">{c.placement_rate > 0 ? <span className="text-emerald-700 font-semibold">{c.placement_rate}% ({c.avg_package_lpa} LPA)</span> : <span className="text-slate-400">Not published in source</span>}</td>
                    <td className="p-3.5">
                      <span className={`px-2 py-0.5 rounded font-medium ${c.data_source?.startsWith('OFFICIAL') ? 'bg-emerald-50 text-emerald-800' : 'bg-amber-50 text-amber-800'}`}>
                        {c.verification_status || c.data_source}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
