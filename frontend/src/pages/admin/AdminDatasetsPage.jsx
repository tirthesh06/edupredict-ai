import React, { useState, useEffect } from 'react';
import { Database, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function AdminDatasetsPage() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/datasets')
      .then((res) => setDatasets(res.data || []))
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout title="Admission Dataset Management">
      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="space-y-4">
          <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 text-xs text-blue-900">
            <strong>Data Provenance Policy:</strong> Synthetic demonstration datasets are explicitly tagged as <code>SYNTHETIC_DEMO</code> and separated from verified official JoSAA / MHT-CET / MCC / NTA releases.
          </div>

          <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                <tr>
                  <th className="p-3.5">Dataset Name</th>
                  <th className="p-3.5">Exam Coverage</th>
                  <th className="p-3.5">Source</th>
                  <th className="p-3.5">Year</th>
                  <th className="p-3.5">Records</th>
                  <th className="p-3.5">Missing / Dupes</th>
                  <th className="p-3.5">Quality</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {datasets.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50">
                    <td className="p-3.5 font-bold text-navy-900 flex items-center gap-2">
                      <Database className="w-4 h-4 text-blue-600" />
                      {d.name}
                    </td>
                    <td className="p-3.5">{d.exam_type}</td>
                    <td className="p-3.5">{d.source}</td>
                    <td className="p-3.5">{d.academic_year}</td>
                    <td className="p-3.5 font-semibold">{d.record_count.toLocaleString()}</td>
                    <td className="p-3.5">{d.missing_values} / {d.duplicate_records}</td>
                    <td className="p-3.5">
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-semibold">
                        <CheckCircle2 className="w-3 h-3" /> {d.quality_score}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
