import React, { useState, useEffect } from 'react';
import { Bookmark, Sparkles, Check } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { DisclaimerBanner, TierBadge, LoadingSpinner, EmptyState } from '../../components/UI';
import api from '../../services/api';

export default function CollegeRecommendationsPage() {
  const [params, setParams] = useState({
    entrance_exam: 'MHT CET',
    score: 97.5,
    rank: 3500,
    category: 'OPEN',
    gender: 'Male',
    home_state: 'Maharashtra',
    preferred_branch: 'Computer Engineering',
    preferred_state: 'Maharashtra',
    budget: 250000,
    hostel_required: true,
    placement_preference: 'High Package',
  });
  const [data, setData] = useState(null);
  const [activeTab, setActiveTab] = useState('target');
  const [loading, setLoading] = useState(false);
  const [savedIds, setSavedIds] = useState(new Set());

  const fetchRecs = async () => {
    setLoading(true);
    try {
      const res = await api.post('/recommendations/colleges', {
        ...params,
        score: Number(params.score),
        rank: Number(params.rank),
        budget: Number(params.budget),
      });
      setData(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecs();
  }, []);

  const handleSave = async (collegeId) => {
    await api.post('/colleges/saved', { college_id: collegeId, notes: 'Saved from Recommendations' });
    setSavedIds((prev) => new Set([...prev, collegeId]));
  };

  const currentList = data ? data[activeTab] || [] : [];

  return (
    <DashboardLayout title="Personalized College Recommendations">
      <div className="space-y-6">
        <DisclaimerBanner />

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 items-end">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Exam</label>
            <select
              value={params.entrance_exam}
              onChange={(e) => setParams({ ...params, entrance_exam: e.target.value })}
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
            <label className="block text-xs font-semibold text-slate-600 mb-1">Rank</label>
            <input
              type="number"
              value={params.rank}
              onChange={(e) => setParams({ ...params, rank: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Category</label>
            <select
              value={params.category}
              onChange={(e) => setParams({ ...params, category: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              <option>OPEN</option>
              <option>OBC</option>
              <option>EWS</option>
              <option>SC</option>
              <option>ST</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Branch</label>
            <input
              type="text"
              value={params.preferred_branch}
              onChange={(e) => setParams({ ...params, preferred_branch: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Budget (INR)</label>
            <input
              type="number"
              value={params.budget}
              onChange={(e) => setParams({ ...params, budget: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <button
            onClick={fetchRecs}
            className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold flex items-center justify-center gap-2"
          >
            <Sparkles className="w-4 h-4" />
            Update
          </button>
        </div>

        {/* Tier Tabs */}
        <div className="flex gap-2 border-b border-slate-200 pb-2">
          {[
            { key: 'dream', label: `Dream Colleges (${data?.dream?.length || 0})` },
            { key: 'target', label: `Target Colleges (${data?.target?.length || 0})` },
            { key: 'safe', label: `Safe Colleges (${data?.safe?.length || 0})` },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
                activeTab === tab.key
                  ? 'bg-navy-900 text-white'
                  : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : currentList.length === 0 ? (
          <EmptyState title="No colleges in this tier" description="Try adjusting your rank, category, or budget filter." />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {currentList.map((col) => (
              <div key={`${col.college_id}-${col.branch}`} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col justify-between">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-navy-900">{col.college_name}</h3>
                      <p className="text-xs text-slate-500">{col.city}, {col.state} • {col.institution_type}</p>
                    </div>
                    <TierBadge tier={col.tier} />
                  </div>

                  <div className="mt-4 grid grid-cols-3 gap-2 text-xs bg-slate-50 p-3 rounded-lg border border-slate-100">
                    <div>
                      <span className="text-slate-500">Branch</span>
                      <p className="font-semibold text-navy-900 truncate">{col.branch}</p>
                    </div>
                    <div>
                      <span className="text-slate-500">2025 Closing Rank</span>
                      <p className="font-semibold text-navy-900">{col.closing_rank_2025.toLocaleString()}</p>
                    </div>
                    <div>
                      <span className="text-slate-500">Est. Probability</span>
                      <p className="font-bold text-blue-600">{col.admission_probability}%</p>
                    </div>
                    <div>
                      <span className="text-slate-500">Tuition Fees</span>
                      <p className="font-semibold text-navy-900">INR {col.tuition_fees.toLocaleString()}</p>
                    </div>
                    <div>
                      <span className="text-slate-500">Placement</span>
                      <p className="font-semibold text-navy-900">{col.placement_rate}% ({col.avg_package_lpa} LPA)</p>
                    </div>
                    <div>
                      <span className="text-slate-500">NIRF Rank</span>
                      <p className="font-semibold text-navy-900">#{col.nirf_ranking || 'N/A'}</p>
                    </div>
                  </div>

                  <p className="mt-3 text-xs text-slate-600 leading-relaxed">{col.reason}</p>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                  <span className="text-[11px] text-slate-400">Source: {col.data_source}</span>
                  <button
                    onClick={() => handleSave(col.college_id)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 ${
                      savedIds.has(col.college_id)
                        ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                        : 'bg-slate-100 hover:bg-blue-50 text-navy-900'
                    }`}
                  >
                    {savedIds.has(col.college_id) ? <Check className="w-3.5 h-3.5" /> : <Bookmark className="w-3.5 h-3.5" />}
                    {savedIds.has(col.college_id) ? 'Saved' : 'Save College'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
