# VenueOne liquid-glass redesign verification

4 December 2026

## Scope

Replaced the homepage composition and visual system with original generated architectural artwork, large Manrope typography, an interactive dimensional pavilion, a scroll-expanding illustration and glass navigation. Rebuilt About and How it works, restyled contact, owner onboarding, discovery, booking presentation, sign-in, shared dashboards and PWA surfaces. Added a folded V/1 logo and matching launcher icons. Original website and PWA color tokens remain.

MATLYNX source was inspected locally for its dock, architecture, blur reveal and scroll-expand interactions. The new implementations use the existing Framer Motion dependency. Glass is a CSS browser approximation of the requested Apple-inspired material.

The initial redesign changed presentation only. The follow-up access-control request adds existing-session checks to venue pages and APIs, authenticated landing redirects, private API caching and a public offline-only route group. Schema, booking calculations and payment handling are unchanged.

## Validation

- ESLint and TypeScript passed.
- Regression suite: 97 tests passed across 13 files, including 14 new access-control and redirect cases.
- Production compilation and type checking passed with `npm run build -- --webpack`.
- `git diff --check` passed using repository line-ending settings.
- Authentication guards added to the four catalog/availability endpoints. No schema or payment changes.

## Browser checks

Headless Chrome against the local development preview, with an isolated profile.

- Eight routes (`/`, `/halls`, `/grounds`, `/about`, `/how-it-works`, `/contact`, `/app`, `/auth/sign-in`) checked at 320, 390, 768, 1024 and 1440 pixels. No document horizontal overflow or uncaught browser exceptions.
- Phone homepage and PWA, desktop homepage and pavilion visually inspected. Pavilion framing adjusted to keep the model clear of its button and caption.
- Menu opens and Escape closes it.
- Landing search was removed per the final request. Venue discovery retains its existing search and filters.
- Existing venue detail opens, calendar advances a month and gallery changes photographs.
- PWA filters open and Escape closes them; category, Bookings and Account navigation were checked before restricting the dock to signed-in users.
- Every unique internal homepage destination returns HTTP 200, with protected routes following their existing sign-in flow.
- Dock hover changes the lens transform; pointer drag from Home to Grounds navigated correctly before restricting the dock to authenticated screens. Native anchor dragging was disabled to avoid cancelling the gesture.
- Pavilion roof transform changes on Lift the roof; Reset clears its pressed state.
- Scrolling changes the expanding artwork's clip path.
- Reduced-motion preference removes the sticky expanding scene and disables entrance motion.

## Limits

No payment, cancellation, owner submission or other database mutation was performed. Authenticated customer, owner and administrator workflows were not exercised end to end. PWA responsive pages and navigation were checked in Chrome; installation on physical iOS/Android devices was not tested. Default Turbopack production bundling previously failed in the local worker environment; the Webpack build works without changing project configuration.

## Final refinements

The landing and login pages have no dock or venue search. Signed-in users cannot remain on the landing page; they are redirected to their role's dashboard. The PWA requires sign-in. A 198 KB landscape WebP and a separately generated 271 KB portrait WebP supply the original concept backgrounds. Login artwork is scaled inside a separate clipped stage; desktop visual inspection confirms no overlap with either text block.

## Authentication and portrait-image checks

- Browser direct navigation to halls, grounds, valid and invalid venue slugs, PWA explore/detail/account/bookings, and owner onboarding redirects anonymous visitors to sign-in.
- All four catalog and availability API endpoints return 401 anonymously. Unit tests also verify 403 for suspended users, no data reads before denial, and private/no-store caching for signed-in catalog responses.
- Landing redirect tests cover customer, approved owner, pending owner, administrator and suspended users.
- Browser currentSrc confirms portrait artwork at 390px and landscape artwork at 1440px. Phone screenshot at 2x pixel density visually inspected; no horizontal overflow or public dock.
- Offline fallback remains available without login and the sitemap omits protected venue routes.
- No uncaught browser exceptions during these checks. Signed-in redirects were tested with mocked verified sessions; live Google OAuth was not performed.

## Shared installed-app and website screens — 5 December 2026

- Removed Home from the website dock; four destinations remain: Halls, Grounds, Bookings and Account. Drag positions now use the actual track width.
- Inspected the Android Bubblewrap manifest and generated Android intent filter. Version 1 opens the live production `/app` route and claims domain-wide HTTPS links. It does not bundle an old copy of the page UI.
- Legacy `/app` explore, venue, booking and account GET/HEAD requests redirect to the corresponding redesigned website routes. Search, category, dates and booking filters are preserved; price caps convert from paise to rupees. POST requests, receipts and the offline fallback are excluded.
- The PWA starts at `/halls`, retaining `/app` as its stable installation identity. Its shortcuts use the shared website routes.
- Worker registration now applies to all routes, checks for updates when the app resumes, bypasses the HTTP cache for worker scripts, and offers a Refresh button on controller changes instead of interrupting forms with an automatic reload.
- Routing regression coverage added; suite now has 115 passing tests. Physical installation on the user's iQOO Z7 remains untested.
