# CyberShield Website

Professional cybersecurity services website for African and global markets. Built with React and designed for Netlify deployment.

## Project Structure

```
CyberShield/
├── web/                    # Website source code
│   ├── src/               # React source files
│   ├── public/            # Public assets
│   ├── package.json       # Dependencies and scripts
│   └── .gitignore        # Git ignore rules
├── netlify.toml          # Netlify configuration
└── README.md             # This file
```

## Features

- **Pricing Section**: Toggle between Local (Africa) and International pricing with three tiers (Starter, Professional, Enterprise)
- **Service Pages**: Outcome-focused service descriptions with problem statements, solutions, deliverables, and engagement processes
- **Proposal Templates**: Downloadable proposal templates for Security Assessment, DevSecOps, and Managed Security services
- **Contracts & SLAs**: Previewable and downloadable Master Service Agreement (MSA) and Service Level Agreement (SLA)
- **Client Onboarding**: Interactive step-by-step onboarding checklist with progress tracking
- **Responsive Design**: Mobile-first design with clean, professional styling
- **Accessibility**: ARIA labels, semantic HTML, and keyboard navigation support

## Tech Stack

- **React 18** - UI library
- **React Router** - Client-side routing
- **CSS3** - Styling with CSS Variables for theming
- **Create React App** - Build tooling

## Getting Started

### Prerequisites

- Node.js 16+ and npm

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd CyberShield
```

2. Navigate to the web directory and install dependencies:
```bash
cd web
npm install
```

3. Start the development server:
```bash
npm start
```

The site will open at `http://localhost:3000`

### Development Scripts

```bash
# Run linting
npm run lint

# Fix linting issues automatically
npm run lint:fix

# Format code with Prettier
npm run format

# Check code formatting
npm run format:check

# Run both lint and format checks
npm run validate
```

### Building for Production

From the `web` directory:
```bash
cd web
npm run build
```

The production build will be in the `web/build` directory, ready for Netlify deployment.

## Project Structure (Detailed)

```
CyberShield/
├── web/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/          # Reusable components
│   │   │   ├── Header.js
│   │   │   ├── Footer.js
│   │   │   └── Layout.js
│   │   ├── data/                # Data files (JSON-like structure)
│   │   │   ├── pricing.js       # Pricing data (Local/International)
│   │   │   ├── services.js      # Service descriptions
│   │   │   ├── proposalTemplates.js
│   │   │   ├── contracts.js
│   │   │   └── onboarding.js
│   │   ├── pages/               # Page components
│   │   │   ├── Home.js
│   │   │   ├── Pricing.js
│   │   │   ├── Services.js
│   │   │   ├── ServiceDetail.js
│   │   │   ├── ProposalTemplates.js
│   │   │   ├── ContractsSLAs.js
│   │   │   └── ClientOnboarding.js
│   │   ├── App.js               # Main app component with routing
│   │   ├── index.js             # Entry point
│   │   └── index.css            # Global styles
│   ├── package.json
│   ├── .gitignore
│   └── netlify.toml         # Netlify configuration
└── README.md
```

## Updating Content

All content data is located in `web/src/data/`:

### Pricing

Edit `web/src/data/pricing.js` to update pricing tiers and values:

```javascript
export const pricingData = {
  local: {
    currency: 'USD',
    region: 'Africa',
    tiers: [
      {
        name: 'Starter',
        price: '2,500',  // Update price here
        period: 'month',
        services: [...],  // Update services list
        // ... other properties
      },
      // ... other tiers
    ]
  },
  international: {
    // Similar structure for international pricing
  }
};
```

**Key fields to update:**
- `price`: Pricing amount (can be a number string or "Custom")
- `services`: Array of services included in the tier
- `idealFor`: Target client description
- `duration`: Engagement duration
- `description`: Tier description

### Services

Edit `web/src/data/services.js` to update service descriptions:

```javascript
export const services = [
  {
    id: 'security-assessment',
    title: 'Security Assessment',
    problem: '...',           // Update problem statement
    solution: '...',          // Update solution description
    deliverables: [...],      // Update deliverables list
    engagement: [...],        // Update engagement steps
    compliance: '...'         // Update compliance information
  },
  // ... other services
];
```

### Proposal Templates

Edit `web/src/data/proposalTemplates.js` to update template information:

