import { Link } from 'react-router-dom';
import type { ChallengeSummary } from '../types';
import { IconArrowRight, IconCheck } from './Icons';
import { DifficultyBadge, RuntimeBadge, StatusBadge } from './StatusBadge';

export function ChallengeCard({ challenge }: { challenge: ChallengeSummary }) {
  const p = challenge.progress;
  return (
    <article className={`challenge-card card status-border-${p.status}`}>
      <div className="cc-top">
        <span className="day-pill" aria-label={`Hari ${challenge.day}`}>
          <small>HARI</small>
          <strong>{String(challenge.day).padStart(2, '0')}</strong>
        </span>
        <div className="cc-badges">
          <DifficultyBadge difficulty={challenge.difficulty} />
          <StatusBadge status={p.status} compact />
        </div>
      </div>
      <div className="cc-body">
        <p className="eyebrow">{challenge.domain}</p>
        <h3>
          <Link to={`/challenge/${challenge.id}`} className="cc-link">
            {challenge.title}
          </Link>
        </h3>
        <p className="cc-sub">{challenge.subtitle}</p>
        <div className="chip-row">
          {challenge.skills.slice(0, 3).map((skill) => (
            <span className="chip" key={skill}>
              {skill}
            </span>
          ))}
        </div>
      </div>
      <div className="cc-foot">
        <div className="cc-meta">
          <RuntimeBadge type={challenge.runtime.type} label={challenge.runtime.label} />
          <span className="meta-text">± {challenge.estimated_minutes} mnt</span>
        </div>
        <div className="cc-score">
          {p.status === 'solved' ? (
            <span className="score-earned" title="Skor diperoleh">
              <IconCheck size={14} /> {p.score} poin
            </span>
          ) : (
            <span className="muted">{challenge.base_points} poin</span>
          )}
          <Link to={`/challenge/${challenge.id}`} className="icon-link" aria-label={`Buka ${challenge.title}`}>
            <IconArrowRight size={17} />
          </Link>
        </div>
      </div>
    </article>
  );
}
