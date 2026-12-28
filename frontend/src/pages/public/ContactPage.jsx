import React, { useState } from 'react';
import { CheckCircle2, Info } from 'lucide-react';
import PublicLayout from '../../layouts/PublicLayout';
import BrandLogo from '../../components/BrandLogo';

export default function ContactPage() {
  const [form, setForm] = useState({ name: '', email: '', subject: '', message: '' });
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <PublicLayout>
      <div className="max-w-4xl mx-auto px-4 py-14">
        <div className="mb-8">
          <BrandLogo subtitle="Academic Research Inquiry" />
          <h1 className="text-3xl font-bold text-navy-900 mt-4">Contact EduPredict AI</h1>
          <p className="text-slate-600 mt-2 text-sm">
            Submit an inquiry regarding academic collaboration, official dataset integration, or platform feedback.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-12 gap-8">
          <div className="md:col-span-5 bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4 h-fit">
            <h2 className="text-base font-bold text-navy-900 flex items-center gap-2">
              <Info className="w-4 h-4 text-blue-600" />
              Contact Information Notice
            </h2>
            <p className="text-xs text-slate-600 leading-relaxed">
              No public institutional email address, phone number, or physical office address is configured for this local/academic deployment. Please use the inquiry form to record your message.
            </p>
          </div>

          <div className="md:col-span-7 bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            {submitted ? (
              <div className="text-center py-8">
                <CheckCircle2 className="w-10 h-10 text-emerald-600 mx-auto mb-2" />
                <h3 className="font-bold text-navy-900">Inquiry Recorded</h3>
                <p className="text-xs text-slate-500 mt-1">Thank you, {form.name}. Your message has been logged.</p>
                <button
                  onClick={() => { setSubmitted(false); setForm({ name: '', email: '', subject: '', message: '' }); }}
                  className="mt-4 px-4 py-2 rounded-lg bg-slate-100 text-xs font-semibold text-navy-900"
                >
                  Send Another Message
                </button>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
                  <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Your Name" className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Email Address *</label>
                  <input required type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Subject *</label>
                  <input required value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} placeholder="Dataset / Research Inquiry" className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Message *</label>
                  <textarea required rows={4} value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} placeholder="Write your message..." className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg" />
                </div>
                <button type="submit" className="px-5 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold transition-colors">
                  Submit Inquiry
                </button>
              </form>
            )}
          </div>
        </div>
      </div>
    </PublicLayout>
  );
}
