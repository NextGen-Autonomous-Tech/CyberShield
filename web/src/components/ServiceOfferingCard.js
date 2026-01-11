import React from 'react';
import './ServiceOfferingCard.css';

const ServiceOfferingCard = ({ offering, onLearnMore, onContact }) => {
  return (
    <article className="service-offering-card" aria-labelledby={`offering-${offering.id}-title`}>
      <div className="service-offering-header">
        <div className="service-offering-icon" aria-hidden="true">
          {offering.icon}
        </div>
        <h3 id={`offering-${offering.id}-title`} className="service-offering-title">
          {offering.title}
        </h3>
      </div>

      <p className="service-offering-description">{offering.description}</p>

      {offering.isAdvanced && (
        <div className="service-offering-badge" aria-label="Advanced service">
          Advanced
        </div>
      )}

      <ul className="service-offering-list" aria-label={`Services included in ${offering.title}`}>
        {offering.services.map((service, index) => (
          <li key={index} className="service-offering-item">
            {service}
          </li>
        ))}
      </ul>

      {(onLearnMore || onContact) && (
        <div className="service-offering-actions">
          {onLearnMore && (
            <button
              className="btn btn-outline service-offering-btn"
              onClick={() => onLearnMore(offering)}
              aria-label={`Learn more about ${offering.title}`}
            >
              Learn More
            </button>
          )}
          {onContact && (
            <button
              className="btn btn-primary service-offering-btn"
              onClick={() => onContact(offering)}
              aria-label={`Contact about ${offering.title}`}
            >
              Contact Us
            </button>
          )}
        </div>
      )}
    </article>
  );
};

export default ServiceOfferingCard;
