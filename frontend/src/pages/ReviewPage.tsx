import { useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import type { ReviewItem, ReviewResponse } from '../types';
import { EmptyState, ErrorState, LoadingState, formatDateTime, useAsync } from '../components/Common';
import { useToast } from '../components/Toast';
import { StatusBadge } from '../components/StatusBadge';
import { IconArrowRight, IconCheck, IconReview } from '../components/Icons';

const REASON_LABEL: Record<string, { label: string; tone: string }> = {
  reflection_pending: { label: 'Refleksi belum ditulis', tone: 'amber' },
  flagged_for_review: { label: 'Ditandai untuk diulang', tone: 'purple' },
  retry_recommended: { label: 'Disarankan ulang tanpa hint', tone: 'blue' },
};

export function ReviewPage() {
  const review = useAsync<ReviewResponse>(() => api.get('/review'), []);
  const { notify } = useToast();
  const [busyId, setBusyId] = useState<string | null>(null);

  const markReviewed = async (item: ReviewItem) => {
    setBusyId(item.challenge.id);
    try {
      await api.post(`/challenges/${item.challenge.id}/reflection`, {
        answers: item.reflection.answers,
        needs_review: false,
        mark_reviewed: true,
      });
      notify(`${item.challenge.title} ditandai sudah ditinjau.`, 'success');
      review.reload();
    } catch (err) {
      notify(err instanceof Error ? err.message : 'Gagal menandai review.', 'error');
    } finally {
      setBusyId(null);
    }
  };

  if (review.loading) return <LoadingState label="Memuat antrean review…" />;
  if (review.error || !review.data) return <ErrorState detail={review.error ?? undefined} onRetry={review.reload} />;

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Antrean review</p>
          <h1>Belajar sampai paham, bukan sekadar dapat flag.</h1>
          <p className="page-sub">
            Challenge dengan refleksi tertunda, tanda “untuk diulang”, atau yang diselesaikan dengan hint/walkthrough
            muncul di sini sampai kamu menandainya sudah ditinjau.
          </p>
        </div>
        <div className="head-action">
          <IconReview size={26} />
          <span>{review.data.count} item perlu perhatian</span>
        </div>
      </header>

      {review.data.items.length === 0 ? (
        <EmptyState
          title="Belum ada yang perlu diulang. Kerja bagus!"
          detail="Selesaikan challenge dan tulis refleksi debrief; item yang perlu ditinjau akan muncul di sini."
        />
      ) : (
        <div className="review-list">
          {review.data.items.map((item) => {
            const c = item.challenge;
            const reflection = item.reflection;
            return (
              <article key={c.id} className="card review-card">
                <div className="review-top">
                  <span className="day-pill small">
                    <small>HARI</small>
                    <strong>{String(c.day).padStart(2, '0')}</strong>
                  </span>
                  <div>
                    <p className="eyebrow">{c.domain}</p>
                    <h3>
                      <Link to={`/challenge/${c.id}`}>{c.title}</Link>
                    </h3>
                  </div>
                  <StatusBadge status={c.progress.status} />
                </div>
                <div className="chip-row">
                  {item.reasons.map((reason) => {
                    const meta = REASON_LABEL[reason] ?? { label: reason, tone: 'amber' };
                    return (
                      <span key={reason} className={`reason-chip tone-${meta.tone}`}>
                        {meta.label}
                      </span>
                    );
                  })}
                </div>
                {reflection.answers.some((a) => a.trim()) ? (
                  <div className="review-answers">
                    <h4>Catatan refleksi terakhirmu</h4>
                    <p>{reflection.answers.filter((a) => a.trim()).join(' · ')}</p>
                  </div>
                ) : null}
                <div className="review-meta">
                  <span>
                    Skor: <strong>{c.progress.score}</strong> poin · Hint: {c.progress.hints_unlocked}/{c.progress.hints_total}
                    {c.progress.reviewed_at ? ` · Ditinjau ${formatDateTime(c.progress.reviewed_at)}` : ''}
                  </span>
                </div>
                <div className="review-actions">
                  <Link to={`/challenge/${c.id}`} className="btn btn-ghost btn-sm">
                    Buka challenge <IconArrowRight size={15} />
                  </Link>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => markReviewed(item)}
                    disabled={busyId === c.id}
                  >
                    <IconCheck size={15} /> {busyId === c.id ? 'Menyimpan…' : 'Tandai sudah ditinjau'}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
