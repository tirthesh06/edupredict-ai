import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { UserPlus } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import api from '../../services/api';

export default function ConsultantStudentRegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    mobile_number: '',
    date_of_birth: '2007-06-15',
    entrance_exam: 'MHT CET',
    entrance_score: 96.5,
    entrance_rank: 4200,
    category: 'OPEN',
    gender: 'Male',
    home_state: 'Maharashtra',
    preferred_state: 'Maharashtra',
    preferred_city: 'Pune',
    preferred_branch: 'Computer Engineering',
    annual_budget: 200000,
    hostel_required: true,
    placement_preference: 'High Package',
  });
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      const res = await api.post('/students', {
        ...form,
        entrance_score: Number(form.entrance_score),
        entrance_rank: Number(form.entrance_rank),
        annual_budget: Number(form.annual_budget),
      });
      navigate(`/consultant/students/${res.data.id}`);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to register student.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout title="Student Registration">
      <form onSubmit={handleSubmit} className="max-w-4xl bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-5">
        <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
          <UserPlus className="w-5 h-5 text-blue-600" />
          <h2 className="text-base font-bold text-navy-900">Register New Student Profile</h2>
        </div>

        {error && <p className="text-xs text-red-600 font-medium bg-red-50 p-3 rounded-lg">{error}</p>}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
            <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" placeholder="e.g. Rohan Patil" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Email *</label>
            <input type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" placeholder="rohan@example.com" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Mobile Number</label>
            <input value={form.mobile_number} onChange={(e) => setForm({ ...form, mobile_number: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" placeholder="+91-98XXXXXXXX" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Date of Birth</label>
            <input type="date" value={form.date_of_birth} onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Exam</label>
            <select value={form.entrance_exam} onChange={(e) => setForm({ ...form, entrance_exam: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>MHT CET</option>
              <option>JEE Main</option>
              <option>JEE Advanced</option>
              <option>NEET</option>
              <option>CUET</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Score / Percentile</label>
            <input type="number" step="0.01" required value={form.entrance_score} onChange={(e) => setForm({ ...form, entrance_score: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrance Rank</label>
            <input type="number" min="1" required value={form.entrance_rank} onChange={(e) => setForm({ ...form, entrance_rank: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Reservation Category</label>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>OPEN</option>
              <option>OBC</option>
              <option>EWS</option>
              <option>SC</option>
              <option>ST</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Gender</label>
            <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>Male</option>
              <option>Female</option>
              <option>Other</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Home State</label>
            <input required value={form.home_state} onChange={(e) => setForm({ ...form, home_state: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred State</label>
            <input value={form.preferred_state} onChange={(e) => setForm({ ...form, preferred_state: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred City</label>
            <input value={form.preferred_city} onChange={(e) => setForm({ ...form, preferred_city: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Branch *</label>
            <input required value={form.preferred_branch} onChange={(e) => setForm({ ...form, preferred_branch: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Annual Budget (INR)</label>
            <input type="number" step="10000" value={form.annual_budget} onChange={(e) => setForm({ ...form, annual_budget: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Placement Preference</label>
            <select value={form.placement_preference} onChange={(e) => setForm({ ...form, placement_preference: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
              <option>High Package</option>
              <option>Core Engineering</option>
              <option>Research</option>
              <option>Balanced</option>
            </select>
          </div>
        </div>

        <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
          <input type="checkbox" checked={form.hostel_required} onChange={(e) => setForm({ ...form, hostel_required: e.target.checked })} />
          Hostel Required
        </label>

        <button type="submit" disabled={saving} className="px-6 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold">
          {saving ? 'Saving Student...' : 'Save Student Profile'}
        </button>
      </form>
    </DashboardLayout>
  );
}
