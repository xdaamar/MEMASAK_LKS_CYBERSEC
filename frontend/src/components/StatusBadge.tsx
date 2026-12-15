import type { Difficulty, Status } from '../types';
import { IconCheckCircle, IconEyeOff, IconUnlock } from './Icons';

export function StatusBadge({ status, compact = false }: { status: Status; compact?: boolean }) {
  const map: Record<Status, { label: string; short: string; icon: JSX.Element }> = {
    not_started: { label: 'Belum dimulai', short: 'Siap dimasak', icon: <span className="dot" aria-hidden /> },
    in_progress: { label: 'Sedang berjalan', short: 'Lanjutkan', icon: <span className="dot dot-pulse" aria-hidden /> },
    solved: { label: 'Selesai', short: 'Selesai', icon: <IconCheckCircle size={15} /> },
    walkthrough_open: { label: 'Walkthrough terbuka', short: 'Belajar', icon: <IconUnlock size={15} /> },
  };
  const item = map[status];
  return (
    <span className={`badge badge-status status-${status}`} title={item.label}>
      {item.icon}
      <span>{compact ? item.short : item.label}</span>
    </span>
  );
}

export function DifficultyBadge({ difficulty }: { difficulty: Difficulty }) {
  const label: Record<Difficulty, string> = { easy: 'Mudah', medium: 'Menengah', hard: 'Sulit' };
  const bars: Record<Difficulty, number> = { easy: 1, medium: 2, hard: 3 };
  return (
    <span className={`badge badge-difficulty diff-${difficulty}`} title={`Tingkat kesulitan: ${label[difficulty]}`}>
      <span className="diff-bars" aria-hidden>
        {[1, 2, 3].map((n) => (
          <i key={n} className={n <= bars[difficulty] ? 'on' : ''} />
        ))}
      </span>
      <span>{label[difficulty]}</span>
    </span>
  );
}

export function RuntimeBadge({ type, label }: { type: string; label: string }) {
  return (
    <span className={`badge badge-runtime rt-${type}`} title={label}>
      {type === 'guided' ? <IconEyeOff size={14} /> : null}
      <span>{label}</span>
    </span>
  );
}
