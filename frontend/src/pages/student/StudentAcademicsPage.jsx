import React, { useState, useEffect } from 'react';
import { Save, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function StudentAcademicsPage() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.get('/students/me/profile')
      .then((res) => setProfile(res.data))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    await api.put('/students/me/profile', {
      entrance_exam: profile.entrance_exam,
      entrance_score: Number(profile.entrance_score),
      entrance_rank: Number(profile.entrance_rank),
      category: profile.category,
      preferred_branch: profile.preferred_branch,
      tenth_percentage: Number(profile.tenth_percentage),
      twelfth_percentage: Number(profile.twelfth_percentage),
    });
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  if (loading) return <DashboardLayout title="Academic & Exam Details"><LoadingSpinner /></DashboardLayout>;
  if (!profile) return <DashboardLayout title="Academic & Exam Details"><p className="text-sm text-slate-500">Profile not found.</p></DashboardLayout>;

  return (
    <DashboardLayout title="Academic & Entrance Exam Details">
      <form onSubmit={handleSave} className="max-w-3xl bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Examination</label>
            <select value={profile.entrance_exam} onChange={(e) => setProfile({ ...profile, entrance_exam: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>MHT CET</option>
              <option>JEE Main</option>
              <option>JEE Advanced</option>
              <option>NEET</option>
              <option>CUET</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Reservation Category</label>
            <select value={profile.category} onChange={(e) => setProfile({ ...profile, category: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>OPEN</option>
              <option>OBC</option>
              <option>EWS</option>
              <option>SC</option>
              <option>ST</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Score / Percentile</label>
            <input type="number" step="0.01" value={profile.entrance_score} onChange={(e) => setProfile({ ...profile, entrance_score: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Rank</label>
            <input type="number" value={profile.entrance_rank} onChange={(e) => setProfile({ ...profile, entrance_rank: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">10th Percentage (%)</label>
            <input type="number" step="0.1" value={profile.tenth_percentage} onChange={(e) => setProfile({ ...profile, tenth_percentage: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">12th Percentage (%)</label>
            <input type="number" step="0.1" value={profile.twelfth_percentage} onChange={(e) => setProfile({ ...profile, twelfth_percentage: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Branch / Course</label>
            <input value={profile.preferred_branch} onChange={(e) => setProfile({ ...profile, preferred_branch: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button type="submit" className="px-4 py-2 rounded-lg bg-blue-600 text-white text-xs font-semibold flex items-center gap-1.5">
            <Save className="w-3.5 h-3.5" /> Save Academic Details
          </button>
          {saved && <span className="text-xs text-emerald-700 flex items-center gap-1"><CheckCircle2 className="w-4 h-4" /> Updated!</span>}
        </div>
      </form>
    </DashboardLayout>
  );
}
