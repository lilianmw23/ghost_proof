import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import LandingPage from './pages/LandingPage';
import JobSearchPage from './pages/JobSearchPage';
import DashboardPage from './pages/DashboardPage';
import SubscribePage from './pages/SubscribePage';
import PaymentSuccessPage from './pages/PaymentSuccessPage';
import ContactSalesPage from './pages/ContactSalesPage';
import PostJobPage from './pages/PostJobPage';
import JobPostedSuccessPage from './pages/JobPostedSuccessPage';
import EmployerLoginPage from './pages/EmployerLoginPage';
import JobSeekerLoginPage from './pages/JobSeekerLoginPage';
import JobSeekerDashboardPage from './pages/JobSeekerDashboardPage';
import PricingPage from './pages/PricingPage';
import AboutPage from './pages/AboutPage';
import FeaturesPage from './pages/FeaturesPage';
import PrivacyPolicyPage from './pages/PrivacyPolicyPage';
import TermsOfServicePage from './pages/TermsOfServicePage';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="App">
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/about" element={<AboutPage />} />
            <Route path="/features" element={<FeaturesPage />} />
            <Route path="/pricing" element={<PricingPage />} />
            <Route path="/employer/pricing" element={<PricingPage />} />
            <Route path="/job-search" element={<JobSearchPage />} />
            <Route path="/employer/dashboard" element={<DashboardPage />} />
            <Route path="/subscribe" element={<SubscribePage />} />
            <Route path="/contact-sales" element={<ContactSalesPage />} />
            <Route path="/payment-success" element={<PaymentSuccessPage />} />
            <Route path="/post-job" element={<PostJobPage />} />
            <Route path="/job-posted-success" element={<JobPostedSuccessPage />} />
            <Route path="/employer/login" element={<EmployerLoginPage />} />
            <Route path="/job-seeker/login" element={<JobSeekerLoginPage />} />
            <Route path="/job-seeker/dashboard" element={<JobSeekerDashboardPage />} />
            <Route path="/privacy-policy" element={<PrivacyPolicyPage />} />
            <Route path="/terms-of-service" element={<TermsOfServicePage />} />
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
