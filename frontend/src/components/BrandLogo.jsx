import React from 'react';

export default function BrandLogo({ compact = false, darkBg = false, subtitle = null }) {
  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <svg className="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none" aria-hidden="true">
        <rect width="40" height="40" rx="10" fill={darkBg ? '#1D4ED8' : '#0B192C'} />
        <path d="M20 8L32 14L20 20L8 14L20 8Z" fill="#60A5FA" />
        <path d="M13 18.5V25.5C13 27.5 16.1 29.5 20 29.5C23.9 29.5 27 27.5 27 25.5V18.5L20 22L13 18.5Z" fill="#DBEAFE" />
        <rect x="29" y="15.5" width="2" height="9" rx="1" fill="#93C5FD" />
      </svg>
      {!compact && (
        <div className="leading-tight whitespace-nowrap">
          <span className={`block text-base font-extrabold tracking-tight ${darkBg ? 'text-white' : 'text-slate-900'}`}>
            EduPredict <span className="text-blue-600">AI</span>
          </span>
          {subtitle && (
            <span className={`hidden sm:block text-[10px] font-semibold uppercase tracking-wider ${darkBg ? 'text-blue-200' : 'text-slate-600'}`}>
              {subtitle}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
