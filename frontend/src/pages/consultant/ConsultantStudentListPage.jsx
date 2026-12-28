import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Search, UserPlus, Eye, Trash2 } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner, EmptyState } from '../../components/UI';
import api from '../../services/api';

export default function ConsultantStudentListPage() {
  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState('');
  const [exam, setExam] = useState('ALL');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get(`/students?search=${encodeURIComponent(search)}&exam=${encodeURIComponent(exam)}&page=${page}&limit=12`)
      .then((res) => setStudents(res.data.items || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [exam, page]);

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete student "${name}"?`)) return;
    await api.delete(`/students/${id}`);
    load();
  };

  return (
    <DashboardLayout title="Student Directory">
      <div className="space-y-5">
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && load()}
              placeholder="Search students..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <select value={exam} onChange={(e) => setExam(e.target.value)} className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white">
            <option value="ALL">All Exams</option>
            <option>MHT CET</option>
            <option>JEE Main</option>
            <option>JEE Advanced</option>
            <option>NEET</option>
            <option>CUET</option>
          </select>
          <button onClick={load} className="px-4 py-2 rounded-lg bg-slate-100 text-navy-900 text-sm font-semibold">Search</button>
          <Link to="/consultant/students/new" className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-semibold flex items-center gap-1.5">
            <UserPlus className="w-4 h-4" /> Add Student
          </Link>
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : students.length === 0 ? (
          <EmptyState />
        ) : (
          <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 uppercase text-slate-500">
                <tr>
                  <th className="p-3.5">Student</th>
                  <th className="p-3.5">Exam</th>
                  <th className="p-3.5">Score</th>
                  <th className="p-3.5">Rank</th>
                  <th className="p-3.5">Category</th>
                  <th className="p-3.5">Preferred Branch</th>
                  <th className="p-3.5">Budget</th>
                  <th className="p-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {students.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50">
                    <td className="p-3.5">
                      <p className="font-bold text-navy-900">{s.full_name}</p>
                      <p className="text-[11px] text-slate-500">{s.email}</p>
                    </td>
                    <td className="p-3.5">{s.entrance_exam}</td>
                    <td className="p-3.5">{s.entrance_score}</td>
                    <td className="p-3.5 font-semibold">{s.entrance_rank.toLocaleString()}</td>
                    <td className="p-3.5">{s.category}</td>
                    <td className="p-3.5">{s.preferred_branch}</td>
                    <td className="p-3.5">INR {s.annual_budget.toLocaleString()}</td>
                    <td className="p-3.5 text-right space-x-2">
                      <Link to={`/consultant/students/${s.id}`} className="inline-flex p-1.5 rounded bg-slate-100 hover:bg-blue-50 text-navy-900">
                        <Eye className="w-3.5 h-3.5" />
                      </Link>
                      <button onClick={() => handleDelete(s.id, s.full_name)} className="inline-flex p-1.5 rounded bg-red-50 hover:bg-red-100 text-red-600">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
