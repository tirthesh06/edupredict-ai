import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { GraduationCap, Brain, Sparkles, Bookmark, Award } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { KpiCard, LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function StudentDashboardPage() {
  const [profile, setProfile] = useState(null);
  const [savedCount, setSavedCount] = useState(0);
  const [predCount, setPredCount] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/students/me/profile').catch(() => ({ data: null })),
      api.get('/colleges/saved/list').catch(() => ({ data: [] })),
      api.get('/predictions/history').catch(() => ({ data: [] })),
    ])
      .then(([p, s, pr]) => {
        setProfile(p.data);
        setSavedCount(s.data?.length || 0);
        setPredCount(pr.data?.length || 0);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <DashboardLayout title="Student Dashboard"><LoadingSpinner /></DashboardLayout>;

  return (
    <DashboardLayout title="Student Dashboard">
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <KpiCard title="Entrance Exam" value={profile?.entrance_exam || 'MHT CET'} subtitle={`Score: ${profile?.entrance_score || 0}`} icon={Award} accent="blue" />
          <KpiCard title="All India / State Rank" value={profile?.entrance_rank?.toLocaleString() || 'N/A'} subtitle={`Category: ${profile?.category || 'OPEN'}`} icon={GraduationCap} accent="navy" />
          <KpiCard title="Saved Colleges" value={savedCount} subtitle="Shortlisted Options" icon={Bookmark} accent="emerald" />
          <KpiCard title="Predictions Run" value={predCount} subtitle="ML Inference History" icon={Brain} accent="indigo" />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link to="/student/prediction" className="p-5 bg-navy-900 text-white rounded-xl hover:bg-navy-800 transition-colors">
            <Brain className="w-6 h-6 text-blue-400 mb-2" />
            <h3 className="text-sm font-bold">Check Admission Probability</h3>
            <p className="text-xs text-slate-300 mt-1">Run ML prediction using your score, rank &amp; category.</p>
          </Link>
          <Link to="/student/recommendations" className="p-5 bg-white border border-slate-200 rounded-xl hover:border-blue-400 transition-colors">
            <Sparkles className="w-6 h-6 text-blue-600 mb-2" />
            <h3 className="text-sm font-bold text-navy-900">View Dream / Target / Safe</h3>
            <p className="text-xs text-slate-500 mt-1">Personalized college &amp; branch recommendations.</p>
          </Link>
          <Link to="/student/compare" className="p-5 bg-white border border-slate-200 rounded-xl hover:border-blue-400 transition-colors">
            <GraduationCap className="w-6 h-6 text-emerald-600 mb-2" />
            <h3 className="text-sm font-bold text-navy-900">Compare Colleges</h3>
            <p className="text-xs text-slate-500 mt-1">Side-by-side fees, NIRF, placements &amp; cutoffs.</p>
          </Link>
        </div>

        {profile && (
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900 mb-3">My Counselling Summary</h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
              <div><span className="text-slate-500">Preferred Branch</span><p className="font-bold text-navy-900 mt-0.5">{profile.preferred_branch}</p></div>
              <div><span className="text-slate-500">Home State</span><p className="font-bold text-navy-900 mt-0.5">{profile.home_state}</p></div>
              <div><span className="text-slate-500">Annual Budget</span><p className="font-bold text-navy-900 mt-0.5">INR {profile.annual_budget?.toLocaleString()}</p></div>
              <div><span className="text-slate-500">Hostel Required</span><p className="font-bold text-navy-900 mt-0.5">{profile.hostel_required ? 'Yes' : 'No'}</p></div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
