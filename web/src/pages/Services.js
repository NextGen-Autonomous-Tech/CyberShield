import React from 'react';
import { Link } from 'react-router-dom';
import { services } from '../data/services';
import './Services.css';

const Services = () => {
  return (
    <div className="services-page">
      <section className="services-hero">
        <div className="container">
          <div className="services-hero-content">
            <h1>Our Services</h1>
            <p>Comprehensive cybersecurity solutions tailored to your organization's needs</p>
          </div>
        </div>
      </section>

      <section className="services-list">
        <div className="container">
          <div className="services-grid">
            {services.map((service) => (
              <div key={service.id} className="service-detail-card">
                <h2>{service.title}</h2>
                <p className="service-short-description">{service.shortDescription}</p>
                
                <div className="service-preview">
                  <div className="service-section">
                    <h3>Problem We Solve</h3>
                    <p>{service.problem}</p>
                  </div>

                  <div className="service-section">
                    <h3>Our Solution</h3>
                    <p>{service.solution}</p>
                  </div>

                  <div className="service-section">
                    <h3>Key Deliverables</h3>
                    <ul>
                      {service.deliverables.slice(0, 4).map((deliverable, index) => (
                        <li key={index}>{deliverable}</li>
                      ))}
                      {service.deliverables.length > 4 && (
                        <li className="more-indicator">+{service.deliverables.length - 4} more</li>
                      )}
                    </ul>
                  </div>

                  <div className="service-compliance">
                    <strong>Compliance:</strong> {service.compliance}
                  </div>
                </div>

                <div className="service-cta">
                  <Link to={`/services/${service.id}`} className="btn btn-primary">
                    Learn More
                  </Link>
                  <Link to="/pricing" className="btn btn-outline">
                    View Pricing
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="services-cta">
        <div className="container">
          <div className="services-cta-content">
            <h2>Not Sure Which Service You Need?</h2>
            <p>Schedule a consultation to discuss your security needs and get personalized recommendations.</p>
            <div className="services-cta-buttons">
              <Link to="/onboarding" className="btn btn-primary btn-large">
                Schedule Consultation
              </Link>
              <Link to="/resources" className="btn btn-outline btn-large">
                View Resources
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Services;