```javascript
export const proposalTemplates = [
  {
    id: 'security-assessment',
    title: 'Security Assessment Proposal',
    purpose: '...',           // Update purpose
    whenToUse: '...',         // Update when to use
    scopePreview: [...],      // Update scope preview items
    fileName: '...'           // Update file name
  },
  // ... other templates
];
```

**Note**: To make templates downloadable, you'll need to:
1. Place actual template files (PDF/DOCX) in `web/public/templates/` directory
2. Update `downloadUrl` in the data file to point to `/templates/filename.ext`
3. Update the `handleDownload` function in `web/src/pages/ProposalTemplates.js` to trigger actual downloads

### Contracts & SLAs

Edit `web/src/data/contracts.js` to update contract information:

```javascript
export const contractsData = {
  msa: {
    keySections: [...],       // Update MSA sections
    fileName: '...'           // Update file name
  },
  sla: {
    responseTimes: [...],     // Update response times
    guarantees: [...],        // Update service guarantees
    fileName: '...'           // Update file name
  }
};
```

**Note**: To make contracts downloadable/previewable:
1. Place PDF files in `web/public/contracts/` directory
2. Update `downloadUrl` in the data file
3. Update download/preview handlers in `web/src/pages/ContractsSLAs.js` if needed

### Client Onboarding

Edit `web/src/data/onboarding.js` to update onboarding steps:

```javascript
export const onboardingSteps = [
  {
    id: 1,
    title: 'Initial Consultation',
    description: '...',       // Update description
    details: [...],           // Update key activities
    deliverables: [...],      // Update deliverables
    estimatedTime: '...'      // Update time estimate
  },
  // ... other steps
];
```

### Adding New Services

1. Add service data to `web/src/data/services.js`
2. The service will automatically appear on the Services page and can be accessed via `/services/{service-id}`

### Adding New Pages

1. Create a new component in `web/src/pages/`
2. Add route in `web/src/App.js`
3. Add navigation link in `web/src/components/Header.js` and `web/src/components/Footer.js` if needed

## Design System

### Colors

- **Primary (Sky Blue)**: `#5B9BD5`
- **Primary Dark**: `#4A8BC2`
- **Primary Light**: `#7AB3E0`
- **Accent (Gold)**: `#D4AF37`
- **Accent Dark**: `#B8941F`
- **Accent Light**: `#E5C866`

Colors are defined as CSS variables in `web/src/index.css` for easy customization.

### Typography

- **Font Family**: Inter (Google Fonts)
- **Base Font Size**: 16px
- **Headings**: Semibold (600), varying sizes

### Spacing

Uses consistent spacing scale defined as CSS variables:
- `--spacing-xs`: 0.5rem
- `--spacing-sm`: 1rem
- `--spacing-md`: 1.5rem
- `--spacing-lg`: 2rem
- `--spacing-xl`: 3rem
- `--spacing-2xl`: 4rem

## Code Quality

### Linting

The project uses ESLint with React App configuration. Run linting with:

```bash
npm run lint
```

To automatically fix linting issues:

```bash
npm run lint:fix
```

### Formatting

The project uses Prettier for code formatting. Format code with:

```bash
npm run format
```

To check formatting without making changes:

```bash
npm run format:check
```

### Pre-commit Validation

Before committing, validate your code:

```bash
npm run validate
```

This runs both linting and format checks.

## Deployment

### Netlify

The site is configured for Netlify deployment:

1. Push code to your repository
2. Connect repository to Netlify
3. In Netlify dashboard, set the base directory to `web`
4. Netlify will detect the build settings from `web/netlify.toml`
5. Build command: `npm install && npm run build` (runs from web directory)
6. Publish directory: `build` (relative to web directory)

**Note**: Since `netlify.toml` is in the `web` directory, you need to set the base directory to `web` in the Netlify dashboard (Site settings → Build & deploy → Build settings → Base directory: `web`). Alternatively, you can copy `netlify.toml` to the repository root if you prefer Netlify's auto-detection.

The `netlify.toml` file includes a redirect rule for client-side routing.

### Manual Deployment

1. Navigate to the web directory and build the production bundle:
```bash
cd web
npm run build
```

2. Deploy the `web/build` directory to your hosting service
3. Configure your server to redirect all routes to `index.html` for client-side routing

## Accessibility

The site includes:
- Semantic HTML elements
- ARIA labels and roles
- Keyboard navigation support
- Focus indicators
- Screen reader friendly structure
- Sufficient color contrast

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## License

MIT License - see LICENSE file for details

## Support

For questions or issues, please contact the development team.
