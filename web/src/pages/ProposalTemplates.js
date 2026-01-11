import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { proposalTemplates } from '../data/proposalTemplates';
import './ProposalTemplates.css';

const ProposalTemplates = () => {
  const [expandedTemplate, setExpandedTemplate] = useState(null);

  const toggleExpand = templateId => {
    setExpandedTemplate(expandedTemplate === templateId ? null : templateId);
  };

  const handleDownload = template => {
    // In a real implementation, this would download the actual file
    console.log(`Downloading ${template.fileName}`);
    // For now, we'll just show a message or could navigate to a download URL
    alert(`In production, this would download: ${template.fileName}`);
  };

  return (
    <div className="proposal-templates-page">
      <section className="templates-hero">
        <div className="container">
          <div className="templates-hero-content">
            <h1>Client Resources</h1>
            <p>
              Download CyberShield proposal templates to streamline your security engagement process
            </p>
          </div>
        </div>
      </section>

      <section className="templates-content">
        <div className="container">
          <div className="templates-intro">
            <h2>Proposal Templates</h2>
            <p>
              Our proposal templates provide a structured format for security engagements. Each
              template includes a comprehensive scope of work, deliverables, and engagement terms
              tailored to specific service categories.
            </p>
          </div>

          <div className="templates-grid">
            {proposalTemplates.map(template => (
              <div key={template.id} className="template-card">
                <div className="template-card-header">
                  <div className="template-category">{template.category}</div>
                  <h3>{template.title}</h3>
                  <p className="template-description">{template.description}</p>
                </div>

                <div className="template-card-body">
                  <div className="template-section">
                    <h4>Purpose</h4>
                    <p>{template.purpose}</p>
                  </div>

                  <div className="template-section">
                    <h4>When to Use</h4>
                    <p>{template.whenToUse}</p>
                  </div>

                  {expandedTemplate === template.id && (
                    <div className="template-section template-scope">
                      <h4>Sample Scope of Work</h4>
                      <ul>
                        {template.scopePreview.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <button
                    className="toggle-scope-btn"
                    onClick={() => toggleExpand(template.id)}
                    aria-expanded={expandedTemplate === template.id}
                    aria-controls={`scope-${template.id}`}
                  >
                    {expandedTemplate === template.id ? 'Hide' : 'Show'} Scope Preview
                    <span className="toggle-icon">
                      {expandedTemplate === template.id ? '▲' : '▼'}
                    </span>
                  </button>
                </div>

                <div className="template-card-footer">
                  <button
                    className="btn btn-primary btn-block"
                    onClick={() => handleDownload(template)}
                  >
                    Download Template
                  </button>
                  <p className="template-file-name">{template.fileName}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="templates-cta">
        <div className="container">
          <div className="templates-cta-content">
            <h2>Need Custom Proposal Assistance?</h2>
            <p>
              Our team can help customize these templates to match your specific requirements.
              Contact us to discuss your needs and get a tailored proposal.
            </p>
            <div className="templates-cta-buttons">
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

export default ProposalTemplates;
