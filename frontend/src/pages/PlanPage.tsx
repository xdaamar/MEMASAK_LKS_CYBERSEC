import { Link } from 'react-router-dom';
import { api } from '../api';
import type { PlanResponse } from '../types';
import { ErrorState, LoadingState, useAsync } from '../components/Common';
import { DifficultyBadge, StatusBadge } from '../components/StatusBadge';
import { IconArrowRight, IconCheck } from '../components/Icons';

export function PlanPage() {
  const plan = useAsync<PlanResponse>(() => api.get('/plan'), []);

  if (plan.loading) return <LoadingState label="Menyusun rencana 30 hari…" />;
  if (plan.error || !plan.data) return <ErrorState detail={plan.error ?? undefined} onRetry={plan.reload} />;

  const weeks = plan.data.weeks;
  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Rencana belajar</p>
          <h1>30 hari terstruktur, lima minggu bertema.</h1>
          <p className="page-sub">
            Setiap hari punya satu challenge inti, fokus pembelajaran, dan pengayaan opsional. Kerjakan berurutan agar
            fondasi terbangun; ulangi lab tanpa hint untuk mengunci pemahaman.
          </p>
        </div>
        <div className="head-action">
          <span className="big-count">{plan.data.current_day}</span>
          <span>hari aktif saat ini</span>
        </div>
      </header>

      <p className="inline-note note-info">{plan.data.note}</p>

      {weeks.map((week) => {
        const days = plan.data!.days.filter((d) => d.week === week);
        const done = days.filter((d) => ['solved', 'walkthrough_open'].includes(d.challenge.progress.status)).length;
        return (
          <section key={week} className="week-block">
            <div className="week-head">
              <h2>Minggu {week}</h2>
              <span className="muted">
                {done}/{days.length} tuntas · {days[0].challenge.domain} → {days[days.length - 1].challenge.domain}
              </span>
            </div>
            <div className="plan-grid">
              {days.map((day) => {
                const c = day.challenge;
                const isCurrent = day.day === plan.data!.current_day;
                return (
                  <article key={day.day} className={`plan-card card ${isCurrent ? 'is-current' : ''}`}>
                    <div className="plan-top">
                      <span className="day-pill small">
                        <small>HARI</small>
                        <strong>{String(day.day).padStart(2, '0')}</strong>
                      </span>
                      <StatusBadge status={c.progress.status} compact />
                    </div>
                    <p className="eyebrow">{c.domain}</p>
                    <h3>{c.title}</h3>
                    <p className="plan-focus">{day.focus}</p>
                    <div className="plan-meta">
                      <DifficultyBadge difficulty={c.difficulty} />
                      <span className="meta-text">± {day.estimated_minutes} mnt</span>
                      <span className="meta-text">{c.base_points} poin</span>
                    </div>
                    <div className="plan-enrich">
                      <strong>Pengayaan:</strong> {day.enrichment}
                    </div>
                    <Link to={`/challenge/${c.id}`} className="btn btn-ghost btn-sm plan-link">
                      {c.progress.status === 'solved' ? (
                        <>
                          <IconCheck size={15} /> Lihat kembali
                        </>
                      ) : (
                        <>
                          {isCurrent ? 'Mulai sekarang' : 'Buka challenge'} <IconArrowRight size={15} />
                        </>
                      )}
                    </Link>
                  </article>
                );
              })}
            </div>
          </section>
        );
      })}
    </div>
  );
}
