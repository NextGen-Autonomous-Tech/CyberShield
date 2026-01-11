import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { onboardingSteps } from '../data/onboarding';
import './ClientOnboarding.css';

const ClientOnboarding = () => {
  const [completedSteps, setCompletedSteps] = useState(new Set());

  const toggleStep = (stepId) => {
    const newCompleted = new Set(completedSteps);
    if (newCompleted.has(stepId)) {
      newCompleted.delete(stepId);
    } else {
      newCompleted.add(stepId);
    }
    setCompletedSteps(newCompleted);
  };

  const completedCount = completedSteps.size;
  const totalSteps = onboardingSteps.length;
  const progressPercentage = (completedCount / totalSteps) * 100;

  const handleDownloadPDF = () => {
    // In a real implementation, this would download the onboarding PDF
    console.log('Downloading onboarding checklist PDF');
    alert('In production, this would download: CyberShield_Client_Onboarding_Checklist.pdf');
  };

  return (
    <div className="client-onboarding-page">
      <section className="onboarding-hero">
        <div className="container">
          <div className="onboarding-hero-content">
            <h1>Client Onboarding</h1>
            <p>Step-by-step checklist to guide you through the onboarding process</p>
          </div>
        </div>
      </section>

      <section className="onboarding-content">
        <div className="container">
          {/* Progress Overview */}
          <div className="onboarding-progress">
            <div className="progress-header">
              <h2>Your Progress</h2>
              <div className="progress-stats">
                <span className="progress-count">
                  {completedCount} of {totalSteps} completed
                </span>
                <span className="progress-percentage">
                  {Math.round(progressPercentage)}%
                </span>
              </div>
            </div>
            <div className="progress-bar-container">
              <div
                className="progress-bar"
                style={{ width: `${progressPercentage}%` }}
                role="progressbar"
                aria-valuenow={completedCount}
                aria-valuemin="0"
                aria-valuemax={totalSteps}
                aria-label={`Onboarding progress: ${completedCount} of ${totalSteps} steps completed`}
              >
                <span className="progress-bar-fill"></span>
              </div>
            </div>
          </div>

          {/* Download PDF Button */}
          <div className="onboarding-download">
            <button className="btn btn-secondary" onClick={handleDownloadPDF}>
              📄 Download Onboarding Checklist PDF
            </button>
          </div>

          {/* Onboarding Steps */}
          <div className="onboarding-steps">
            {onboardingSteps.map((step, index) => {
              const isCompleted = completedSteps.has(step.id);
              const isActive = index === 0 || completedSteps.has(onboardingSteps[index - 1].id);

              return (
                <div
                  key={step.id}
                  className={`onboarding-step ${isCompleted ? 'completed' : ''} ${!isActive && !isCompleted ? 'inactive' : ''}`}
                >
                  <div className="step-header">
                    <div className="step-number-container">
                      <div
                        className={`step-number ${isCompleted ? 'completed' : ''}`}
                        onClick={() => isActive && toggleStep(step.id)}
                        role="checkbox"
                        aria-checked={isCompleted}
                        aria-label={`Step ${step.id}: ${step.title} - ${isCompleted ? 'completed' : 'not completed'}`}
                        tabIndex={isActive ? 0 : -1}
                        onKeyDown={(e) => {
                          if (isActive && (e.key === 'Enter' || e.key === ' ')) {
                            e.preventDefault();
                            toggleStep(step.id);
                          }
                        }}
                      >
                        {isCompleted ? '✓' : step.id}
                      </div>
                      {index < onboardingSteps.length - 1 && (
                        <div className={`step-connector ${isCompleted ? 'completed' : ''}`}></div>
                      )}
                    </div>
                    <div className="step-content">
                      <div className="step-header-content">
                        <h3>{step.title}</h3>
                        <div className="step-meta">
                          <span className="step-time">⏱ {step.estimatedTime}</span>
                        </div>
                      </div>
                      <p className="step-description">{step.description}</p>

                      {/* Step Details */}
                      <div className="step-details">
                        <h4>Key Activities:</h4>
                        <ul>
                          {step.details.map((detail, detailIndex) => (
                            <li key={detailIndex}>{detail}</li>
                          ))}
                        </ul>
                      </div>

                      {/* Deliverables */}
                      <div className="step-deliverables">
                        <h4>Deliverables:</h4>
                        <ul>
                          {step.deliverables.map((deliverable, deliverableIndex) => (
                            <li key={deliverableIndex}>{deliverable}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <section className="onboarding-cta">
        <div className="container">
          <div className="onboarding-cta-content">
            <h2>Ready to Begin?</h2>
            <p>
              If you're ready to start the onboarding process, contact us to schedule your initial consultation 
              and begin Step 1 of the checklist.
            </p>
            <div className="onboarding-cta-buttons">
              <Link to="/onboarding" className="btn btn-primary btn-large">
                Schedule Consultation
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

export default ClientOnboarding;

