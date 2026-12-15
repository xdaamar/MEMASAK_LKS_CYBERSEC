import { useEffect, useState, type ReactNode } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  IconCatalog,
  IconDashboard,
  IconFlame,
  IconMenu,
  IconPlan,
  IconResources,
  IconReview,
  IconShield,
  IconSkills,
  IconX,
} from './Icons';

const NAV = [
  { to: '/', label: 'Dasbor', icon: IconDashboard, end: true },
  { to: '/katalog', label: 'Katalog', icon: IconCatalog },
  { to: '/rencana', label: 'Rencana 30 Hari', icon: IconPlan },
  { to: '/skill', label: 'Peta Skill', icon: IconSkills },
  { to: '/review', label: 'Antrean Review', icon: IconReview },
  { to: '/referensi', label: 'Referensi', icon: IconResources },
];

export function Layout({ children, version }: { children: ReactNode; version?: string }) {
  const [open, setOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    setOpen(false);
    window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
  }, [location.pathname]);

  return (
    <div className="app-shell">
      <a href="#konten-utama" className="skip-link">
        Lewati ke konten
      </a>
      <div
        className={`sidebar-scrim ${open ? 'is-open' : ''}`}
        onClick={() => setOpen(false)}
        role="presentation"
      />
      <aside className={`sidebar ${open ? 'is-open' : ''}`} aria-label="Navigasi utama">
        <div className="brand">
          <span className="brand-mark" aria-hidden>
            DL
          </span>
          <div className="brand-text">
            <strong>Dapur LKS</strong>
            <span>Belajar Memasak LKS Cyber</span>
          </div>
          <button
            type="button"
            className="icon-btn sidebar-close"
            onClick={() => setOpen(false)}
            aria-label="Tutup menu navigasi"
          >
            <IconX size={18} />
          </button>
        </div>

        <nav className="nav" aria-label="Menu utama">
          <p className="nav-label">Ruang Belajar</p>
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
            >
              <Icon size={19} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-card">
          <IconFlame size={20} />
          <p>
            <strong>30 hari, 30 challenge.</strong>
            <br />
            Satu langkah kecil setiap hari lebih baik daripada maraton sekali lalu berhenti.
          </p>
        </div>

        <div className="sidebar-foot">
          <div className="safety-note">
            <IconShield size={16} />
            <p>
              Semua target berjalan lokal di <code>127.0.0.1</code> dengan data sintetis. Jangan gunakan teknik ini di
              sistem tanpa izin.
            </p>
          </div>
          <p className="version">Dapur LKS v{version ?? '1.0.0'} · offline-first</p>
        </div>
      </aside>

      <div className="main-wrap">
        <header className="mobile-bar">
          <button
            type="button"
            className="icon-btn"
            onClick={() => setOpen(true)}
            aria-label="Buka menu navigasi"
            aria-expanded={open}
          >
            <IconMenu size={22} />
          </button>
          <div className="brand compact">
            <span className="brand-mark" aria-hidden>
              DL
            </span>
            <strong>Dapur LKS</strong>
          </div>
          <span className="mobile-spacer" />
        </header>
        <main id="konten-utama" className="content" tabIndex={-1}>
          {children}
        </main>
        <footer className="site-footer">
          <p>
            <strong>Prinsip:</strong> Belajar sampai paham, bukan sekadar dapat flag. Semua data, domain, dan target
            bersifat sintetis untuk latihan.
          </p>
        </footer>
      </div>
    </div>
  );
}
