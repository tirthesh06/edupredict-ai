import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Save, Brain } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function ConsultantStudentProfilePage() {
  const { id } = useParams();
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [savedMsg, setSavedMsg] = useState('');

  useEffect(() => {
    api.get(`/students/${id}`)
      .then((res) => setStudent(res.data))
      .finally(() => setLoading(false));
  }, [id]);

  const handleUpdate = async (e) => {
    e.preventDefault();
    await api.put(`/students/${id}`, {
      entrance_score: Number(student.entrance_score),
      entrance_rank: Number(student.entrance_rank),
      preferred_branch: student.preferred_branch,
      annual_budget: Number(student.annual_budget),
      category: student.category,
    });
    setSavedMsg('Profile updated in database.');
    setTimeout(() => setSavedMsg(''), 3000);
  };

  if (loading) return <DashboardLayout title="Student Profile"><LoadingSpinner /></DashboardLayout>;
  if (!student) return <DashboardLayout title="Student Profile"><p className="text-sm text-slate-500">Student not found.</p></DashboardLayout>;

  return (
    <DashboardLayout title={`Student Profile: ${student.full_name}`}>
      <div className="max-w-3xl space-y-6">
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-slate-100">
            <div>
              <h2 className="text-lg font-bold text-navy-900">{student.full_name}</h2>
              <p className="text-xs text-slate-500">{student.email} • {student.mobile_number}</p>
            </div>
            <Link to="/consultant/prediction" className="px-4 py-2 rounded-lg bg-blue-600 text-white text-xs font-semibold flex items-center gap-1.5">
              <Brain className="w-4 h-4" /> Run Prediction
            </Link>
          </div>

          <form onSubmit={handleUpdate} className="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Entrance Exam</label>
              <input disabled value={student.entrance_exam} className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg bg-slate-50" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Category</label>
              <select value={student.category} onChange={(e) => setStudent({ ...student, category: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
                <option>OPEN</option>
                <option>OBC</option>
                <option>EWS</option>
                <option>SC</option>
                <option>ST</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Score / Percentile</label>
              <input type="number" step="0.01" value={student.entrance_score} onChange={(e) => setStudent({ ...student, entrance_score: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Rank</label>
              <input type="number" value={student.entrance_rank} onChange={(e) => setStudent({ ...student, entrance_rank: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Preferred Branch</label>
              <input value={student.preferred_branch} onChange={(e) => setStudent({ ...student, preferred_branch: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Annual Budget (INR)</label>
              <input type="number" value={student.annual_budget} onChange={(e) => setStudent({ ...student, annual_budget: e.target.value })} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
            </div>
            <div className="sm:col-span-2 flex items-center gap-3">
              <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-xs font-semibold flex items-center gap-1.5">
                <Save className="w-3.5 h-3.5" /> Update Student
              </button>
              {savedMsg && <span className="text-xs text-emerald-700 font-medium">{savedMsg}</span>}
            </div>
          </form>
        </div>
      </div>
    </DashboardLayout>
  );
}
