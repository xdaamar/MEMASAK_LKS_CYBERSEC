import { api } from '../api';
import type { ResourceItem } from '../types';
import { ErrorState, LoadingState, useAsync } from '../components/Common';
import { IconExternal, IconResources } from '../components/Icons';

interface ResourcesResponse {
  resources: ResourceItem[];
  note: string;
}

export function ResourcesPage() {
  const res = useAsync<ResourcesResponse>(() => api.get('/resources'), []);
  if (res.loading) return <LoadingState label="Memuat referensi…" />;
  if (res.error || !res.data) return <ErrorState detail={res.error ?? undefined} onRetry={res.reload} />;

  const data = res.data;
  const categories = Array.from(new Set(data.resources.map((r) => r.category)));

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Referensi pendalaman</p>
          <h1>Tidak wajib, tapi berguna saat kamu ingin menggali lebih dalam.</h1>
          <p className="page-sub">{res.data.note}</p>
        </div>
        <div className="head-action">
          <IconResources size={26} />
          <span>{data.resources.length} sumber eksternal</span>
        </div>
      </header>

      {categories.map((category) => (
        <section key={category} className="section-block">
          <div className="section-head">
            <h2>{category}</h2>
          </div>
          <div className="resource-grid">
            {data.resources
              .filter((r) => r.category === category)
              .map((r) => (
                <a key={r.id} href={r.url} target="_blank" rel="noopener noreferrer" className="card resource-card">
                  <div className="res-top">
                    <span className="res-cat">{r.category}</span>
                    <IconExternal size={16} />
                  </div>
                  <h3>{r.title}</h3>
                  <p>{r.description}</p>
                  <div className="chip-row">
                    {r.related_days.map((day) => (
                      <span className="chip chip-sm" key={day}>
                        Hari {day}
                      </span>
                    ))}
                  </div>
                </a>
              ))}
          </div>
        </section>
      ))}
    </div>
  );
}
