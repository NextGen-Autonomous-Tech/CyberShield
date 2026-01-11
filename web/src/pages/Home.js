import React from 'react';
import { Link } from 'react-router-dom';
import { services } from '../data/services';
import './Home.css';

const Home = () => {
  return (
    <div className="home">
      {/* Hero Section */}
      <section className="hero">
        <div className="container">
          <div className="hero-content">
            <h1 className="hero-title">
              Professional Cybersecurity Services
              <span className="hero-subtitle"> for African and Global Markets</span>
            </h1>
            <p className="hero-description">
              Protect your business with expert cybersecurity solutions. 
              From security assessments to managed security services, 
              we help organizations build robust security postures.
            </p>
            <div className="hero-cta">
              <Link to="/pricing" className="btn btn-primary btn-large">
                View Pricing
              </Link>
              <Link to="/services" className="btn btn-secondary btn-large">
                Explore Services
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Services Overview Section */}
      <section className="services-overview">
        <div className="container">
          <div className="section-header">
            <h2>Our Services</h2>
            <p>Comprehensive cybersecurity solutions tailored to your needs</p>
          </div>
          <div className="services-grid">
            {services.map((service) => (
              <div key={service.id} className="service-card">
                <h3>{service.title}</h3>
                <p>{service.shortDescription}</p>
                <Link to={`/services/${service.id}`} className="service-link">
                  Learn More →
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="features">
        <div className="container">
          <div className="section-header">
            <h2>Why Choose CyberShield</h2>
            <p>Enterprise-ready security solutions with professional service</p>
          </div>
          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-icon">🔒</div>
              <h3>Expert Team</h3>
              <p>Experienced cybersecurity professionals with industry certifications</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">⚡</div>
              <h3>Fast Response</h3>
              <p>Quick response times with defined SLAs for critical security issues</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">🌍</div>
              <h3>Global & Local</h3>
              <p>Serving both African and international markets with localized support</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">📋</div>
              <h3>Compliance Ready</h3>
              <p>Align with industry standards and regulatory requirements</p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="container">
          <div className="cta-content">
            <h2>Ready to Get Started?</h2>
            <p>Schedule a consultation to discuss your security needs</p>
            <div className="cta-buttons">
              <Link to="/onboarding" className="btn btn-primary btn-large">
                Start Onboarding
              </Link>
              <Link to="/pricing" className="btn btn-outline btn-large">
                View Pricing
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;

