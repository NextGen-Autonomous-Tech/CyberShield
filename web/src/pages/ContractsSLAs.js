import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { contractsData } from '../data/contracts';
import './ContractsSLAs.css';

const ContractsSLAs = () => {
  const [expandedSection, setExpandedSection] = useState(null);

  const toggleExpand = sectionId => {
    setExpandedSection(expandedSection === sectionId ? null : sectionId);
  };

  const handleDownload = (type, fileName) => {
    // In a real implementation, this would download the actual file
    console.log(`Downloading ${type}: ${fileName}`);
    alert(`In production, this would download: ${fileName}`);
  };

  const handlePreview = (type, fileName) => {
    // In a real implementation, this would open a preview modal or new tab
    console.log(`Previewing ${type}: ${fileName}`);
    alert(`In production, this would preview: ${fileName}`);
  };

  return (
    <div className="contracts-slas-page">
      <section className="contracts-hero">
        <div className="container">
          <div className="contracts-hero-content">
            <h1>Contracts & SLAs</h1>
            <p>Transparent engagement terms and service level agreements</p>
          </div>
        </div>
      </section>

      <section className="contracts-content">
        <div className="container">
          {/* Overview Section */}
          <div className="contracts-overview">
            <h2>{contractsData.overview.title}</h2>
            <p>{contractsData.overview.description}</p>
            <div className="overview-points">
              {contractsData.overview.keyPoints.map((point, index) => (
                <div key={index} className="overview-point">
                  <span className="point-icon">✓</span>
                  <span>{point}</span>
                </div>
              ))}
            </div>
          </div>

          {/* MSA Section */}
          <div className="contract-section">
            <div className="contract-card">
              <div className="contract-card-header">
                <div className="contract-badge">MSA</div>
                <h2>{contractsData.msa.title}</h2>
                <p className="contract-description">{contractsData.msa.description}</p>
              </div>

              <div className="contract-card-body">
                {expandedSection === 'msa' && (
                  <div className="contract-details">
                    {contractsData.msa.keySections.map((section, index) => (
                      <div key={index} className="contract-detail-section">
                        <h4>{section.title}</h4>
                        <p>{section.content}</p>
                      </div>
                    ))}
                  </div>
                )}

                <button
                  className="toggle-details-btn"
                  onClick={() => toggleExpand('msa')}
                  aria-expanded={expandedSection === 'msa'}
                >
                  {expandedSection === 'msa' ? 'Hide' : 'Show'} Details
                  <span className="toggle-icon">{expandedSection === 'msa' ? '▲' : '▼'}</span>
                </button>
              </div>

              <div className="contract-card-footer">
                <div className="contract-actions">
                  <button
                    className="btn btn-primary"
                    onClick={() => handlePreview('MSA', contractsData.msa.fileName)}
                  >
                    Preview
                  </button>
                  <button
                    className="btn btn-secondary"
                    onClick={() => handleDownload('MSA', contractsData.msa.fileName)}
                  >
                    Download PDF
                  </button>
                </div>
                <p className="contract-file-name">{contractsData.msa.fileName}</p>
              </div>
            </div>
          </div>

          {/* SLA Section */}
          <div className="contract-section">
            <div className="contract-card">
              <div className="contract-card-header">
                <div className="contract-badge">SLA</div>
                <h2>{contractsData.sla.title}</h2>
                <p className="contract-description">{contractsData.sla.description}</p>
              </div>

              <div className="contract-card-body">
                {/* Response Times */}
                <div className="sla-response-times">
                  <h3>Response Times</h3>
                  <div className="response-times-table">
                    <div className="table-header">
                      <div>Priority</div>
                      <div>Description</div>
                      <div>Initial Response</div>
                      <div>Resolution Target</div>
                      <div>Availability</div>
                    </div>
                    {contractsData.sla.responseTimes.map((rt, index) => (
                      <div key={index} className="table-row">
                        <div className="priority-cell">
                          <span className={`priority-badge priority-${rt.priority.toLowerCase()}`}>
                            {rt.priority}
                          </span>
                        </div>
                        <div>{rt.description}</div>
                        <div>
                          <strong>{rt.initialResponse}</strong>
                        </div>
                        <div>
                          <strong>{rt.resolutionTarget}</strong>
                        </div>
                        <div>{rt.availability}</div>
                      </div>
                    ))}
                  </div>
                </div>

                {expandedSection === 'sla' && (
                  <div className="contract-details">
                    {/* Service Guarantees */}
                    <div className="contract-detail-section">
                      <h4>Service Guarantees</h4>
                      <ul>
                        {contractsData.sla.guarantees.map((guarantee, index) => (
                          <li key={index}>
                            <strong>{guarantee.title}:</strong> {guarantee.content}
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Confidentiality */}
                    <div className="contract-detail-section">
                      <h4>Confidentiality Commitments</h4>
                      <ul>
                        {contractsData.sla.confidentiality.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>

                    {/* Scope Boundaries */}
                    <div className="contract-detail-section">
                      <h4>Scope Boundaries</h4>
                      <ul>
                        {contractsData.sla.scopeBoundaries.map((boundary, index) => (
                          <li key={index}>{boundary}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}

                <button
                  className="toggle-details-btn"
                  onClick={() => toggleExpand('sla')}
                  aria-expanded={expandedSection === 'sla'}
                >
                  {expandedSection === 'sla' ? 'Hide' : 'Show'} Additional Details
                  <span className="toggle-icon">{expandedSection === 'sla' ? '▲' : '▼'}</span>
                </button>
              </div>

              <div className="contract-card-footer">
                <div className="contract-actions">
                  <button
                    className="btn btn-primary"
                    onClick={() => handlePreview('SLA', contractsData.sla.fileName)}
                  >
                    Preview
                  </button>
                  <button
                    className="btn btn-secondary"
                    onClick={() => handleDownload('SLA', contractsData.sla.fileName)}
                  >
                    Download PDF
                  </button>
                </div>
                <p className="contract-file-name">{contractsData.sla.fileName}</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="contracts-cta">
        <div className="container">
          <div className="contracts-cta-content">
            <h2>Have Questions About Our Agreements?</h2>
            <p>
              Our team is available to discuss any questions or concerns about our contracts and
              SLAs. Contact us to learn more or request custom terms.
            </p>
            <div className="contracts-cta-buttons">
              <Link to="/onboarding" className="btn btn-primary btn-large">
                Contact Us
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

export default ContractsSLAs;
