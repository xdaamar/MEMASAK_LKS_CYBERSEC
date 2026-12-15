import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api, ApiError } from '../api';
import type {
  AttemptItem,
  ChallengeDetail,
  HintUnlockResponse,
  LabStatus,
  SubmitResponse,
  SurrenderResponse,
} from '../types';
import {
  ErrorState,
  LoadingState,
  Modal,
  ProgressBar,
  formatBytes,
  formatDateTime,
  formatMinutes,
  useAsync,
} from '../components/Common';
import { useToast } from '../components/Toast';
import { Markdown } from '../components/Markdown';
import { DifficultyBadge, RuntimeBadge, StatusBadge } from '../components/StatusBadge';
import {
  IconAlert,
  IconArrowLeft,
  IconArrowRight,
  IconCheck,
  IconCheckCircle,
  IconCopy,
  IconDownload,
  IconExternal,
  IconEyeOff,
  IconFile,
  IconFlag,
  IconLightbulb,
  IconLock,
  IconNote,
  IconPlay,
  IconReset,
  IconSend,
  IconShield,
  IconStop,
  IconTerminal,
  IconTimer,
  IconUnlock,
  IconXCircle,
} from '../components/Icons';

type TabKey = 'misi' | 'bantuan' | 'debrief' | 'catatan';

interface WalkthroughData {
  walkthrough_md: string;
  unlocked_at: string;
}

interface AttemptsResponse {
  challenge_id: string;
  attempts: AttemptItem[];
}

const TABS: { key: TabKey; label: string; icon: JSX.Element }[] = [
  { key: 'misi', label: 'Misi & Lab', icon: <IconTerminal size={17} /> },
  { key: 'bantuan', label: 'Hint & Walkthrough', icon: <IconLightbulb size={17} /> },
  { key: 'debrief', label: 'Debrief & Refleksi', icon: <IconShield size={17} /> },
  { key: 'catatan', label: 'Catatan', icon: <IconNote size={17} /> },
];

