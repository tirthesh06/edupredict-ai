import React, { useState } from 'react';
import { Brain, CheckCircle2, Sparkles } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { DisclaimerBanner, TierBadge, LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function AdmissionPredictionPage() {
  const [form, setForm] = useState({
    entrance_exam: 'MHT CET',
    score: 98.45,
    rank: 2150,
    category: 'OPEN',
    gender: 'Male',
    home_state: 'Maharashtra',
    preferred_branch: 'Computer Engineering',
    preferred_location: 'Pune',
    budget: 200000,
    hostel_required: true,
    counselling_round: 'Round 1',
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/predictions/admission', {
        ...form,
        score: Number(form.score),
        rank: Number(form.rank),
        budget: Number(form.budget),
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Prediction request failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout title="Admission Prediction Engine">
      <div className="space-y-6">
        <DisclaimerBanner />

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Input Form */}
          <form onSubmit={handlePredict} className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
            <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
              <Brain className="w-5 h-5 text-blue-600" />
              <h2 className="text-base font-bold text-navy-900">Student Exam &amp; Preference Inputs</h2>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Exam</label>
                <select
                  value={form.entrance_exam}
                  onChange={(e) => setForm({ ...form, entrance_exam: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
                >
                  <option>MHT CET</option>
                  <option>JEE Main</option>
                  <option>JEE Advanced</option>
                  <option>NEET</option>
                  <option>CUET</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Category</label>
                <select
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
                >
                  <option>OPEN</option>
                  <option>OBC</option>
                  <option>EWS</option>
                  <option>SC</option>
                  <option>ST</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Score / Percentile</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={form.score}
                  onChange={(e) => setForm({ ...form, score: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">All India / State Rank</label>
                <input
                  type="number"
                  min="1"
                  required
                  value={form.rank}
                  onChange={(e) => setForm({ ...form, rank: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Home State</label>
                <input
                  type="text"
                  required
                  value={form.home_state}
                  onChange={(e) => setForm({ ...form, home_state: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Location</label>
                <input
                  type="text"
                  value={form.preferred_location}
                  onChange={(e) => setForm({ ...form, preferred_location: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Branch / Course</label>
              <input
                type="text"
                required
                value={form.preferred_branch}
                onChange={(e) => setForm({ ...form, preferred_branch: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Annual Budget (INR)</label>
                <input
                  type="number"
                  step="10000"
                  value={form.budget}
                  onChange={(e) => setForm({ ...form, budget: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Counselling Round</label>
                <select
                  value={form.counselling_round}
                  onChange={(e) => setForm({ ...form, counselling_round: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
                >
                  <option>Round 1</option>
                  <option>Round 2</option>
                  <option>Round 3</option>
                </select>
              </div>
            </div>

            <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
              <input
                type="checkbox"
                checked={form.hostel_required}
                onChange={(e) => setForm({ ...form, hostel_required: e.target.checked })}
                className="rounded border-slate-300"
              />
              Hostel Facility Required
            </label>

            {error && <p className="text-xs text-red-600 font-medium">{error}</p>}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold transition-colors"
            >
              {loading ? 'Running ML Inference...' : 'Run Admission Prediction'}
            </button>
          </form>

          {/* Prediction Output */}
          <div className="lg:col-span-7 space-y-5">
            {loading && <LoadingSpinner label="Evaluating trained ML models..." />}

            {!loading && !result && (
              <div className="bg-white border border-slate-200 rounded-xl p-10 text-center text-slate-500">
                <Sparkles className="w-10 h-10 text-blue-500 mx-auto mb-3" />
                <h3 className="text-base font-bold text-navy-900">Ready for ML Prediction</h3>
                <p className="text-xs mt-1">Submit student exam details on the left to compute admission probability and categorized college tiers.</p>
              </div>
            )}

            {!loading && result && (
              <>
                <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                  <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-100">
                    <div>
                      <p className="text-xs font-semibold uppercase text-slate-500">Estimated Admission Probability</p>
                      <p className="text-4xl font-extrabold text-blue-600 mt-1">{result.estimated_admission_probability}%</p>
                    </div>
                    <div className="text-right">
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 text-xs font-semibold border border-emerald-200">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        {result.admission_eligibility}
                      </span>
                      <p className="text-xs text-slate-500 mt-2">
                        Model: <span className="font-semibold text-navy-900">{result.model_version}</span> • Data Year: {result.data_year}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <span className="text-slate-500">Expected Closing Rank Range:</span>
                      <p className="font-bold text-navy-900 mt-0.5">{result.expected_cutoff_range}</p>
                    </div>
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <span className="text-slate-500">Dataset Label:</span>
                      <p className="font-bold text-navy-900 mt-0.5">{result.data_source}</p>
                    </div>
                  </div>

                  <p className="mt-4 text-xs text-slate-700 leading-relaxed bg-blue-50/60 p-3 rounded-lg border border-blue-100">
                    {result.explanation}
                  </p>
                </div>

                {/* Categorized Results */}
                {[
                  { title: 'Safe Colleges', items: result.safe_colleges, tier: 'Safe' },
                  { title: 'Target Colleges', items: result.target_colleges, tier: 'Target' },
                  { title: 'Dream Colleges', items: result.dream_colleges, tier: 'Dream' },
                ].map((group) => (
                  <div key={group.title} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="text-sm font-bold text-navy-900">{group.title}</h3>
                      <TierBadge tier={group.tier} />
                    </div>
                    {group.items.length === 0 ? (
                      <p className="text-xs text-slate-500">No colleges matched in this tier for the current filters.</p>
                    ) : (
                      <div className="space-y-2.5">
                        {group.items.map((c) => (
                          <div key={`${c.college_id}-${c.branch}`} className="p-3 rounded-lg border border-slate-200 bg-slate-50/70 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                            <div>
                              <p className="text-sm font-bold text-navy-900">{c.college_name}</p>
                              <p className="text-xs text-slate-600">{c.branch} • {c.city}, {c.state} • Closing Rank: {c.closing_rank_2025.toLocaleString()}</p>
                              <p className="text-[11px] text-slate-500 mt-1">{c.reason}</p>
                            </div>
                            <div className="text-right shrink-0">
                              <p className="text-sm font-bold text-blue-600">{c.admission_probability}%</p>
                              <p className="text-[11px] text-slate-500">INR {c.tuition_fees.toLocaleString()}/yr</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
