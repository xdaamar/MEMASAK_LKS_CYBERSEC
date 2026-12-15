import { Link } from 'react-router-dom';
import { api } from '../api';
import type { SkillsBucket, SkillsResponse } from '../types';
import { ErrorState, LoadingState, ProgressBar, useAsync } from '../components/Common';
import { IconArrowRight, IconAward } from '../components/Icons';

function BucketCard({ bucket, showChallenges = false }: { bucket: SkillsBucket; showChallenges?: boolean }) {
  const done = bucket.solved + bucket.walkthrough_open;
  return (
    <article className="card skill-card">
      <div className="skill-head">
        <div>
          <h3>{bucket.name}</h3>
          <p className="muted">
            {bucket.solved} selesai · {bucket.walkthrough_open} lewat walkthrough · {bucket.in_progress} berjalan ·{' '}
            {bucket.not_started} belum
          </p>
        </div>
        <span className="mastery-num">{bucket.mastery_percent}%</span>
      </div>
      <ProgressBar
        value={bucket.mastery_percent}
        tone={bucket.mastery_percent === 100 ? 'green' : 'amber'}
        label={`Penguasaan ${bucket.name}`}
      />
      <div className="skill-foot">
        <span>
          {done}/{bucket.total} tuntas · {bucket.independent_solved} tanpa hint
        </span>
      </div>
      {showChallenges ? (
        <ul className="bucket-list">
          {bucket.challenges.map((ch) => (
            <li key={ch.id}>
              <Link to={`/challenge/${ch.id}`}>
                <span className="bl-day">{String(ch.day).padStart(2, '0')}</span>
                <span className="bl-title">{ch.title}</span>
                <span className={`bl-status st-${ch.status}`} aria-label={ch.status} />
              </Link>
            </li>
          ))}
        </ul>
      ) : null}
    </article>
  );
}

export function SkillsPage() {
  const skills = useAsync<SkillsResponse>(() => api.get('/skills'), []);
  if (skills.loading) return <LoadingState label="Menghitung peta skill…" />;
  if (skills.error || !skills.data) return <ErrorState detail={skills.error ?? undefined} onRetry={skills.reload} />;

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Peta skill</p>
          <h1>Lihat kompetensi yang sudah matang dan yang masih mentah.</h1>
          <p className="page-sub">
            Penguasaan dihitung dari challenge berstatus selesai (termasuk yang sempat memakai hint atau walkthrough).
            Angka “tanpa hint” menunjukkan challenge yang kamu selesaikan mandiri.
          </p>
        </div>
        <div className="head-action">
          <IconAward size={26} />
          <span>{skills.data.skills.filter((s) => s.solved === s.total).length} skill dikuasai penuh</span>
        </div>
      </header>

      <section className="section-block">
        <div className="section-head">
          <h2>Domain</h2>
          <p className="muted">Sepuluh rumpun kompetensi utama.</p>
        </div>
        <div className="skills-grid">
          {skills.data.domains.map((bucket) => (
            <BucketCard key={bucket.name} bucket={bucket} />
          ))}
        </div>
      </section>

      <section className="section-block">
        <div className="section-head">
          <h2>Kategori teknis</h2>
          <p className="muted">Pemetaan ke kategori runtime dan laporan.</p>
        </div>
        <div className="skills-grid two">
          {skills.data.categories.map((bucket) => (
            <BucketCard key={bucket.name} bucket={bucket} showChallenges />
          ))}
        </div>
      </section>

      <section className="section-block">
        <div className="section-head">
          <h2>Daftar skill spesifik</h2>
          <p className="muted">Keterampilan yang dilatih di satu atau lebih challenge.</p>
        </div>
        <div className="card skill-tags">
          {skills.data.skills.map((s) => (
            <Link key={s.skill} to={`/challenge/${s.challenge_ids[0]}`} className={`skill-tag ${s.solved > 0 ? 'learned' : ''}`}>
              <span>{s.skill}</span>
              <em>
                {s.solved}/{s.total}
              </em>
              <IconArrowRight size={13} />
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
