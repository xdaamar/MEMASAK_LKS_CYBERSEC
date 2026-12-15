import { Link } from 'react-router-dom';
import { IconArrowLeft } from '../components/Icons';

export function NotFoundPage() {
  return (
    <div className="page">
      <div className="state-box state-empty notfound">
        <p className="eyebrow">404 · Hidangan tidak ditemukan</p>
        <h1>Sepertinya resep ini tidak ada di dapur kami.</h1>
        <p className="muted">Periksa kembali alamat halaman atau kembali ke dasbor untuk memilih challenge.</p>
        <Link to="/" className="btn btn-primary">
          <IconArrowLeft size={16} /> Kembali ke dasbor
        </Link>
      </div>
    </div>
  );
}
