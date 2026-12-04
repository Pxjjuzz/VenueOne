# VenueOne liquid-glass redesign verification

4 December 2026

## Scope

Replaced the homepage composition and visual system with original generated architectural artwork, large Manrope typography, an interactive dimensional pavilion, a scroll-expanding illustration and glass navigation. Rebuilt About and How it works, restyled contact, owner onboarding, discovery, booking presentation, sign-in, shared dashboards and PWA surfaces. Added a folded V/1 logo and matching launcher icons. Original website and PWA color tokens remain.

MATLYNX source was inspected locally for its dock, architecture, blur reveal and scroll-expand interactions. The new implementations use the existing Framer Motion dependency. Glass is a CSS browser approximation of the requested Apple-inspired material.

No changes to backend queries, actions, API routes, schema or payment handling. Booking widget changes are presentation classes. Service worker changes only bump the shell cache version.

## Validation

- ESLint and TypeScript passed.
- Existing regression suite: 83 tests passed across 11 files.
- Production compilation and type checking passed with `npm run build -- --webpack`.
- `git diff --check` passed using repository line-ending settings.
- No backend file differences under `src/lib`, `src/app/actions`, `src/app/api` or `supabase`.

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

The landing and login pages have no dock. Public layouts omit it, while the PWA uses the existing session lookup to display it only after sign-in. Guest PWA screens retain a sign-in link. The landing page has no search form. A locally stored 198 KB WebP supplies the original concept background. Login artwork is scaled inside a separate clipped stage; desktop visual inspection confirms no overlap with either text block.
