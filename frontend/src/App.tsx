import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DrugDiscovery from "./pages/DrugDiscovery";
import ClinicalTrials from "./pages/ClinicalTrials";
import Pipeline from "./pages/Pipeline";
import AIAnalytics from "./pages/AIAnalytics";
import Integrations from "./pages/Integrations";
import Login from "./pages/Login";
import { api } from "./api/client";

function App() {
  const isAuthenticated = !!api.getToken();

  if (!isAuthenticated) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    );
  }

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/drug-discovery" element={<DrugDiscovery />} />
        <Route path="/clinical-trials" element={<ClinicalTrials />} />
        <Route path="/pipeline" element={<Pipeline />} />
        <Route path="/ai" element={<AIAnalytics />} />
        <Route path="/integrations" element={<Integrations />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Layout>
  );
}

export default App;
