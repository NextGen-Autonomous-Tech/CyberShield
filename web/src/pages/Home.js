import React from 'react';
import { Link } from 'react-router-dom';
import { serviceOfferings } from '../data/serviceOfferings';
import './Home.css';

const Home = () => {
  // Get featured service offerings (first 6)
  const featuredServices = serviceOfferings.slice(0, 6);

  return (
    <div className="home">
      {/* Hero Section */}
      <section className="hero">
        <div className="hero-image-container">
          <img
            src="/images/cybershield-branding.png"
            alt="CyberShield - Defending Tomorrow, Today"
            className="hero-branding-image"
          />
        </div>
      </section>

      {/* Services Overview Section */}
      <section className="services-overview">
        <div className="container">
          <div className="section-header">
            <h2>Service Offerings</h2>
            <p className="section-subtitle">
              End-to-end cybersecurity services designed to protect, strengthen, and scale modern
              organizations
            </p>
          </div>
          <div className="services-grid">
            {featuredServices.map(service => (
              <div key={service.id} className="service-card">
                <div className="service-icon">{service.icon}</div>
                <h3>{service.title}</h3>
                <p>{service.description}</p>
                <Link to="/services" className="service-link">
                  Explore Services →
                </Link>
              </div>
            ))}
          </div>
          <div className="services-cta">
            <Link to="/services" className="btn btn-primary">
              View All Services
            </Link>
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="benefits">
        <div className="container">
          <div className="section-header">
            <h2>Why CyberShield</h2>
            <p className="section-subtitle">
              Enterprise-ready security solutions with proven expertise and professional service
            </p>
          </div>
          <div className="benefits-grid">
            <div className="benefit-card">
              <div className="benefit-icon">🔒</div>
              <h3>Expert Team</h3>
              <p>
                Experienced cybersecurity professionals with industry certifications and deep
                technical expertise
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">⚡</div>
              <h3>Rapid Response</h3>
              <p>
                Quick response times with defined SLAs and 24/7 support for critical security issues
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">🌍</div>
              <h3>Global Reach</h3>
              <p>
                Serving both African and international markets with localized support and
                understanding
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">📋</div>
              <h3>Compliance Focus</h3>
              <p>
                Aligned with industry standards (ISO 27001, NIST, GDPR) and regulatory requirements
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">🎯</div>
              <h3>Outcome-Driven</h3>
              <p>
                Clear deliverables, measurable results, and actionable recommendations for your
                business
              </p>
            </div>
            <div className="benefit-card">
              <div className="benefit-icon">🤝</div>
              <h3>Partnership Approach</h3>
              <p>
                Long-term relationships built on trust, transparency, and shared security objectives
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="container">
          <div className="cta-content">
            <h2>Ready to Strengthen Your Security Posture?</h2>
            <p>
              Schedule a consultation to discuss your security needs and explore how CyberShield can
              help
            </p>
            <div className="cta-buttons">
              <Link to="/pricing" className="btn btn-primary btn-large">
                View Pricing
              </Link>
              <Link to="/onboarding" className="btn btn-outline btn-large">
                Start Onboarding
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
