import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import Pricing from './pages/Pricing';
import Services from './pages/Services';
import ServiceDetail from './pages/ServiceDetail';
import ProposalTemplates from './pages/ProposalTemplates';
import ContractsSLAs from './pages/ContractsSLAs';
import ClientOnboarding from './pages/ClientOnboarding';
import './App.css';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/pricing" element={<Pricing />} />
          <Route path="/services" element={<Services />} />
          <Route path="/services/:serviceId" element={<ServiceDetail />} />
          <Route path="/resources" element={<ProposalTemplates />} />
          <Route path="/contracts" element={<ContractsSLAs />} />
          <Route path="/onboarding" element={<ClientOnboarding />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;

