import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { pricingData } from '../data/pricing';
import './Pricing.css';

const Pricing = () => {
  const [pricingRegion, setPricingRegion] = useState('local');
  const currentPricing = pricingData[pricingRegion];
  const currency = currentPricing.currency;

  const handleRequestProposal = (tierName) => {
    // In a real implementation, this would navigate to a form or contact page
    console.log(`Request proposal for ${tierName} - ${pricingRegion} pricing`);
    // Could also use: window.location.href = `/contact?tier=${tierName}&region=${pricingRegion}`;
  };

  const handleBookConsultation = (tierName) => {
    // In a real implementation, this would navigate to a booking page
    console.log(`Book consultation for ${tierName} - ${pricingRegion} pricing`);
    // Could also use: window.location.href = `/book?tier=${tierName}&region=${pricingRegion}`;
  };

  return (
    <div className="pricing-page">
      <section className="pricing-hero">
        <div className="container">
          <div className="pricing-hero-content">
            <h1>Pricing</h1>
            <p>Choose the plan that fits your organization's security needs</p>
            
            {/* Pricing Toggle */}
            <div className="pricing-toggle">
              <button
                className={`toggle-option ${pricingRegion === 'local' ? 'active' : ''}`}
                onClick={() => setPricingRegion('local')}
                aria-pressed={pricingRegion === 'local'}
              >
                Local Pricing (Africa)
              </button>
              <button
                className={`toggle-option ${pricingRegion === 'international' ? 'active' : ''}`}
                onClick={() => setPricingRegion('international')}
                aria-pressed={pricingRegion === 'international'}
              >
                International Pricing
              </button>
            </div>
          </div>
        </div>
      </section>

      <section className="pricing-tiers">
        <div className="container">
          <div className="pricing-grid">
            {currentPricing.tiers.map((tier, index) => (
              <div
                key={tier.name}
                className={`pricing-card ${tier.popular ? 'popular' : ''}`}
              >
                {tier.popular && (
                  <div className="popular-badge" aria-label="Most Popular">
                    Most Popular
                  </div>
                )}
                <div className="pricing-card-header">
                  <h3>{tier.name}</h3>
                  <div className="pricing-price">
                    {tier.price === 'Custom' ? (
                      <>
                        <span className="price-amount">Custom</span>
                      </>
                    ) : (
                      <>
                        <span className="currency">{currency}</span>
                        <span className="price-amount">{tier.price}</span>
                        {tier.period && (
                          <span className="price-period">/{tier.period}</span>
                        )}
                      </>
                    )}
                  </div>
                  <p className="tier-description">{tier.description}</p>
                </div>

                <div className="pricing-card-body">
                  <div className="tier-info">
                    <div className="info-item">
                      <strong>Ideal for:</strong> {tier.idealFor}
                    </div>
                    <div className="info-item">
                      <strong>Duration:</strong> {tier.duration}
                    </div>
                  </div>

                  <div className="services-list">
                    <h4>Services Included:</h4>
                    <ul>
                      {tier.services.map((service, serviceIndex) => (
                        <li key={serviceIndex}>{service}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="pricing-card-footer">
                  <button
                    className="btn btn-primary btn-block"
                    onClick={() => handleRequestProposal(tier.name)}
                  >
                    {tier.cta.primary}
                  </button>
                  <button
                    className="btn btn-secondary btn-block"
                    onClick={() => handleBookConsultation(tier.name)}
                  >
                    {tier.cta.secondary}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="pricing-cta">
        <div className="container">
          <div className="pricing-cta-content">
            <h2>Need a Custom Solution?</h2>
            <p>Our Enterprise plan offers tailored security solutions for large organizations. Contact us to discuss your specific requirements.</p>
            <div className="pricing-cta-buttons">
              <Link to="/onboarding" className="btn btn-primary btn-large">
                Start Onboarding
              </Link>
              <Link to="/contracts" className="btn btn-outline btn-large">
                View Contracts & SLAs
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Pricing;

