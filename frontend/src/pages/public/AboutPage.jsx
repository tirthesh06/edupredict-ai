import React from 'react';
import PublicLayout from '../../layouts/PublicLayout';

export default function AboutPage() {
  return (
    <PublicLayout>
      <div className="max-w-5xl mx-auto px-4 py-14 space-y-8">
        <div>
          <h1 className="text-3xl font-bold text-navy-900">About EduPredict AI</h1>
          <p className="mt-3 text-sm text-slate-600 leading-relaxed">
            EduPredict AI is an academic research platform designed to bring structured, source-traceable admission analytics to Indian students and admission consultants across Engineering, Pharmacy, Medical, and Central University pathways.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h2 className="text-base font-bold text-navy-900 mb-3">Data Source Transparency</h2>
            <ul className="space-y-2 text-xs text-slate-600 list-disc pl-5">
              <li>Official Maharashtra CET Cell CAP cutoffs (2022–2024 Engineering &amp; 2024 Pharmacy).</li>
              <li>Official UGC Autonomous Colleges directory (2026) and DoHE Institutions of National Importance (2025).</li>
              <li>Missing fees, placements, and uncollected JoSAA/MCC cutoffs are explicitly marked <em>Not Published</em>.</li>
              <li>ML admission probability models are trained on clearly labelled <code>SYNTHETIC_DEMO</code> outcome records.</li>
            </ul>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h2 className="text-base font-bold text-navy-900 mb-3">Technology &amp; Security</h2>
            <ul className="space-y-2 text-xs text-slate-600 list-disc pl-5">
              <li><strong>Frontend:</strong> React 18, Vite, Tailwind CSS, React Router (36 routes), Recharts, Dark/Light theme tokens.</li>
              <li><strong>Backend:</strong> Python FastAPI, Pydantic, SQLAlchemy ORM, Alembic migrations, ReportLab PDF/CSV export.</li>
              <li><strong>Security:</strong> Bcrypt password hashing, JWT Bearer auth, strict role-based access control (Student, Consultant, Admin).</li>
              <li><strong>Limitations:</strong> Local Apache Spark execution requires JDK 17 + PySpark; not all ~45,000 Indian colleges are covered.</li>
            </ul>
          </div>
        </div>
      </div>
    </PublicLayout>
  );
}
