// Pricing data - Update these values as needed
export const pricingData = {
  local: {
    currency: 'USD',
    region: 'Africa',
    tiers: [
      {
        name: 'Starter',
        price: '2,500',
        period: 'month',
        description: 'Perfect for small businesses getting started with cybersecurity',
        idealFor: 'Small businesses (1-20 employees)',
        duration: '3-6 months',
        services: [
          'Basic security assessment',
          'Vulnerability scanning (quarterly)',
          'Security awareness training',
          'Monthly security reports',
          'Email support',
          'Compliance checklist review'
        ],
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      },
      {
        name: 'Professional',
        price: '5,000',
        period: 'month',
        description: 'Comprehensive security for growing organizations',
        idealFor: 'Medium businesses (21-100 employees)',
        duration: '6-12 months',
        services: [
          'Comprehensive security assessment',
          'Vulnerability scanning (monthly)',
          'Penetration testing (bi-annually)',
          'Security awareness training program',
          'DevSecOps integration support',
          'Weekly security reports',
          'Priority email & phone support',
          'Incident response planning',
          'Compliance framework guidance (ISO 27001, NIST)'
        ],
        popular: true,
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      },
      {
        name: 'Enterprise',
        price: 'Custom',
        period: '',
        description: 'Tailored security solutions for large organizations',
        idealFor: 'Large enterprises (100+ employees)',
        duration: '12+ months',
        services: [
          'Full security audit & assessment',
          'Continuous vulnerability monitoring',
          'Regular penetration testing',
          '24/7 security operations center (SOC)',
          'Advanced threat detection & response',
          'Custom DevSecOps pipeline implementation',
          'Dedicated security consultant',
          'Daily security reports & dashboards',
          'Compliance certification support',
          'Custom SLA guarantees',
          'On-site security workshops'
        ],
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      }
    ]
  },
  international: {
    currency: 'USD',
    region: 'International',
    tiers: [
      {
        name: 'Starter',
        price: '3,500',
        period: 'month',
        description: 'Perfect for small businesses getting started with cybersecurity',
        idealFor: 'Small businesses (1-20 employees)',
        duration: '3-6 months',
        services: [
          'Basic security assessment',
          'Vulnerability scanning (quarterly)',
          'Security awareness training',
          'Monthly security reports',
          'Email support',
          'Compliance checklist review'
        ],
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      },
      {
        name: 'Professional',
        price: '7,500',
        period: 'month',
        description: 'Comprehensive security for growing organizations',
        idealFor: 'Medium businesses (21-100 employees)',
        duration: '6-12 months',
        services: [
          'Comprehensive security assessment',
          'Vulnerability scanning (monthly)',
          'Penetration testing (bi-annually)',
          'Security awareness training program',
          'DevSecOps integration support',
          'Weekly security reports',
          'Priority email & phone support',
          'Incident response planning',
          'Compliance framework guidance (ISO 27001, NIST, GDPR)'
        ],
        popular: true,
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      },
      {
        name: 'Enterprise',
        price: 'Custom',
        period: '',
        description: 'Tailored security solutions for large organizations',
        idealFor: 'Large enterprises (100+ employees)',
        duration: '12+ months',
        services: [
          'Full security audit & assessment',
          'Continuous vulnerability monitoring',
          'Regular penetration testing',
          '24/7 security operations center (SOC)',
          'Advanced threat detection & response',
          'Custom DevSecOps pipeline implementation',
          'Dedicated security consultant',
          'Daily security reports & dashboards',
          'Multi-region compliance support (GDPR, CCPA, etc.)',
          'Custom SLA guarantees',
          'On-site security workshops'
        ],
        cta: {
          primary: 'Request Proposal',
          secondary: 'Book Consultation'
        }
      }
    ]
  }
};

