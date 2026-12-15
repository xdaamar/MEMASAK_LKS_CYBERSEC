import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { ToastProvider } from './components/Toast';
import { useAsync } from './components/Common';
import { api } from './api';
import type { MetaResponse } from './types';
import { DashboardPage } from './pages/DashboardPage';
import { CatalogPage } from './pages/CatalogPage';
import { ChallengePage } from './pages/ChallengePage';
import { PlanPage } from './pages/PlanPage';
import { SkillsPage } from './pages/SkillsPage';
import { ReviewPage } from './pages/ReviewPage';
import { ResourcesPage } from './pages/ResourcesPage';
import { NotFoundPage } from './pages/NotFoundPage';

export default function App() {
  const meta = useAsync<MetaResponse>(() => api.get('/meta'), []);
  return (
    <ToastProvider>
      <BrowserRouter>
        <Layout version={meta.data?.version}>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/katalog" element={<CatalogPage />} />
            <Route path="/challenge/:cid" element={<ChallengePage />} />
            <Route path="/rencana" element={<PlanPage />} />
            <Route path="/skill" element={<SkillsPage />} />
            <Route path="/review" element={<ReviewPage />} />
            <Route path="/referensi" element={<ResourcesPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </ToastProvider>
  );
}
