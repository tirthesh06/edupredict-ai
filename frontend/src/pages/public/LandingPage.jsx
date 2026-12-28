import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Brain, Database, Sparkles, ShieldCheck, BarChart3, GraduationCap, MapPin, CheckCircle2, AlertTriangle } from 'lucide-react';
import PublicLayout from '../../layouts/PublicLayout';
import api from '../../services/api';

export default function LandingPage() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.get('/analytics/overview').then((res) => setStats(res.data?.kpis)).catch(() => {});
  }, []);

  return (
    <PublicLayout>
      {/* Hero */}
      <section className="bg-gradient-to-b from-navy-900 via-navy-800 to-navy-900 text-white py-20 px-4">
        <div className="max-w-6xl mx-auto text-center">
          <span className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-blue-500/20 border border-blue-400/30 text-blue-200 text-xs font-semibold mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            Academic Research Platform • Official &amp; Transparent Analytics
          </span>
          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight max-w-4xl mx-auto">
            A Distributed Admission Consulting Analytics Platform for Indian Students
          </h1>
          <p className="mt-5 text-base sm:text-lg text-slate-300 max-w-3xl mx-auto leading-relaxed">
            Explore verified Indian higher-education institutions, historical MHT-CET CAP cutoffs, and data-driven Dream / Target / Safe recommendations across Student, Consultant, and Admin portals.
          </p>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/login"
              className="px-6 py-3 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold text-sm flex items-center gap-2 shadow-lg transition-colors"
            >
              Sign In to Portal
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/register"
              className="px-6 py-3 rounded-lg bg-white/10 hover:bg-white/20 text-white font-semibold text-sm border border-white/20 transition-colors"
            >
              Create Account
            </Link>
          </div>
        </div>
      </section>

      {/* Live Database Metrics Strip */}
      <section className="py-8 bg-slate-50 border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <p className="text-2xl font-extrabold text-navy-900">{stats ? stats.total_colleges.toLocaleString() : '—'}</p>
            <p className="text-xs text-slate-500 mt-1">Institutions Indexed</p>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <p className="text-2xl font-extrabold text-blue-600">{stats ? stats.total_cutoff_records.toLocaleString() : '—'}</p>
            <p className="text-xs text-slate-500 mt-1">Cutoff Records (Official + Demo)</p>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <p className="text-2xl font-extrabold text-navy-900">35 / 36</p>
            <p className="text-xs text-slate-500 mt-1">Maharashtra Districts Covered</p>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <p className="text-2xl font-extrabold text-navy-900">30 / 36</p>
            <p className="text-xs text-slate-500 mt-1">Indian States &amp; UTs Covered</p>
          </div>
        </div>
      </section>

      {/* Core Modules */}
      <section className="py-16 px-4 max-w-6xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900">Platform Capabilities &amp; Data Transparency</h2>
          <p className="text-sm text-slate-600 mt-2">Built with React, FastAPI, SQLAlchemy/PostgreSQL, Machine Learning, and Apache Spark architecture.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[
            { icon: MapPin, title: 'Maharashtra & India Directory', desc: 'Includes 794 official Maharashtra Engineering, Pharmacy, UGC Autonomous & INI colleges alongside 2,306 official pan-India institutions.' },
            { icon: BarChart3, title: 'Verified MHT-CET Cutoffs', desc: '22,654 verified official MHT-CET CAP cutoff records (2022–2024 Engineering & 2024 Pharmacy) with round, category & quota filters.' },
            { icon: Sparkles, title: 'Dream / Target / Safe Engine', desc: 'Transparent college shortlisting respecting exam scale, category cutoffs, budget, and hostel constraints without guaranteeing admission.' },
            { icon: Brain, title: 'ML Prediction Models', desc: 'Logistic Regression, Decision Tree, Random Forest & Gradient Boosting pipelines trained on clearly labelled SYNTHETIC_DEMO outcome data.' },
            { icon: ShieldCheck, title: 'Role-Based Security', desc: 'Strict JWT + Bcrypt authentication for Student, Consultant, and Admin portals with backend RBAC enforcement.' },
            { icon: GraduationCap, title: 'PDF & CSV Reports', desc: 'Downloadable student admission reports, college comparisons, and cutoff analytics with source provenance.' },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div key={card.title} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center mb-4">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="text-base font-bold text-navy-900">{card.title}</h3>
                <p className="text-sm text-slate-600 mt-2 leading-relaxed">{card.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Data Authenticity & JoSAA Honest Status */}
      <section className="py-12 bg-slate-50 border-y border-slate-200 px-4">
        <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-base font-bold text-navy-900 flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
              Verified Official Sources Integrated
            </h3>
            <ul className="mt-3 space-y-2 text-xs text-slate-600 list-disc pl-5">
              <li>Maharashtra State CET Cell (2022–2024 Engineering &amp; 2024 Pharmacy CAP Cutoffs)</li>
              <li>University Grants Commission (1,821 Approved Autonomous Colleges across 26 states)</li>
              <li>Ministry of Education / DoHE (124 Institutions of National Importance)</li>
            </ul>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-base font-bold text-navy-900 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-600" />
              Honest Data Availability Disclosure
            </h3>
            <p className="mt-3 text-xs text-slate-600 leading-relaxed">
              JoSAA (IIT/NIT/IIIT/GFTI) opening &amp; closing rank portals require interactive ASP.NET postbacks and currently show <strong>0 official imported rows</strong> until manually exported. Missing official fees and placement salaries are displayed as <strong>Not Published</strong> rather than estimated.
            </p>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="py-14 px-4 max-w-4xl mx-auto">
        <h2 className="text-2xl font-bold text-navy-900 text-center mb-8">Frequently Asked Questions</h2>
        <div className="space-y-4">
          {[
            { q: 'Are official records separated from demonstration data?', a: 'Yes. Every record carries a provenance tag (VERIFIED_OFFICIAL, OFFICIAL_BUT_PARTIAL, or SYNTHETIC_DEMO) so official data is never mixed with synthetic data.' },
            { q: 'Does EduPredict AI guarantee college admission?', a: 'No. Predictions and Dream/Target/Safe tiers are statistical estimates and never guarantee seat allotment.' },
          ].map((item) => (
            <div key={item.q} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
              <h3 className="text-sm font-bold text-navy-900">{item.q}</h3>
              <p className="text-xs text-slate-600 mt-1.5">{item.a}</p>
            </div>
          ))}
        </div>
      </section>
    </PublicLayout>
  );
}
