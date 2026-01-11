import React from 'react';
import { Link } from 'react-router-dom';
import ServiceOfferingCard from '../components/ServiceOfferingCard';
import { serviceOfferings } from '../data/serviceOfferings';
import './Services.css';

const Services = () => {
  const handleLearnMore = offering => {
    // Future: Navigate to detailed service page
    // navigate(`/services/${offering.id}`)
    console.log('Learn more about:', offering.title);
  };

  const handleContact = offering => {
    // Navigate to pricing/contact with service context
    window.location.href = '/pricing';
  };

  return (
    <div className="services-page">
      <section className="services-hero">
        <div className="container">
          <div className="services-hero-content">
            <h1>CyberShield — Service Offerings</h1>
            <p className="services-subtitle">
              End-to-end cybersecurity services designed to protect, strengthen, and scale modern
              organizations.
            </p>
          </div>
        </div>
      </section>

      <section className="services-content">
        <div className="container">
          <div className="services-grid">
            {serviceOfferings.map(offering => (
              <ServiceOfferingCard
                key={offering.id}
                offering={offering}
                onLearnMore={handleLearnMore}
                onContact={handleContact}
              />
            ))}
          </div>
        </div>
      </section>

      <section className="services-cta">
        <div className="container">
          <div className="services-cta-content">
            <h2>Ready to Strengthen Your Security?</h2>
            <p>
              Let's discuss how CyberShield can help protect your organization with tailored
              security solutions.
            </p>
            <div className="services-cta-buttons">
              <Link to="/pricing" className="btn btn-primary btn-large">
                View Pricing
              </Link>
              <Link to="/onboarding" className="btn btn-outline btn-large">
                Get Started
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Services;
