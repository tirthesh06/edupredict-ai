import React, { useState, useEffect } from 'react';
import { Save, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function StudentProfilePage() {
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
      full_name: profile.full_name,
      mobile_number: profile.mobile_number,
      home_state: profile.home_state,
      preferred_state: profile.preferred_state,
      preferred_city: profile.preferred_city,
      annual_budget: Number(profile.annual_budget),
      hostel_required: profile.hostel_required,
    });
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  if (loading) return <DashboardLayout title="My Profile"><LoadingSpinner /></DashboardLayout>;
  if (!profile) return <DashboardLayout title="My Profile"><p className="text-sm text-slate-500">Profile not found.</p></DashboardLayout>;

  return (
    <DashboardLayout title="My Profile">
      <form onSubmit={handleSave} className="max-w-3xl bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
            <input value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Mobile Number</label>
            <input value={profile.mobile_number || ''} onChange={(e) => setProfile({ ...profile, mobile_number: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Home State</label>
            <input value={profile.home_state} onChange={(e) => setProfile({ ...profile, home_state: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred City</label>
            <input value={profile.preferred_city || ''} onChange={(e) => setProfile({ ...profile, preferred_city: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Annual Budget (INR)</label>
            <input type="number" value={profile.annual_budget} onChange={(e) => setProfile({ ...profile, annual_budget: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
        </div>
        <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
          <input type="checkbox" checked={profile.hostel_required} onChange={(e) => setProfile({ ...profile, hostel_required: e.target.checked })} />
          Require Campus Hostel
        </label>
        <div className="flex items-center gap-3">
          <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold flex items-center gap-1.5">
            <Save className="w-3.5 h-3.5" /> Save Profile
          </button>
          {saved && <span className="text-xs text-emerald-700 flex items-center gap-1"><CheckCircle2 className="w-4 h-4" /> Saved!</span>}
        </div>
      </form>
    </DashboardLayout>
  );
}
