# VenueOne: immersive glass redesign

The user rejected the initial editorial redesign and explicitly requested a complete visual change, MATLYNX animations, Apple-inspired liquid blur, a sliding dock and a replacement logo. That request overrides the skill's default glass dose cap. No further design approval is required.

Keep the existing forest green, cream and lime tokens, including the PWA's scoped green. Replace the serif journal look with large, tightly tracked Manrope headings, full-bleed real venue photography and translucent navigation. ENERGY 4 / RHYTHM 4 / MOTION 4.

MATLYNX reference inspected locally: LiquidGlassNav.tsx, landing/ScrollExpand.tsx, Architecture.tsx and FadeContent.tsx. Adapt the interactions to Next.js: spring-driven sliding dock lens with hover magnification and hold/swipe, pointer-reactive CSS 3D pavilion with scroll-lifted roof, clipped scroll expansion, staggered blur reveals and route entrances. No autoplay loops. Respect reduced motion and preserve keyboard links.

The new V/1 folded monogram is geometric rather than a doorway pictogram. A lowercase custom-spaced wordmark complements it. Generate matching launcher icons.

Glass is functional: floating navigation, search controls and contextual overlays. Legible translucent fills sit beneath text; borders and inner highlights describe the material. CSS backdrop-filter is a browser approximation, not the native Apple rendering system. Solid fallbacks support browsers without blur.

The home hero and expanding story use original generated architectural backdrops: separate landscape and portrait WebP assets selected with responsive picture sources. Landing category artwork is also conceptual, without querying venue inventory. Never invent listings or ratings. The landing page has no search form or dock and is only shown to signed-out visitors. Signed-in visitors go to their role's dashboard. Venue discovery, detail, onboarding, PWA screens and catalog APIs require authentication. Signed-in venue browsing includes the dock. Login artwork occupies its own clipped stage so it cannot overlap text.

Rebuild shared navigation, cards, form surfaces, dashboard and PWA chrome so the identity extends beyond the homepage. Keep all server actions, database access, prices, booking permissions and payment behavior unchanged. Fixed docks reserve bottom space and respect safe areas. Hide the PWA dock on the existing immersive detail routes.

The latest request extends the original frontend scope to authentication gates and signed-in redirects. Preserve booking calculations, payment handling, database schema and existing session verification. The offline fallback stays public and contains no venue or account data.
