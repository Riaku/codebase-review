# frontend

Browser/client-side code: SPAs, SSR apps, browser-exposed surface.

## Detection signals

- `package.json` with React, Vue, Angular, Svelte, Next.js, or Nuxt
- Browser bundles, HTML templates, hydration code

## Stack quick-map

- React/Vue/Angular SPA or SSR → web-client-security (+ backend categories if a server is in the same repo)
- Marketing or SEO surface (sitemaps, meta tags, canonical URLs, Core Web Vitals) → seo-web-quality
- SPA/SSR calls its own API → web-api-security
- Tokens or secrets shipped in the bundle → secrets-crypto
- Cookie banners or consent UI present → compliance-privacy
- Third-party scripts or CDN assets loaded → supply-chain
