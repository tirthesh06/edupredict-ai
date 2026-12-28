import React, { useState, useEffect } from 'react';
import { Play, Server, Cpu } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function AdminAnalyticsPage() {
  const [overview, setOverview] = useState(null);
  const [mlData, setMlData] = useState(null);
  const [sparkData, setSparkData] = useState(null);
  const [runningSpark, setRunningSpark] = useState(false);
  const [trainingMl, setTrainingMl] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadAll = () => {
    setLoading(true);
    Promise.all([
      api.get('/analytics/overview'),
      api.get('/ml/models/metrics'),
      api.get('/spark/jobs'),
    ])
      .then(([ov, ml, sp]) => {
        setOverview(ov.data);
        setMlData(ml.data);
        setSparkData(sp.data);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleRunSpark = async () => {
    setRunningSpark(true);
    try {
      const res = await api.post('/spark/jobs/run');
      setSparkData((prev) => ({ ...prev, latest_report: res.data.report }));
    } finally {
      setRunningSpark(false);
    }
  };

  const handleRetrainMl = async () => {
    setTrainingMl(true);
    try {
      await api.post('/ml/train');
      setTimeout(loadAll, 2500);
    } finally {
      setTrainingMl(false);
    }
  };

  if (loading) return <DashboardLayout title="Analytics & Apache Spark"><LoadingSpinner /></DashboardLayout>;

  const latestSpark = sparkData?.latest_report;

  return (
    <DashboardLayout title="Analytics & Apache Spark Engine">
      <div className="space-y-6">
        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900 mb-4">State-Wise Student Distribution</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={overview?.state_distribution || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="state" tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip cursor={{ fill: 'rgba(148, 163, 184, 0.15)' }} />
                  <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900 mb-4">ML Model Performance Comparison (ROC-AUC &amp; F1)</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={mlData?.models || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="display_name" tick={{ fontSize: 10 }} />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                  <Tooltip cursor={{ fill: 'rgba(148, 163, 184, 0.15)' }} />
                  <Legend />
                  <Bar dataKey="roc_auc" name="ROC-AUC" fill="#2563eb" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="f1_score" name="F1 Score" fill="#10b981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Apache Spark Monitoring */}
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div className="flex items-center gap-2">
              <Server className="w-5 h-5 text-blue-600" />
              <h3 className="text-base font-bold text-navy-900">Apache Spark Distributed Processing &amp; Graph Analytics</h3>
            </div>
            <div className="flex gap-2">
              <button
                onClick={handleRetrainMl}
                disabled={trainingMl}
                className="px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-slate-900 hover:bg-slate-50 text-xs font-semibold flex items-center gap-1.5"
              >
                <Cpu className="w-3.5 h-3.5" />
                {trainingMl ? 'Training...' : 'Retrain ML Models'}
              </button>
              <button
                onClick={handleRunSpark}
                disabled={runningSpark}
                className="px-3.5 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold flex items-center gap-1.5"
              >
                <Play className="w-3.5 h-3.5" />
                {runningSpark ? 'Running Spark Job...' : 'Execute Spark Pipeline'}
              </button>
            </div>
          </div>

          {latestSpark ? (
            <div className="space-y-4 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-slate-500">Spark Execution Status</span>
                  <p className={`font-bold mt-1 ${latestSpark.overall_status === 'COMPLETED' ? 'text-emerald-700' : 'text-amber-700'}`}>
                    {latestSpark.overall_status}
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-slate-500">Records Processed</span>
                  <p className="font-bold text-navy-900 mt-1">{(latestSpark.records_processed || 0).toLocaleString()}</p>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-slate-500">Graph Analytics Engine</span>
                  <p className="font-bold text-navy-900 mt-1">NetworkX ({latestSpark.graph_analytics?.nodes || 0} nodes, {latestSpark.graph_analytics?.edges || 0} edges)</p>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-slate-500">Execution Time</span>
                  <p className="font-bold text-navy-900 mt-1">{latestSpark.execution_time_sec}s</p>
                </div>
              </div>

              {latestSpark.reason && (
                <div className="p-3.5 rounded-lg bg-amber-50 border border-amber-200 text-amber-900">
                  <p className="font-semibold">Honest Environment Telemetry:</p>
                  <p className="mt-1">{latestSpark.reason}</p>
                  {latestSpark.install_instructions && (
                    <ul className="mt-2 list-disc pl-5 space-y-0.5">
                      {latestSpark.install_instructions.map((inst, i) => <li key={i}>{inst}</li>)}
                    </ul>
                  )}
                </div>
              )}
            </div>
          ) : (
            <p className="text-xs text-slate-500">Click "Execute Spark Pipeline" to run PySpark SQL/MLlib &amp; NetworkX Graph Analytics.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