export function ChallengePage() {
  const { cid = '' } = useParams();
  const { notify } = useToast();

  const detailQuery = useAsync<ChallengeDetail>(() => api.get(`/challenges/${cid}`), [cid]);
  const attemptsQuery = useAsync<AttemptsResponse>(() => api.get(`/challenges/${cid}/attempts`), [cid]);
  const detail = detailQuery.data;
  const refresh = detailQuery.reload;
  const refreshAttempts = attemptsQuery.reload;

  const [tab, setTab] = useState<TabKey>('misi');
  const [flagInput, setFlagInput] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitResult, setSubmitResult] = useState<SubmitResponse | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const [labBusy, setLabBusy] = useState(false);
  const [resetOpen, setResetOpen] = useState(false);
  const [surrenderOpen, setSurrenderOpen] = useState(false);
  const [surrenderBusy, setSurrenderBusy] = useState(false);
  const [hintBusy, setHintBusy] = useState<number | null>(null);

  const [walkthrough, setWalkthrough] = useState<WalkthroughData | null>(null);
  const [walkthroughError, setWalkthroughError] = useState<string | null>(null);
  const [walkthroughNonce, setWalkthroughNonce] = useState(0);

  const [answers, setAnswers] = useState<string[]>([]);
  const [needsReview, setNeedsReview] = useState(false);
  const [reflectionBusy, setReflectionBusy] = useState(false);
  const [reflectionSavedAt, setReflectionSavedAt] = useState<string | null>(null);
  const reflectionLoadedFor = useRef<string | null>(null);

  const [noteDraft, setNoteDraft] = useState('');
  const [noteBusy, setNoteBusy] = useState(false);
  const [noteSavedAt, setNoteSavedAt] = useState<string | null>(null);
  const [noteDirty, setNoteDirty] = useState(false);

  const [timerBusy, setTimerBusy] = useState(false);
  const [nowMs, setNowMs] = useState(() => Date.now());

  // Reset semua state lokal ketika pindah challenge.
  useEffect(() => {
    setTab('misi');
    setFlagInput('');
    setSubmitResult(null);
    setSubmitError(null);
    setSurrenderOpen(false);
    setResetOpen(false);
    setWalkthrough(null);
    setWalkthroughError(null);
    setReflectionSavedAt(null);
    reflectionLoadedFor.current = null;
    setNoteDirty(false);
    setNoteSavedAt(null);
  }, [cid]);

  // Sinkronisasi data server -> form lokal (sekali per challenge / setelah tersimpan).
  useEffect(() => {
    if (!detail) return;
    if (reflectionLoadedFor.current !== detail.id) {
      reflectionLoadedFor.current = detail.id;
      const questions = detail.reflection_questions;
      const saved = detail.reflection.answers;
      const initial = Array.from({ length: questions.length }, (_, i) => saved[i] ?? '');
      setAnswers(initial.length > 0 ? initial : saved);
      setNeedsReview(detail.reflection.needs_review || detail.progress.needs_review);
    }
    if (!noteDirty) {
      setNoteDraft(detail.note ?? '');
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [detail]);

  // Muat walkthrough hanya setelah memang dibuka (server-side gate).
  const walkthroughUnlocked = detail?.progress.walkthrough_unlocked ?? false;
  useEffect(() => {
    if (!detail || !walkthroughUnlocked) {
      setWalkthrough(null);
      setWalkthroughError(null);
      return;
    }
    let alive = true;
    setWalkthroughError(null);
    api
      .get<WalkthroughData>(`/challenges/${cid}/walkthrough`)
      .then((data) => {
        if (alive) setWalkthrough({ walkthrough_md: data.walkthrough_md, unlocked_at: data.unlocked_at });
      })
      .catch((err: unknown) => {
        if (alive) setWalkthroughError(err instanceof ApiError ? err.detail : 'Gagal memuat walkthrough.');
      });
    return () => {
      alive = false;
    };
  }, [cid, walkthroughUnlocked, walkthroughNonce]);

  // Timer berjalan: perbarui tampilan tiap detik.
  const timerRunning = detail?.progress.timer.running ?? false;
  useEffect(() => {
    if (!timerRunning) return;
    const id = window.setInterval(() => setNowMs(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [timerRunning]);

  const liveTimerSeconds = useMemo(() => {
    if (!detail) return 0;
    const t = detail.progress.timer;
    if (!t.running || !t.started_at) return t.accumulated_seconds;
    const started = new Date(t.started_at).getTime();
    const extra = Number.isFinite(started) ? Math.max(0, (nowMs - started) / 1000) : 0;
    return t.accumulated_seconds + extra;
  }, [detail, nowMs]);

  const showErrorToast = useCallback(
    (err: unknown, fallback: string) => {
      notify(err instanceof ApiError ? err.detail : err instanceof Error ? err.message : fallback, 'error');
    },
    [notify],
  );

  const handleSubmitFlag = async (event: FormEvent) => {
    event.preventDefault();
    if (!flagInput.trim() || submitting) return;
    setSubmitting(true);
    setSubmitError(null);
    setSubmitResult(null);
    try {
      const res = await api.post<SubmitResponse>(`/challenges/${cid}/submit`, { flag: flagInput });
      setSubmitResult(res);
      if (res.correct) {
        setFlagInput('');
        notify(res.already_solved ? 'Flag benar — challenge ini sudah selesai sebelumnya.' : 'Flag benar! Skor tersimpan.', 'success');
      }
      refresh();
      refreshAttempts();
    } catch (err) {
      setSubmitError(err instanceof ApiError ? err.detail : 'Gagal mengirim flag. Coba lagi.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleLabAction = async (action: 'start' | 'stop' | 'reset') => {
    if (labBusy) return;
    if (action === 'reset') {
      setResetOpen(true);
      return;
    }
    setLabBusy(true);
    try {
      await api.post<LabStatus>(`/challenges/${cid}/lab/${action}`);
      notify(action === 'start' ? 'Lab siap digunakan.' : 'Lab dihentikan.', 'success');
      refresh();
    } catch (err) {
      showErrorToast(err, 'Aksi lab gagal.');
    } finally {
      setLabBusy(false);
    }
  };

  const confirmResetLab = async () => {
    setLabBusy(true);
    try {
      await api.post<LabStatus>(`/challenges/${cid}/lab/reset`, { confirm: true });
      setResetOpen(false);
      notify('Lab direset ke keadaan awal. Progress belajar tidak dihapus.', 'success');
      refresh();
    } catch (err) {
      showErrorToast(err, 'Reset lab gagal.');
    } finally {
      setLabBusy(false);
    }
  };

  const unlockHint = async (level: number) => {
    setHintBusy(level);
    try {
      const res = await api.post<HintUnlockResponse>(`/challenges/${cid}/hints/${level}/unlock`);
      notify(res.already_unlocked ? 'Hint ini sudah terbuka.' : `Hint ${level} terbuka (−${res.cost} poin dari potensi skor).`, 'info');
      refresh();
    } catch (err) {
      showErrorToast(err, 'Gagal membuka hint.');
    } finally {
      setHintBusy(null);
    }
  };

  const confirmSurrender = async () => {
    setSurrenderBusy(true);
    try {
      const res = await api.post<SurrenderResponse>(`/challenges/${cid}/surrender`, { confirm: true });
      setSurrenderOpen(false);
      setWalkthrough({
        walkthrough_md: res.walkthrough_md,
        unlocked_at: res.progress.walkthrough_unlocked_at ?? new Date().toISOString(),
      });
      notify('Walkthrough terbuka. Pelajari langkahnya, lalu tulis refleksi di tab Debrief.', 'info');
      refresh();
    } catch (err) {
      showErrorToast(err, 'Gagal membuka walkthrough.');
    } finally {
      setSurrenderBusy(false);
    }
  };

  const saveReflection = async (opts: { needs_review: boolean; mark_reviewed?: boolean }) => {
    setReflectionBusy(true);
    try {
      await api.post(`/challenges/${cid}/reflection`, {
        answers,
        needs_review: opts.needs_review,
        mark_reviewed: opts.mark_reviewed ?? false,
      });
      setNeedsReview(opts.needs_review);
      setReflectionSavedAt(new Date().toISOString());
      notify(
        opts.mark_reviewed
          ? 'Refleksi disimpan dan challenge ditandai sudah ditinjau.'
          : opts.needs_review
            ? 'Refleksi disimpan. Challenge ditandai untuk diulang.'
            : 'Refleksi tersimpan. Terima kasih sudah berpikir reflektif.',
        'success',
      );
      refresh();
    } catch (err) {
      showErrorToast(err, 'Gagal menyimpan refleksi.');
    } finally {
      setReflectionBusy(false);
    }
  };

  const saveNote = async () => {
    setNoteBusy(true);
    try {
      await api.put(`/challenges/${cid}/notes`, { content: noteDraft });
      setNoteDirty(false);
      setNoteSavedAt(new Date().toISOString());
      notify('Catatan tersimpan.', 'success');
    } catch (err) {
      showErrorToast(err, 'Gagal menyimpan catatan.');
    } finally {
      setNoteBusy(false);
    }
  };

  const timerAction = async (action: 'start' | 'pause' | 'reset') => {
    setTimerBusy(true);
    try {
      await api.post(`/challenges/${cid}/timer`, { action });
      setNowMs(Date.now());
      refresh();
    } catch (err) {
      showErrorToast(err, 'Aksi timer gagal.');
    } finally {
      setTimerBusy(false);
    }
  };

  const copyText = async (text: string, label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      notify(`${label} disalin ke clipboard.`, 'success');
    } catch {
      notify('Gagal menyalin otomatis. Salin manual dari teks yang tampil.', 'error');
    }
  };

  if (detailQuery.loading && !detail) return <LoadingState label="Menyiapkan challenge…" />;
  if (detailQuery.error && !detail) {
    return (
      <div className="page narrow">
        <ErrorState detail={detailQuery.error} onRetry={refresh} />
        <p className="center">
          <Link to="/katalog" className="btn btn-ghost">
            <IconArrowLeft size={16} /> Kembali ke katalog
          </Link>
        </p>
      </div>
    );
  }
  if (!detail) return <ErrorState onRetry={refresh} />;

  const p = detail.progress;
  const lab = detail.lab_status ?? {
    challenge_id: detail.id,
    runtime_type: detail.runtime.type,
    state: 'stopped',
    running: false,
    prepared: false,
    healthy: null,
    host: '127.0.0.1',
    port: null,
    target_url: null,
    exposure: detail.runtime.exposure,
    files: [],
  };
  const isRuntimeService = detail.runtime.type === 'service' || detail.runtime.type === 'binary';
  const isGuided = detail.runtime.type === 'guided';
  const labStarted = isRuntimeService ? lab.running : lab.prepared;
  const attempts = attemptsQuery.data?.attempts ?? [];
  const reflectionUnlocked = p.debrief_unlocked;
  const debriefOpen = reflectionUnlocked;

  return (
    <div className="page challenge-page">
      <div className="crumbs">
        <Link to="/katalog" className="back-link">
          <IconArrowLeft size={16} /> Katalog
        </Link>
        <span className="crumb-sep" aria-hidden>
          /
        </span>
        <span>Hari {detail.day}</span>
        <span className="crumb-sep" aria-hidden>
          /
        </span>
        <span className="muted">{detail.domain}</span>
      </div>

      <header className="challenge-head card">
        <div className="challenge-head-main">
          <div className="ch-topline">
            <span className="day-pill">
              <small>HARI</small>
              <strong>{String(detail.day).padStart(2, '0')}</strong>
            </span>
            <div className="ch-badges">
              <DifficultyBadge difficulty={detail.difficulty} />
              <StatusBadge status={p.status} />
              <RuntimeBadge type={detail.runtime.type} label={detail.runtime.label} />
            </div>
          </div>
          <h1>{detail.title}</h1>
          <p className="ch-sub">{detail.subtitle}</p>
          <div className="chip-row">
            {detail.skills.map((skill) => (
              <span className="chip" key={skill}>
                {skill}
              </span>
            ))}
            <span className="meta-text">± {detail.estimated_minutes} menit</span>
            <span className="meta-text">{detail.base_points} poin dasar</span>
          </div>
          {isGuided ? (
            <div className="inline-note note-warn">
              <IconEyeOff size={17} />
              <span>
                <strong>Simulasi offline + panduan VM opsional</strong> — bukan VM Windows/Linux nyata yang dijalankan
                otomatis. Flag diverifikasi dari simulator deterministik yang disertakan.
              </span>
            </div>
          ) : null}
        </div>
      </header>

      <div className="tabs" role="tablist" aria-label="Bagian challenge">
        {TABS.map((item) => {
          const lockedBadge =
            (item.key === 'debrief' && !debriefOpen) || (item.key === 'bantuan' && !p.walkthrough_unlocked);
          return (
            <button
              key={item.key}
              type="button"
              role="tab"
              id={`tab-${item.key}`}
              aria-selected={tab === item.key}
              aria-controls={`panel-${item.key}`}
              className={`tab-btn ${tab === item.key ? 'active' : ''}`}
              onClick={() => setTab(item.key)}
            >
              {item.icon}
              <span>{item.label}</span>
              {lockedBadge ? <IconLock size={13} /> : null}
              {item.key === 'debrief' && debriefOpen && p.reflection_completed ? (
                <span className="tab-dot" title="Refleksi sudah ditulis" aria-label="Refleksi sudah ditulis" />
              ) : null}
            </button>
          );
        })}
      </div>

      <div className="challenge-layout">
        <div className="challenge-main">
          {/* ---------------- TAB MISI & LAB ---------------- */}
          {tab === 'misi' ? (
            <div role="tabpanel" id="panel-misi" aria-labelledby="tab-misi" className="tab-panel">
              <section className="card panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Brief misi</p>
                    <h2>Tujuan & konteks</h2>
                  </div>
                </div>
                <Markdown source={detail.brief_md} />
                <div className="brief-extras">
                  <div>
                    <h3 className="mini-title">Objektif</h3>
                    <ul className="check-list">
                      {detail.objectives.map((o) => (
                        <li key={o}>
                          <IconCheck size={16} />
                          <span>{o}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h3 className="mini-title">Kriteria sukses</h3>
                    <ul className="bullet-list">
                      {detail.success_criteria.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                    <h3 className="mini-title">Prasyarat</h3>
                    <div className="chip-row">
                      {detail.prerequisites.map((pre) => (
                        <span className="chip" key={pre}>
                          {pre}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="inline-note note-safe">
                  <IconShield size={17} />
                  <span>
                    <strong>Ruang lingkup aman:</strong> {detail.safe_scope}
                  </span>
                </div>
              </section>

              <section className="card panel" aria-labelledby="lab-heading">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Lab lokal</p>
                    <h2 id="lab-heading">Jalankan & unduh bahan</h2>
                  </div>
                  <span className={`lab-state lab-${isRuntimeService ? (lab.running ? 'running' : 'stopped') : lab.prepared ? 'ready' : 'stopped'}`}>
                    <i aria-hidden />
                    {isRuntimeService
                      ? lab.running
                        ? 'Target aktif'
                        : 'Target berhenti'
                      : lab.prepared
                        ? 'Berkas siap'
                        : 'Belum disiapkan'}
                  </span>
                </div>

                <p className="muted">{detail.lab.notes}</p>
                <div className="lab-isolation">
                  <IconShield size={15} /> {detail.runtime_full.isolation}
                </div>

                <div className="lab-controls">
                  {!labStarted ? (
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={() => handleLabAction('start')}
                      disabled={labBusy}
                    >
                      {isRuntimeService ? <IconPlay size={16} /> : <IconDownload size={16} />}
                      {labBusy
                        ? 'Menyiapkan lab…'
                        : isRuntimeService
                          ? 'Mulai lab'
                          : isGuided
                            ? 'Siapkan simulator & berkas'
                            : 'Siapkan & unduh berkas'}
                    </button>
                  ) : (
                    <>
                      {isRuntimeService ? (
                        <button
                          type="button"
                          className="btn btn-ghost"
                          onClick={() => handleLabAction('stop')}
                          disabled={labBusy}
                        >
                          <IconStop size={15} /> {labBusy ? 'Menghentikan…' : 'Hentikan lab'}
                        </button>
                      ) : null}
                      <button
                        type="button"
                        className="btn btn-ghost"
                        onClick={() => handleLabAction('reset')}
                        disabled={labBusy}
                      >
                        <IconReset size={15} /> Reset lab
                      </button>
                    </>
                  )}
                  {lab.state === 'running' && lab.target_url ? (
                    <span className="lab-live">
                      <IconCheckCircle size={15} /> Lab berjalan di loopback
                    </span>
                  ) : null}
                </div>

                {isRuntimeService && lab.target_url && lab.running ? (
                  <div className="target-box">
                    <div className="target-row">
                      <span className="target-label">target_url</span>
                      <code className="target-url" data-testid="target-url">
                        {lab.target_url}
                      </code>
                      <button
                        type="button"
                        className="icon-btn"
                        onClick={() => copyText(lab.target_url ?? '', 'target_url')}
                        aria-label="Salin target_url"
                        title="Salin target_url"
                      >
                        <IconCopy size={16} />
                      </button>
                      {lab.exposure === 'http' ? (
                        <a
                          className="icon-btn"
                          href={lab.target_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label="Buka target di tab baru"
                          title="Buka target di tab baru"
                        >
                          <IconExternal size={16} />
                        </a>
                      ) : null}
                    </div>
                    <p className="target-hint">
                      {detail.runtime.type === 'binary'
                        ? 'Hubungkan klien TCP ke host:port di atas. Kirim payload dari skrip Python socket atau nc.'
                        : 'Gunakan curl, requests, atau browser untuk mengeksplorasi layanan HTTP lokal ini.'}
                    </p>
                  </div>
                ) : null}

                {isRuntimeService && !lab.running ? (
                  <p className="muted small">
                    Tekan <strong>Mulai lab</strong> untuk menjalankan target di <code>127.0.0.1</code> pada port dinamis.
                    Hentikan lab setelah selesai; reset mengembalikan state lab ke awal tanpa menghapus progress belajar.
                  </p>
                ) : null}

                <div className="files-block">
                  <h3 className="mini-title">
                    <IconFile size={16} /> Berkas publik {detail.lab.files.length > 0 ? `(${detail.lab.files.length})` : ''}
                  </h3>
                  {lab.prepared && lab.files.length > 0 ? (
                    <ul className="file-list">
                      {lab.files.map((file) => (
                        <li key={file.name}>
                          <span className="file-icon" aria-hidden>
                            <IconFile size={17} />
                          </span>
                          <span className="file-name">{file.name}</span>
                          <span className="file-size">{formatBytes(file.size)}</span>
                          <a className="btn btn-ghost btn-sm" href={file.download_url} download={file.name}>
                            <IconDownload size={15} /> Unduh
                          </a>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <div className="file-pending">
                      <p className="muted small">
                        {detail.runtime.type === 'guided'
                          ? 'Simulator dan panduan akan tersedia setelah kamu menyiapkan lab.'
                          : 'Berkas akan tersedia setelah lab dijalankan/disiapkan.'}
                      </p>
                      <div className="chip-row">
                        {detail.lab.files.map((name) => (
                          <span className="chip chip-sm" key={name}>
                            {name}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </section>

              <section className="card panel" aria-labelledby="submit-heading">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Verifikasi server-side</p>
                    <h2 id="submit-heading">Kirim flag</h2>
                  </div>
                  <span className="flag-format">{detail.flag.format}</span>
                </div>
                <p className="muted">{detail.flag.description}</p>

                {p.status === 'solved' ? (
                  <div className="result-banner result-success" role="status">
                    <IconCheckCircle size={20} />
                    <div>
                      <strong>Challenge selesai — flag terverifikasi.</strong>
                      <p>
                        Skor terkunci: <strong>{p.score} poin</strong>. Hint yang dibuka setelah solve tidak mengurangi
                        skormu. Jangan lupa menulis refleksi di tab Debrief & Refleksi.
                      </p>
                    </div>
                  </div>
                ) : null}

                {p.status === 'walkthrough_open' && !submitResult?.correct ? (
                  <div className="inline-note note-purple">
                    <IconUnlock size={16} />
                    <span>
                      Mode belajar walkthrough aktif. Kamu tetap bisa mengirim flag untuk verifikasi, tetapi skor
                      challenge ini tetap 0 karena walkthrough sudah dibuka sebelum solve.
                    </span>
                  </div>
                ) : null}

                <form className="flag-form" onSubmit={handleSubmitFlag}>
                  <label htmlFor="flag-input" className="sr-only">
                    Flag
                  </label>
                  <div className="flag-input-wrap">
                    <IconFlag size={18} />
                    <input
                      id="flag-input"
                      data-testid="flag-input"
                      type="text"
                      value={flagInput}
                      onChange={(e) => setFlagInput(e.target.value)}
                      placeholder={detail.flag.format}
                      autoComplete="off"
                      autoCapitalize="off"
                      spellCheck={false}
                      maxLength={256}
                      aria-describedby="flag-help"
                    />
                  </div>
                  <button type="submit" className="btn btn-primary" disabled={submitting || !flagInput.trim()}>
                    <IconSend size={16} /> {submitting ? 'Memverifikasi flag…' : 'Kirim flag'}
                  </button>
                </form>
                <p id="flag-help" className="muted small">
                  Flag diverifikasi di server dengan perbandingan constant-time. Percobaan yang salah dicatat tanpa
                  menyimpan teks flag yang kamu kirim.
                </p>

                {submitError ? (
                  <div className="result-banner result-error" role="alert">
                    <IconAlert size={20} />
                    <div>
                      <strong>Gagal mengirim flag.</strong>
                      <p>{submitError}</p>
                    </div>
                  </div>
                ) : null}

                {submitResult ? (
                  <div
                    className={`result-banner ${submitResult.correct ? 'result-success' : 'result-error'}`}
                    role="status"
                    data-testid="submit-result"
                  >
                    {submitResult.correct ? <IconCheckCircle size={20} /> : <IconXCircle size={20} />}
                    <div>
                      <strong>
                        {submitResult.correct
                          ? submitResult.already_solved
                            ? 'Flag benar — sudah selesai sebelumnya.'
                            : 'Flag benar! Misi terverifikasi.'
                          : 'Flag belum cocok.'}
                      </strong>
                      <p>{submitResult.message}</p>
                      {submitResult.correct ? (
                        <button type="button" className="btn btn-ghost btn-sm" onClick={() => setTab('debrief')}>
                          Buka Debrief & Refleksi <IconArrowRight size={15} />
                        </button>
                      ) : null}
                    </div>
                  </div>
                ) : null}

                <div className="attempts-block">
                  <h3 className="mini-title">Riwayat percobaan flag</h3>
                  {attempts.length === 0 ? (
                    <p className="muted small">Belum ada percobaan. Hipotesismu belum tercatat di log.</p>
                  ) : (
                    <ul className="attempt-list">
                      {attempts.slice(0, 6).map((a) => (
                        <li key={a.id} className={a.correct ? 'ok' : 'bad'}>
                          {a.correct ? <IconCheckCircle size={15} /> : <IconXCircle size={15} />}
                          <span>{a.correct ? 'Cocok' : 'Tidak cocok'}</span>
                          <time dateTime={a.submitted_at}>{formatDateTime(a.submitted_at)}</time>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </section>
            </div>
          ) : null}

          {/* ---------------- TAB HINT & WALKTHROUGH ---------------- */}
          {tab === 'bantuan' ? (
            <div role="tabpanel" id="panel-bantuan" aria-labelledby="tab-bantuan" className="tab-panel">
              <section className="card panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Hint bertahap</p>
                    <h2>Buka bantuan sesuai kebutuhan</h2>
                  </div>
                  <span className="pill-soft">
                    {p.hints_unlocked}/{p.hints_total} hint terbuka
                  </span>
                </div>
                <p className="muted">
                  Hint dibuka berurutan dan mengurangi potensi skor. Setelah flag berhasil dikirim, skor terkunci —
                  membuka hint setelah solve tidak lagi mengurangi skormu.
                </p>

                <div className="hint-list">
                  {detail.hints.map((hint) => (
                    <article key={hint.level} className="hint-item unlocked">
                      <div className="hint-head">
                        <span className="hint-level">Hint {hint.level}</span>
                        <h3>{hint.title}</h3>
                        <span className="hint-cost">−{hint.cost} poin</span>
                      </div>
                      <p className="hint-body">{hint.body}</p>
                      <span className="hint-time">Dibuka {formatDateTime(hint.unlocked_at)}</span>
                    </article>
                  ))}

                  {Array.from({ length: Math.max(0, detail.hint_count - detail.hints.length) }, (_, idx) => {
                    const level = detail.hints.length + idx + 1;
                    const costs = detail.hint_costs;
                    const cost = costs[level - 1] ?? 0;
                    const isNext = detail.next_hint?.level === level;
                    return (
                      <article key={level} className={`hint-item ${isNext ? 'next' : 'locked'}`}>
                        <div className="hint-head">
                          <span className="hint-level">Hint {level}</span>
                          <h3>{isNext ? 'Hint berikutnya terkunci' : 'Terkunci — buka hint sebelumnya dulu'}</h3>
                          <span className="hint-cost">−{cost} poin</span>
                        </div>
                        {isNext ? (
                          <>
                            <p className="hint-body muted">
                              Petunjuk bertahap: mulai dari yang paling umum, lalu makin spesifik. Buka hanya jika kamu
                              sudah mencoba hipotesis sendiri.
                            </p>
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              onClick={() => unlockHint(level)}
                              disabled={hintBusy === level}
                            >
                              <IconLightbulb size={15} />{' '}
                              {hintBusy === level ? 'Membuka hint…' : `Buka hint ${level} (−${cost} poin)`}
                            </button>
                          </>
                        ) : (
                          <p className="hint-body muted small">
                            <IconLock size={14} /> Buka hint {level - 1} terlebih dahulu.
                          </p>
                        )}
                      </article>
                    );
                  })}
                </div>
                {p.hints_unlocked >= p.hints_total ? (
                  <p className="inline-note note-info">
                    <IconLightbulb size={16} /> Semua hint sudah terbuka. Coba susun langkah sendiri sebelum membuka
                    walkthrough.
                  </p>
                ) : null}
              </section>

              <section className="card panel walkthrough-panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Mode belajar terbimbing</p>
                    <h2>Walkthrough</h2>
                  </div>
                  {p.walkthrough_unlocked ? (
                    <span className="badge badge-status status-walkthrough_open">
                      <IconUnlock size={15} /> Terbuka
                    </span>
                  ) : (
                    <span className="badge badge-locked">
                      <IconLock size={15} /> Terkunci
                    </span>
                  )}
                </div>

                {!p.walkthrough_unlocked ? (
                  <div className="surrender-box">
                    <div className="surrender-icon" aria-hidden>
                      <IconLock size={26} />
                    </div>
                    <h3>Walkthrough terkunci di server.</h3>
                    <p className="muted">
                      Walkthrough tidak terbuka otomatis dan tidak bisa diakses lewat API sebelum kamu mengambil
                      keputusan eksplisit. Kamu selalu bisa mencoba lab dulu tanpa batas waktu.
                    </p>
                    <ul className="surrender-points">
                      <li>
                        <IconCheck size={15} /> Hint tetap bisa dibuka bertahap tanpa membuka walkthrough.
                      </li>
                      <li>
                        <IconCheck size={15} /> Jika kamu menyerah sebelum solve, skor challenge ini menjadi 0 tetapi
                        status belajar dan debrief tetap tercatat.
                      </li>
                      <li>
                        <IconCheck size={15} /> Jika challenge sudah selesai, skor yang sudah diperoleh tidak dihapus.
                      </li>
                    </ul>
                    <button
                      type="button"
                      className="btn btn-purple"
                      onClick={() => setSurrenderOpen(true)}
                      data-testid="surrender-button"
                    >
                      <IconUnlock size={16} /> Aku menyerah — buka walkthrough
                    </button>
                  </div>
                ) : (
                  <div className="walkthrough-open">
                    <div className="inline-note note-purple">
                      <IconUnlock size={16} />
                      <span>
                        Walkthrough dibuka <strong>{formatDateTime(p.walkthrough_unlocked_at)}</strong>.{' '}
                        {p.status === 'solved'
                          ? 'Skor yang sudah kamu peroleh tetap tersimpan.'
                          : 'Skor challenge ini tidak bertambah karena walkthrough dibuka sebelum solve. Status belajarmu tetap tercatat.'}
                      </span>
                    </div>
                    {walkthroughError ? (
                      <ErrorState
                        title="Gagal memuat walkthrough."
                        detail={walkthroughError}
                        onRetry={() => setWalkthroughNonce((n) => n + 1)}
                      />
                    ) : walkthrough ? (
                      <Markdown source={walkthrough.walkthrough_md} className="walkthrough-md" />
                    ) : (
                      <LoadingState label="Memuat walkthrough…" />
                    )}
                  </div>
                )}
              </section>
            </div>
          ) : null}

          {/* ---------------- TAB DEBRIEF & REFLEKSI ---------------- */}
          {tab === 'debrief' ? (
            <div role="tabpanel" id="panel-debrief" aria-labelledby="tab-debrief" className="tab-panel">
              <section className="card panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Debrief & mitigasi</p>
                    <h2>Pahami mengapa ini terjadi</h2>
                  </div>
                  {debriefOpen ? (
                    <span className="badge badge-status status-solved">
                      <IconCheckCircle size={15} /> Terbuka
                    </span>
                  ) : (
                    <span className="badge badge-locked">
                      <IconLock size={15} /> Terkunci
                    </span>
                  )}
                </div>
                {!debriefOpen ? (
                  <div className="surrender-box compact">
                    <div className="surrender-icon" aria-hidden>
                      <IconLock size={24} />
                    </div>
                    <h3>Debrief terbuka setelah challenge selesai.</h3>
                    <p className="muted">
                      Kirim flag yang benar atau buka walkthrough lewat aksi menyerah yang eksplisit. Setelah itu
                      debrief, daftar mitigasi, dan pertanyaan refleksi akan tersedia di sini.
                    </p>
                  </div>
                ) : (
                  <>
                    {detail.debrief_md ? <Markdown source={detail.debrief_md} /> : null}

                    <div className="mitigation-block">
                      <h3 className="mini-title">
                        <IconShield size={17} /> Mitigasi kunci
                      </h3>
                      <ul className="mitigation-list">
                        {detail.mitigations.map((m) => (
                          <li key={m}>
                            <IconCheck size={16} />
                            <span>{m}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </>
                )}
              </section>

              <section className="card panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Refleksi belajar</p>
                    <h2>Tuangkan pemahamanmu dengan kata-kata sendiri</h2>
                  </div>
                  {p.reflection_completed ? (
                    <span className="badge badge-status status-solved">
                      <IconCheckCircle size={15} /> Refleksi tersimpan
                    </span>
                  ) : null}
                </div>

                {!debriefOpen ? (
                  <p className="muted">Pertanyaan refleksi tersedia setelah debrief terbuka.</p>
                ) : (
                  <form
                    className="reflection-form"
                    onSubmit={(e) => {
                      e.preventDefault();
                      saveReflection({ needs_review: needsReview });
                    }}
                  >
                    {detail.reflection_questions.map((question, idx) => (
                      <div className="reflection-q" key={question}>
                        <label htmlFor={`reflection-${idx}`}>
                          <span className="q-num">{idx + 1}</span>
                          {question}
                        </label>
                        <textarea
                          id={`reflection-${idx}`}
                          rows={3}
                          value={answers[idx] ?? ''}
                          onChange={(e) => {
                            const next = [...answers];
                            while (next.length < detail.reflection_questions.length) next.push('');
                            next[idx] = e.target.value;
                            setAnswers(next);
                          }}
                          placeholder="Tuliskan pemahamanmu di sini…"
                        />
                      </div>
                    ))}

                    <label className="check-row">
                      <input
                        type="checkbox"
                        checked={needsReview}
                        onChange={(e) => setNeedsReview(e.target.checked)}
                      />
                      <span>Tandai challenge ini untuk diulang di antrean review.</span>
                    </label>

                    <div className="reflection-actions">
                      <button type="submit" className="btn btn-primary" disabled={reflectionBusy}>
                        <IconCheck size={16} /> {reflectionBusy ? 'Menyimpan refleksi…' : 'Simpan refleksi'}
                      </button>
                      {p.needs_review || detail.reflection.needs_review || p.reviewed_at ? (
                        <button
                          type="button"
                          className="btn btn-ghost"
                          disabled={reflectionBusy}
                          onClick={() => saveReflection({ needs_review: false, mark_reviewed: true })}
                        >
                          <IconUnlock size={16} /> Tandai sudah ditinjau
                        </button>
                      ) : null}
                    </div>
                    {p.reflection_completed_at || reflectionSavedAt ? (
                      <p className="muted small">
                        Refleksi terakhir disimpan {formatDateTime(reflectionSavedAt ?? p.reflection_completed_at)}.
                      </p>
                    ) : (
                      <p className="muted small">Belum ada refleksi tersimpan. Refleksi membantu mengunci pemahaman.</p>
                    )}
                  </form>
                )}
              </section>
            </div>
          ) : null}

          {/* ---------------- TAB CATATAN ---------------- */}
          {tab === 'catatan' ? (
            <div role="tabpanel" id="panel-catatan" aria-labelledby="tab-catatan" className="tab-panel">
              <section className="card panel">
                <div className="panel-head">
                  <div>
                    <p className="eyebrow">Buku kerja pribadi</p>
                    <h2>Catatan & hipotesis</h2>
                  </div>
                  <span className="pill-soft">{noteDraft.length} karakter</span>
                </div>
                <p className="muted">
                  Tulis hipotesis, perintah yang dicoba, dan temuan penting sebelum menyusun payload. Catatan tersimpan
                  di server lokalmu dan tidak ikut terhapus saat reset lab.
                </p>
                <label className="sr-only" htmlFor="note-area">
                  Catatan challenge
                </label>
                <textarea
                  id="note-area"
                  className="note-area"
                  rows={14}
                  value={noteDraft}
                  onChange={(e) => {
                    setNoteDraft(e.target.value);
                    setNoteDirty(true);
                  }}
                  placeholder="Belum ada catatan. Tulis hipotesismu sebelum mencoba payload."
                />
                <div className="note-actions">
                  <button type="button" className="btn btn-primary" onClick={saveNote} disabled={noteBusy || !noteDirty}>
                    <IconNote size={16} /> {noteBusy ? 'Menyimpan catatan…' : 'Simpan catatan'}
                  </button>
                  <span className="muted small">
                    {noteDirty
                      ? 'Ada perubahan yang belum disimpan.'
                      : noteSavedAt
                        ? `Tersimpan ${formatDateTime(noteSavedAt)}.`
                        : detail.note
                          ? 'Catatan tersimpan di server lokal.'
                          : 'Belum ada catatan tersimpan.'}
                  </span>
                </div>
              </section>
            </div>
          ) : null}
        </div>

        {/* ---------------- SIDE PANEL ---------------- */}
        <aside className="challenge-side" aria-label="Ringkasan progress challenge">
          <section className="card side-card">
            <div className="side-head">
              <p className="eyebrow">Status misi</p>
              <StatusBadge status={p.status} />
            </div>
            <div className="score-box">
              <span className="ms-label">
                {p.status === 'solved' ? 'Skor diperoleh' : p.surrendered_at ? 'Skor challenge' : 'Potensi skor'}
              </span>
              <strong className="score-big" data-testid="score-display">
                {p.status === 'solved' ? p.score : p.surrendered_at ? 0 : p.max_possible_score}
                <small> / {p.base_points}</small>
              </strong>
              <ProgressBar
                value={p.status === 'solved' ? (p.score / Math.max(1, p.base_points)) * 100 : 0}
                tone={p.status === 'solved' ? 'green' : 'amber'}
                label="Skor challenge"
              />
              <div className="score-notes">
                {p.status === 'solved' ? (
                  <span>
                    Flag sudah terverifikasi{p.hints_cost > 0 ? ` · potongan hint ${p.hints_cost} poin` : ' · tanpa potongan hint'}.
                  </span>
                ) : p.surrendered_at ? (
                  <span>Walkthrough dipakai sebelum solve — skor 0, pembelajaran tetap tercatat.</span>
                ) : p.hints_cost > 0 ? (
                  <span>
                    {p.hints_unlocked} hint terbuka (−{p.hints_cost} poin). {p.hints_unlocked < p.hints_total ? 'Masih ada hint tersisa.' : 'Semua hint sudah terbuka.'}
                  </span>
                ) : (
                  <span>Selesaikan tanpa hint untuk skor maksimal. Hint mengurangi potensi skor.</span>
                )}
              </div>
            </div>
            <dl className="fact-list">
              <div>
                <dt>Percobaan flag</dt>
                <dd>
                  {p.total_attempts} total · {p.wrong_attempts} salah
                </dd>
              </div>
              <div>
                <dt>Hint</dt>
                <dd>
                  {p.hints_unlocked}/{p.hints_total} terbuka
                </dd>
              </div>
              <div>
                <dt>Refleksi</dt>
                <dd>{p.reflection_completed ? 'Tersimpan' : debriefOpen ? 'Belum ditulis' : 'Terkunci'}</dd>
              </div>
              <div>
                <dt>Timer</dt>
                <dd>{p.timer.running ? 'Berjalan' : p.timer.total_seconds > 0 ? 'Dijeda' : 'Belum mulai'}</dd>
              </div>
            </dl>
          </section>

          <section className="card side-card timer-card">
            <div className="side-head">
              <p className="eyebrow">
                <IconTimer size={14} /> Timer belajar
              </p>
              <span className={`timer-state ${p.timer.running ? 'on' : ''}`}>{p.timer.running ? '● Berjalan' : 'Dijeda'}</span>
            </div>
            <div className="timer-display" data-testid="timer-display" aria-live="off">
              {formatMinutes(liveTimerSeconds)}
            </div>
            <div className="timer-buttons">
              {!p.timer.running ? (
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => timerAction('start')}
                  disabled={timerBusy}
                >
                  <IconPlay size={14} /> {p.timer.accumulated_seconds > 0 || p.timer.total_seconds > 0 ? 'Lanjutkan' : 'Mulai timer'}
                </button>
              ) : (
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={() => timerAction('pause')}
                  disabled={timerBusy}
                >
                  <IconStop size={14} /> Jeda
                </button>
              )}
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                onClick={() => timerAction('reset')}
                disabled={timerBusy}
                title="Reset timer tidak menghapus progress belajar"
              >
                <IconReset size={14} /> Reset timer
              </button>
            </div>
            <p className="muted tiny">Reset timer tidak menghapus progress belajar.</p>
          </section>

          <section className="card side-card">
            <p className="eyebrow">Alur belajar yang disarankan</p>
            <ol className="flow-list">
              <li className={p.status !== 'not_started' ? 'done' : ''}>
                <span>1</span> Baca brief & pahami ruang lingkup aman
              </li>
              <li className={p.total_attempts > 0 || p.status === 'solved' ? 'done' : ''}>
                <span>2</span> Jalankan lab, kumpulkan bukti, catat hipotesis
              </li>
              <li className={p.status === 'solved' ? 'done' : ''}>
                <span>3</span> Kirim flag sampai terverifikasi server
              </li>
              <li className={p.reflection_completed ? 'done' : ''}>
                <span>4</span> Tulis refleksi, mitigasi, tandai review bila perlu
              </li>
            </ol>
          </section>
        </aside>
      </div>

      {/* ---------------- MODALS ---------------- */}
      <Modal
        open={resetOpen}
        title="Reset lab?"
        onClose={() => !labBusy && setResetOpen(false)}
        footer={
          <>
            <button type="button" className="btn btn-ghost" onClick={() => setResetOpen(false)} disabled={labBusy}>
              Batal
            </button>
            <button type="button" className="btn btn-danger" onClick={confirmResetLab} disabled={labBusy}>
              <IconReset size={15} /> {labBusy ? 'Mereset lab…' : 'Ya, reset lab'}
            </button>
          </>
        }
      >
        <p>
          State lab akan dikembalikan ke keadaan awal. Berkas yang kamu ubah di workspace lab akan diganti dengan
          salinan bersih. <strong>Progress belajar, hint, catatan, dan refleksi tidak dihapus.</strong>
        </p>
        <p className="muted small">{detail.runtime_full.isolation}</p>
      </Modal>

      <Modal
        open={surrenderOpen}
        title="Buka walkthrough — aku menyerah?"
        tone="warning"
        onClose={() => !surrenderBusy && setSurrenderOpen(false)}
        footer={
          <>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => setSurrenderOpen(false)}
              disabled={surrenderBusy}
              data-testid="surrender-cancel"
            >
              Batal — coba lagi dulu
            </button>
            <button
              type="button"
              className="btn btn-purple"
              onClick={confirmSurrender}
              disabled={surrenderBusy}
              data-testid="surrender-confirm"
            >
              <IconUnlock size={16} /> {surrenderBusy ? 'Membuka walkthrough…' : 'Ya, aku menyerah — buka walkthrough'}
            </button>
          </>
        }
      >
        {p.status === 'solved' ? (
          <p>
            Challenge ini <strong>sudah selesai</strong> dengan skor <strong>{p.score} poin</strong>. Membuka walkthrough
            tidak akan menghapus skor yang sudah kamu peroleh. Status belajarmu tetap tercatat sebagai selesai.
          </p>
        ) : (
          <>
            <p>
              <strong>Skor challenge ini tidak akan bertambah setelah solve</strong> karena walkthrough dibuka sebelum
              kamu menemukan flag sendiri. Status belajar tetap tercatat sebagai “belajar lewat walkthrough” dan
              debrief tetap bisa diisi.
            </p>
            <p className="muted">
              Skor yang sudah diperoleh tidak dihapus. Jika sebelumnya kamu sudah mengirim flag yang benar, skormu tetap
              aman. Tindakan ini tercatat eksplisit di server dan tidak terjadi otomatis.
            </p>
          </>
        )}
        <p className="muted small">
          Kamu masih bisa memilih <strong>Batal</strong> untuk kembali mencoba lab dan hint bertahap.
        </p>
      </Modal>
    </div>
  );
}
