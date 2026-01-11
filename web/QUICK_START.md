# Quick Start Guide

## First Time Setup

1. **Navigate to the web directory:**
   ```bash
   cd web
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

4. **Open browser:**
   Navigate to `http://localhost:3000`

## Common Tasks

### Update Pricing

Edit `src/data/pricing.js`:
- Change prices in the `price` field
- Update services lists in `services` arrays
- Modify tier descriptions and durations

### Update Service Descriptions

Edit `src/data/services.js`:
- Modify `problem`, `solution`, `deliverables`, `engagement` for each service
- Add new services by adding objects to the `services` array

### Add Template Files

1. Place template files (PDF/DOCX) in `public/templates/`
2. Update `downloadUrl` in `src/data/proposalTemplates.js`
3. Update download handler in `src/pages/ProposalTemplates.js` if needed

### Add Contract Files

1. Place contract PDFs in `public/contracts/`
2. Update `downloadUrl` in `src/data/contracts.js`
3. Update download/preview handlers in `src/pages/ContractsSLAs.js` if needed

### Build for Production

From the `web` directory:
```bash
cd web
npm run build
```

Output will be in the `build/` directory (inside `web/`).

### Deploy to Netlify

1. Push code to your Git repository
2. Connect repository to Netlify
3. In Netlify dashboard, set the base directory to `web`
4. Netlify will detect build settings from `netlify.toml` in the web directory
5. Deploy!

**Note**: Since `netlify.toml` is in the `web` directory, set the base directory to `web` in Netlify (Site settings → Build & deploy → Build settings → Base directory: `web`).

## File Locations

All paths are relative to the `web` directory:

- **Pricing Data**: `src/data/pricing.js`
- **Services Data**: `src/data/services.js`
- **Proposal Templates**: `src/data/proposalTemplates.js`
- **Contracts**: `src/data/contracts.js`
- **Onboarding Steps**: `src/data/onboarding.js`
- **Styles**: `src/index.css` (global styles), individual CSS files per component/page
- **Components**: `src/components/`
- **Pages**: `src/pages/`

## Color Customization

Edit CSS variables in `src/index.css`:

```css
:root {
  --color-primary: #5B9BD5;      /* Sky Blue */
  --color-primary-dark: #4A8BC2;
  --color-primary-light: #7AB3E0;
  --color-accent: #D4AF37;        /* Gold */
  --color-accent-dark: #B8941F;
  --color-accent-light: #E5C866;
}
```

## Need Help?

Refer to the main [README.md](../README.md) for detailed documentation.
