import React from 'react';

export default function PageHeader({ eyebrow, title, subtitle, aside, className = '' }) {
  return (
    <div className={`page-head ${className}`}>
      <div className="min-w-0 flex-1">
        <div className="eyebrow flex items-center gap-2"><span className="inline-block w-5 h-[2px] bg-[#d9a441] rounded-full" />{eyebrow}</div>
        <h2 className="display text-2xl sm:text-3xl font-bold text-[#0e3b2c] mt-1.5">{title}</h2>
        {subtitle && <p className="text-sm text-[#65776c] mt-1.5 leading-relaxed max-w-2xl">{subtitle}</p>}
      </div>
      {aside && <div className="shrink-0">{aside}</div>}
    </div>
  );
}
