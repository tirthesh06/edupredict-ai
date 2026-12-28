import React, { useState, useEffect } from 'react';
import { Download, FileText } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import api from '../../services/api';

const REPORT_TYPES = [
  'Student Admission Report',
  'College Comparison Report',
  'Cutoff Analytics Report',
  'Platform Analytics Report',
];

export default function ReportsPage() {
  const [history, setHistory] = useState([]);
  const [downloading, setDownloading] = useState('');

  const loadHistory = () => {
    api.get('/reports').then((res) => setHistory(res.data || []));
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const downloadReport = async (reportType, format) => {
    setDownloading(`${reportType}-${format}`);
    try {
      const res = await api.post(
        '/reports/generate',
        { report_type: reportType, format },
        { responseType: 'blob' }
      );
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `edupredict_${reportType.toLowerCase().replace(/\s+/g, '_')}.${format.toLowerCase()}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      loadHistory();
    } finally {
      setDownloading('');
    }
  };

  return (
    <DashboardLayout title="Reports & Data Export">
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {REPORT_TYPES.map((rt) => (
            <div key={rt} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-lg bg-blue-50 text-blue-600">
                  <FileText className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-navy-900">{rt}</h3>
                  <p className="text-xs text-slate-500">Includes dataset metadata &amp; disclaimer</p>
                </div>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => downloadReport(rt, 'PDF')}
                  disabled={downloading === `${rt}-PDF`}
                  className="px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold hover:bg-navy-800 flex items-center gap-1"
                >
                  <Download className="w-3.5 h-3.5" />
                  PDF
                </button>
                <button
                  onClick={() => downloadReport(rt, 'CSV')}
                  disabled={downloading === `${rt}-CSV`}
                  className="px-3 py-1.5 rounded-lg border border-slate-300 bg-white text-navy-900 text-xs font-semibold hover:bg-slate-50 flex items-center gap-1"
                >
                  <Download className="w-3.5 h-3.5" />
                  CSV
                </button>
              </div>
            </div>
          ))}
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h3 className="text-sm font-bold text-navy-900 mb-3">Generated Report History</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                <tr>
                  <th className="p-3">Title</th>
                  <th className="p-3">Type</th>
                  <th className="p-3">Format</th>
                  <th className="p-3">Generated At</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {history.map((h) => (
                  <tr key={h.id}>
                    <td className="p-3 font-semibold text-navy-900">{h.title}</td>
                    <td className="p-3">{h.report_type}</td>
                    <td className="p-3 font-semibold text-blue-600">{h.format}</td>
                    <td className="p-3 text-slate-500">{new Date(h.created_at).toLocaleString()}</td>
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
