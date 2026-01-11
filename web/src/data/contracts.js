// Contracts & SLAs data
export const contractsData = {
  overview: {
    title: 'Our Engagement Model',
    description:
      'CyberShield operates with transparent, professional agreements designed to protect both parties while enabling successful security engagements.',
    keyPoints: [
      'Standardized agreements for faster onboarding',
      'Clear scope boundaries and expectations',
      'Defined service levels and response times',
      'Strong data protection and confidentiality commitments',
      'Flexible terms to accommodate different engagement types',
    ],
  },
  msa: {
    title: 'Master Service Agreement (MSA)',
    description:
      'The MSA establishes the general terms and conditions governing all services provided by CyberShield. This foundational agreement covers commercial terms, responsibilities, and legal protections for both parties.',
    keySections: [
      {
        title: 'Service Terms',
        content:
          'Defines the general terms under which services will be provided, including service descriptions, delivery methods, and quality standards.',
      },
      {
        title: 'Intellectual Property',
        content:
          'Clarifies ownership of intellectual property, deliverables, and work products created during the engagement.',
      },
      {
        title: 'Payment Terms',
        content:
          'Establishes billing cycles, payment methods, invoicing procedures, and terms for payment.',
      },
      {
        title: 'Term and Termination',
        content:
          'Defines the duration of the agreement, renewal terms, and conditions for termination by either party.',
      },
      {
        title: 'Limitation of Liability',
        content:
          'Sets forth liability limitations and indemnification provisions to protect both parties.',
      },
      {
        title: 'Confidentiality',
        content:
          'Establishes obligations for protecting confidential information shared during the engagement.',
      },
    ],
    downloadUrl: '#',
    fileName: 'CyberShield_Master_Service_Agreement.pdf',
  },
  sla: {
    title: 'Service Level Agreement (SLA)',
    description:
      'The SLA defines specific service levels, performance metrics, and response times for CyberShield services. This agreement ensures accountability and sets clear expectations for service delivery.',
    responseTimes: [
      {
        priority: 'Critical',
        description: 'Security incidents or system outages affecting production',
        initialResponse: '1 hour',
        resolutionTarget: '4 hours',
        availability: '24/7',
      },
      {
        priority: 'High',
        description: 'High-severity vulnerabilities or significant security concerns',
        initialResponse: '4 business hours',
        resolutionTarget: '1 business day',
        availability: 'Business hours',
      },
      {
        priority: 'Medium',
        description: 'Moderate security issues or general service requests',
        initialResponse: '1 business day',
        resolutionTarget: '3 business days',
        availability: 'Business hours',
      },
      {
        priority: 'Low',
        description: 'General inquiries or non-urgent requests',
        initialResponse: '2 business days',
        resolutionTarget: '5 business days',
        availability: 'Business hours',
      },
    ],
    guarantees: [
      {
        title: 'Uptime & Availability',
        content: '99.5% uptime guarantee for managed security services and monitoring platforms',
      },
      {
        title: 'Response Times',
        content: 'Guaranteed response times as defined in the SLA based on priority levels',
      },
      {
        title: 'Reporting',
        content:
          'Regular security reports delivered according to schedule (weekly, monthly, or as agreed)',
      },
      {
        title: 'Data Protection',
        content:
          'All client data encrypted in transit and at rest, with secure storage and access controls',
      },
    ],
    confidentiality: [
      'Strict confidentiality obligations for all client information',
      'No disclosure of client data to third parties without consent',
      'Secure handling and storage of sensitive information',
      'Compliance with applicable data protection regulations',
      'Non-disclosure agreements with all team members',
    ],
    scopeBoundaries: [
      'Clear definition of included services and deliverables',
      'Explicit identification of out-of-scope services',
      'Change management process for scope modifications',
      'Standard service hours and availability',
      'Geographic coverage and limitations',
    ],
    downloadUrl: '#',
    fileName: 'CyberShield_Service_Level_Agreement.pdf',
  },
};
