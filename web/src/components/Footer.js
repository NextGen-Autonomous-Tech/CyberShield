import React from 'react';
import { Link } from 'react-router-dom';
import './Footer.css';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  const footerLinks = {
    services: [
      { path: '/services/security-assessment', label: 'Security Assessment' },
      { path: '/services/devsecops', label: 'DevSecOps Integration' },
      { path: '/services/managed-security', label: 'Managed Security' },
      { path: '/services/compliance', label: 'Compliance & Certification' }
    ],
    resources: [
      { path: '/pricing', label: 'Pricing' },
      { path: '/resources', label: 'Proposal Templates' },
      { path: '/contracts', label: 'Contracts & SLAs' },
      { path: '/onboarding', label: 'Client Onboarding' }
    ],
    company: [
      { path: '/', label: 'About' },
      { path: '/', label: 'Contact' },
      { path: '/', label: 'Privacy Policy' },
      { path: '/', label: 'Terms of Service' }
    ]
  };

  return (
    <footer className="footer" role="contentinfo">
      <div className="container">
        <div className="footer-content">
          <div className="footer-section">
            <Link to="/" className="footer-logo">
              <span className="logo-icon">🛡️</span>
              <span className="logo-text">CyberShield</span>
            </Link>
            <p className="footer-description">
              Professional cybersecurity services for African and global markets.
              Protecting your business with expert security solutions.
            </p>
          </div>

          <div className="footer-section">
            <h4 className="footer-heading">Services</h4>
            <ul className="footer-links">
              {footerLinks.services.map((link) => (
                <li key={link.path}>
                  <Link to={link.path}>{link.label}</Link>
                </li>
              ))}
            </ul>
          </div>

          <div className="footer-section">
            <h4 className="footer-heading">Resources</h4>
            <ul className="footer-links">
              {footerLinks.resources.map((link) => (
                <li key={link.path}>
                  <Link to={link.path}>{link.label}</Link>
                </li>
              ))}
            </ul>
          </div>

          <div className="footer-section">
            <h4 className="footer-heading">Company</h4>
            <ul className="footer-links">
              {footerLinks.company.map((link, index) => (
                <li key={index}>
                  <Link to={link.path}>{link.label}</Link>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="footer-bottom">
          <p className="footer-copyright">
            &copy; {currentYear} CyberShield. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;

