import { Link } from 'react-router-dom';
import { api } from '../api';
import type { DashboardData, MetaResponse } from '../types';
import { ErrorState, LoadingState, ProgressBar, useAsync } from '../components/Common';
import { ChallengeCard } from '../components/ChallengeCard';
import { DifficultyBadge, StatusBadge } from '../components/StatusBadge';
import {
  IconArrowRight,
  IconAward,
  IconCheckCircle,
  IconFlame,
  IconReview,
  IconShield,
  IconTimer,
} from '../components/Icons';

const STATUS_LABEL: Record<string, string> = {
  not_started: 'Siap dimasak',
  in_progress: 'Sedang berjalan',
  solved: 'Selesai',
  walkthrough_open: 'Walkthrough terbuka',
};

export function DashboardPage() {
  const dash = useAsync<DashboardData>(() => api.get('/dashboard'), []);
  const meta = useAsync<MetaResponse>(() => api.get('/meta'), []);

  if (dash.loading) return <LoadingState label="Menyiapkan dapur belajar…" />;
  if (dash.error || !dash.data) {
    return <ErrorState detail={dash.error ?? undefined} onRetry={dash.reload} />;
  }

  const d = dash.data;
  const t = d.totals;
  const next = d.continue;
  const ringStyle = { '--pct': `${Math.min(100, t.completion_percent)}%` } as React.CSSProperties;

  return (
    <div className="page dashboard">
      <section className="hero card">
        <div className="hero-glow" aria-hidden />
        <div className="hero-copy">
          <p className="eyebrow">
            <IconFlame size={15} /> Dapur LKS · {meta.data?.tagline ?? 'Masak skill cyber, satu hari satu challenge.'}
          </p>
          <h1>
            Selamat datang di <span className="accent-text">dapur</span> belajar keamanan siber.
          </h1>
          <p className="hero-sub">
            {meta.data?.principle ?? 'Belajar sampai paham, bukan sekadar dapat flag.'} Setiap challenge adalah satu
            hidangan: baca resepnya, olah bahannya, sajikan flag, lalu tulis refleksi dan mitigasinya.
          </p>
          <div className="hero-actions">
            <Link to={`/challenge/${next.id}`} className="btn btn-primary btn-lg">
              {next.progress.status === 'not_started' ? 'Mulai misi' : 'Lanjutkan misi'} · Hari {next.day}
              <IconArrowRight size={18} />
            </Link>
            <Link to="/katalog" className="btn btn-ghost btn-lg">
              Lihat katalog 30 hari
            </Link>
          </div>
        </div>
        <div className="hero-side" aria-label="Ringkasan progres">
          <div className="ring-wrap" style={ringStyle}>
            <div className="ring" role="img" aria-label={`Progres penyelesaian ${t.completion_percent}%`}>
              <div className="ring-inner">
                <strong>{t.completion_percent}%</strong>
                <span>tuntas</span>
              </div>
            </div>
          </div>
          <div className="hero-stats">
            <div className="mini-stat">
              <span className="ms-label">Skor terkumpul</span>
              <strong>
                {t.score}
                <small> / {t.max_score}</small>
              </strong>
            </div>
            <div className="mini-stat">
              <span className="ms-label">Selesai · Walkthrough</span>
              <strong>
                {t.solved}
                <small> · {t.walkthrough_open}</small>
              </strong>
            </div>
            <div className="mini-stat">
              <span className="ms-label">Hari belajar aktif</span>
              <strong>
                {t.study_days}
                <small> hari</small>
              </strong>
            </div>
          </div>
        </div>
      </section>

      <section className="stat-strip" aria-label="Statistik ringkas">
        <div className="stat-tile card">
          <span className="st-icon st-green">
            <IconCheckCircle size={19} />
          </span>
          <div>
            <strong>{t.solved}</strong>
            <span>Challenge selesai</span>
          </div>
        </div>
        <div className="stat-tile card">
          <span className="st-icon st-amber">
            <IconTimer size={19} />
          </span>
          <div>
            <strong>{t.in_progress}</strong>
            <span>Sedang berjalan</span>
          </div>
        </div>
        <div className="stat-tile card">
          <span className="st-icon st-blue">
            <IconAward size={19} />
          </span>
          <div>
            <strong>{t.score}</strong>
            <span>Poin diperoleh</span>
          </div>
        </div>
        <Link to="/review" className="stat-tile card stat-link">
          <span className="st-icon st-purple">
            <IconReview size={19} />
          </span>
          <div>
            <strong>{t.review_due}</strong>
            <span>Perlu ditinjau</span>
          </div>
          <IconArrowRight size={17} />
        </Link>
      </section>

      <div className="dash-grid">
        <section className="panel card today-panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">Fokus berikutnya</p>
              <h2>
                {next.progress.status === 'in_progress'
                  ? 'Lanjutkan misi yang sedang berjalan'
                  : next.progress.status === 'walkthrough_open'
                    ? 'Tuntaskan refleksi challenge ini'
                    : `Hari ${next.day}: ${next.title}`}
              </h2>
            </div>
            <StatusBadge status={next.progress.status} />
          </div>
          <p className="muted">{next.subtitle}</p>
          <div className="today-meta">
            <span className="chip">{next.domain}</span>
            <DifficultyBadge difficulty={next.difficulty} />
            <span className="chip">± {next.estimated_minutes} menit</span>
            <span className="chip">{next.runtime.label}</span>
          </div>
          <div className="today-bar">
            <div className="today-progress">
              <span className="ms-label">Hari {next.day} dari 30</span>
              <ProgressBar value={(next.day / 30) * 100} label="Posisi hari dalam rencana 30 hari" />
            </div>
            <Link to={`/challenge/${next.id}`} className="btn btn-primary">
              Buka challenge <IconArrowRight size={16} />
            </Link>
          </div>
          {next.runtime.type === 'guided' ? (
            <div className="inline-note note-info">
              <IconShield size={16} />
              <span>
                Simulasi offline + panduan VM opsional — bukan VM Windows/Linux nyata yang dijalankan otomatis.
              </span>
            </div>
          ) : null}
        </section>

        <section className="panel card domains-panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">Peta kompetensi</p>
              <h2>Progres per domain</h2>
            </div>
            <Link to="/skill" className="text-link">
              Peta lengkap <IconArrowRight size={15} />
            </Link>
          </div>
          <ul className="domain-list">
            {d.domains.map((item) => {
              const done = item.solved + item.walkthrough_open;
              return (
                <li key={item.domain}>
                  <div className="domain-row">
                    <span className="domain-name">{item.domain}</span>
                    <span className="domain-count">
                      {done}/{item.total} tuntas · {item.score} poin
                    </span>
                  </div>
                  <ProgressBar
                    value={(done / item.total) * 100}
                    tone={done === item.total ? 'green' : 'amber'}
                    label={`Progres ${item.domain}`}
                  />
                </li>
              );
            })}
          </ul>
        </section>
      </div>

      <section className="panel card">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Peta 30 hari</p>
            <h2>Perjalanan belajarmu</h2>
          </div>
          <div className="legend" aria-label="Legenda status">
            <span>
              <i className="lg lg-solved" /> Selesai
            </span>
            <span>
              <i className="lg lg-progress" /> Berjalan
            </span>
            <span>
              <i className="lg lg-open" /> Walkthrough
            </span>
            <span>
              <i className="lg lg-idle" /> Belum
            </span>
          </div>
        </div>
        <ol className="daily-grid">
          {d.daily_grid.map((day) => (
            <li key={day.day}>
              <Link
                to={`/challenge/${day.challenge_id}`}
                className={`day-tile day-${day.status}`}
                title={`Hari ${day.day}: ${day.title} — ${STATUS_LABEL[day.status]}`}
                aria-label={`Hari ${day.day}: ${day.title}, status ${STATUS_LABEL[day.status]}`}
              >
                <span className="day-num">{String(day.day).padStart(2, '0')}</span>
                <span className="day-state" aria-hidden>
                  {day.status === 'solved' ? '✓' : day.status === 'walkthrough_open' ? '↗' : day.status === 'in_progress' ? '•' : ''}
                </span>
                <span className="day-tooltip" role="presentation">
                  <strong>Hari {day.day}</strong>
                  {day.title}
                  <em>{STATUS_LABEL[day.status]}</em>
                </span>
              </Link>
            </li>
          ))}
        </ol>
      </section>

      {d.recent.length > 0 ? (
        <section className="section-block">
          <div className="section-head">
            <div>
              <p className="eyebrow">Aktivitas terakhir</p>
              <h2>Baru-baru ini kamu buka</h2>
            </div>
          </div>
          <div className="card-grid">
            {d.recent.map((challenge) => (
              <ChallengeCard key={challenge.id} challenge={challenge} />
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}
