import { useMemo, useState } from 'react';
import { api } from '../api';
import type { CatalogResponse } from '../types';
import { EmptyState, ErrorState, LoadingState, useAsync } from '../components/Common';
import { ChallengeCard } from '../components/ChallengeCard';
import { IconSearch, IconX } from '../components/Icons';

const STATUS_OPTIONS = [
  { value: '', label: 'Semua status' },
  { value: 'not_started', label: 'Belum dimulai' },
  { value: 'in_progress', label: 'Sedang berjalan' },
  { value: 'solved', label: 'Selesai' },
  { value: 'walkthrough_open', label: 'Walkthrough terbuka' },
];

export function CatalogPage() {
  const [q, setQ] = useState('');
  const [domain, setDomain] = useState('');
  const [difficulty, setDifficulty] = useState('');
  const [status, setStatus] = useState('');

  const query = useMemo(() => {
    const params = new URLSearchParams();
    if (q.trim()) params.set('q', q.trim());
    if (domain) params.set('domain', domain);
    if (difficulty) params.set('difficulty', difficulty);
    if (status) params.set('status', status);
    const s = params.toString();
    return s ? `?${s}` : '';
  }, [q, domain, difficulty, status]);

  const catalog = useAsync<CatalogResponse>(() => api.get(`/challenges${query}`), [query]);
  const all = useAsync<CatalogResponse>(() => api.get('/challenges'), []);

  const filters = all.data?.filters;
  const activeFilters = Boolean(q.trim() || domain || difficulty || status);

  const clearFilters = () => {
    setQ('');
    setDomain('');
    setDifficulty('');
    setStatus('');
  };

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Katalog challenge</p>
          <h1>30 hidangan, dari appetizer sampai tantangan pedas.</h1>
          <p className="page-sub">
            Pilih berdasarkan domain, tingkat kesulitan, atau status. Setiap challenge memuat brief, hint bertahap,
            lab lokal, walkthrough yang terkunci, dan debrief.
          </p>
        </div>
        <div className="head-action">
          <span className="big-count">{catalog.data ? catalog.data.total : '—'}</span>
          <span>challenge ditampilkan</span>
        </div>
      </header>

      <section className="filter-bar card" aria-label="Filter katalog">
        <div className="search-field">
          <IconSearch size={18} />
          <label className="sr-only" htmlFor="cari-challenge">
            Cari challenge
          </label>
          <input
            id="cari-challenge"
            type="search"
            placeholder="Cari judul, skill, atau tag…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </div>
        <div className="select-field">
          <label htmlFor="filter-domain">Domain</label>
          <select id="filter-domain" value={domain} onChange={(e) => setDomain(e.target.value)}>
            <option value="">Semua domain</option>
            {filters?.domains.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
        <div className="select-field">
          <label htmlFor="filter-difficulty">Kesulitan</label>
          <select id="filter-difficulty" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            <option value="">Semua tingkat</option>
            <option value="easy">Mudah</option>
            <option value="medium">Menengah</option>
            <option value="hard">Sulit</option>
          </select>
        </div>
        <div className="select-field">
          <label htmlFor="filter-status">Status</label>
          <select id="filter-status" value={status} onChange={(e) => setStatus(e.target.value)}>
            {STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>
        {activeFilters ? (
          <button type="button" className="btn btn-ghost btn-sm clear-btn" onClick={clearFilters}>
            <IconX size={15} /> Bersihkan filter
          </button>
        ) : null}
      </section>

      {catalog.loading ? (
        <LoadingState label="Memuat katalog challenge…" />
      ) : catalog.error ? (
        <ErrorState detail={catalog.error} onRetry={catalog.reload} />
      ) : catalog.data && catalog.data.items.length === 0 ? (
        <EmptyState
          title="Tidak ada challenge yang cocok dengan filter ini."
          detail="Coba longgarkan filter atau hapus kata kunci pencarian."
        />
      ) : (
        <div className="card-grid">
          {catalog.data?.items.map((challenge) => (
            <ChallengeCard key={challenge.id} challenge={challenge} />
          ))}
        </div>
      )}
    </div>
  );
}
