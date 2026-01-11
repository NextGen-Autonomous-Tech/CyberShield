import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { services } from '../data/services';
import './ServiceDetail.css';

const ServiceDetail = () => {
  const { serviceId } = useParams();
  const service = services.find(s => s.id === serviceId);

  if (!service) {
    return (
      <div className="service-detail-page">
        <div className="container">
          <div className="error-state">
            <h1>Service Not Found</h1>
            <p>The service you're looking for doesn't exist.</p>
            <Link to="/services" className="btn btn-primary">
              View All Services
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="service-detail-page">
      <section className="service-detail-hero">
        <div className="container">
          <div className="service-detail-hero-content">
            <h1>{service.title}</h1>
            <p className="service-subtitle">{service.shortDescription}</p>
          </div>
        </div>
      </section>

      <section className="service-detail-content">
        <div className="container">
          <div className="service-detail-grid">
            <div className="service-main-content">
              {/* Problem Statement */}
              <section className="service-section">
                <h2>The Challenge</h2>
                <p>{service.problem}</p>
              </section>

              {/* Solution */}
              <section className="service-section">
                <h2>CyberShield Solution</h2>
                <p>{service.solution}</p>
              </section>

              {/* Deliverables */}
              <section className="service-section">
                <h2>Deliverables</h2>
                <p>
                  When you engage with CyberShield for {service.title.toLowerCase()}, you'll
                  receive:
                </p>
                <ul className="deliverables-list">
                  {service.deliverables.map((deliverable, index) => (
                    <li key={index}>{deliverable}</li>
                  ))}
                </ul>
              </section>

              {/* Engagement Process */}
              <section className="service-section">
                <h2>Engagement Process</h2>
                <p>Our structured approach ensures a smooth and effective engagement:</p>
                <ol className="engagement-process">
                  {service.engagement.map((step, index) => (
                    <li key={index}>
                      <span className="step-number">{index + 1}</span>
                      <span className="step-content">{step}</span>
                    </li>
                  ))}
                </ol>
              </section>

              {/* Security & Compliance */}
              <section className="service-section service-compliance-section">
                <h2>Security & Compliance</h2>
                <div className="compliance-content">
                  <p>{service.compliance}</p>
                </div>
              </section>
            </div>

            <div className="service-sidebar">
              <div className="sidebar-card">
                <h3>Ready to Get Started?</h3>
                <p>
                  Schedule a consultation to discuss how this service can help your organization.
                </p>
                <div className="sidebar-cta">
                  <Link to="/pricing" className="btn btn-primary btn-block">
                    View Pricing
                  </Link>
                  <Link to="/onboarding" className="btn btn-outline btn-block">
                    Start Onboarding
                  </Link>
                </div>
              </div>

              <div className="sidebar-card">
                <h3>Related Services</h3>
                <ul className="related-services">
                  {services
                    .filter(s => s.id !== service.id)
                    .slice(0, 3)
                    .map(relatedService => (
                      <li key={relatedService.id}>
                        <Link to={`/services/${relatedService.id}`}>{relatedService.title}</Link>
                      </li>
                    ))}
                </ul>
              </div>

              <div className="sidebar-card">
                <h3>Resources</h3>
                <ul className="sidebar-links">
                  <li>
                    <Link to="/resources">Proposal Templates</Link>
                  </li>
                  <li>
                    <Link to="/contracts">Contracts & SLAs</Link>
                  </li>
                  <li>
                    <Link to="/onboarding">Client Onboarding</Link>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default ServiceDetail;
