-- Oval Box Arena, Chandapura.
--
-- A platform-managed sports-ground listing seeded from public venue
-- information. The operator has not verified the details yet, so the listing is
-- explicitly marked provisional and demo. Hourly booking uses the existing
-- venue_pricing 'hour' slot and the existing venue-level booking_slots guard,
-- which means football and box cricket share one turf resource and can never
-- double-book the same hour.
--
-- Everything here is idempotent so the migration can be re-run.

-- Operating windows such as 05:00 to 01:00 next day cannot satisfy the original
-- "closes_at > opens_at" check. The flag keeps every existing row valid and only
-- allows the inverted range when the venue says it closes after midnight.
alter table venue_hours
  add column if not exists closes_next_day boolean not null default false;

alter table venue_hours drop constraint if exists venue_hours_check;
alter table venue_hours drop constraint if exists venue_hours_time_window_check;
do $$
declare constraint_row record;
begin
  -- The original check was created inline, so its generated name is not stable
  -- across databases. Drop every check that constrains the closing time.
  for constraint_row in
    select conname
    from pg_constraint
    where conrelid = 'venue_hours'::regclass
      and contype = 'c'
      and pg_get_constraintdef(oid) ilike '%closes_at%'
  loop
    execute format('alter table venue_hours drop constraint %I', constraint_row.conname);
  end loop;
end $$;
alter table venue_hours
  add constraint venue_hours_time_window_check
  check (is_closed or closes_next_day or closes_at > opens_at);

-- Sport is recorded on the booking without changing how slots are reserved.
-- Both columns are nullable, so every existing booking remains valid.
alter table bookings add column if not exists sport text;
alter table bookings add column if not exists resource text;

insert into venues (
  owner_id,
  name,
  slug,
  category,
  description,
  address_line,
  city,
  state,
  pincode,
  latitude,
  longitude,
  contact_name,
  contact_phone,
  contact_email,
  capacity,
  length_m,
  width_m,
  attributes,
  booking_policy,
  payment_window_minutes,
  accepting_bookings,
  status,
  published_at
)
values (
  null,
  'Oval Box Arena',
  'oval-box-arena-chandapura',
  'ground',
  $description$Oval Box Arena is a multipurpose outdoor sports arena in Chandapura, near Heelalige, Bengaluru. The arena is built around an artificial turf of approximately 15,000 sq ft, measuring around 140 by 108 feet and enclosed by protective perimeter netting up to about 40 feet high.

The turf is used for box cricket, five-a-side and seven-a-side football, pickleball and 3x3 basketball, with floodlights for evening play. Three outdoor pickleball courts and one convertible 3x3 basketball court are advertised. Volleyball and RC racing are subject to confirmation.

As a bookable sports ground and outdoor playground for local teams, the arena supports practice sessions, weekend matches, corporate tournaments, community games and outdoor sports events. The listing is compiled from public information and remains provisional until the operator verifies the details.$description$,
  'Chandapura, Heelalige',
  'Bengaluru',
  'Karnataka',
  '560081',
  null,
  null,
  'Oval Box Arena bookings',
  '+917090099122',
  null,
  null,
  null,
  null,
  $attributes${
    "kind": "ground",
    "categoryLabel": "Grounds & Sports Arenas",
    "venueType": "Multipurpose Sports Arena",
    "groundType": "Multipurpose sports turf",
    "surfaceType": "Artificial turf",
    "locality": "Chandapura",
    "district": "Bengaluru Urban",
    "sports": ["Box cricket", "Football", "Pickleball", "Basketball"],
    "sportsPendingConfirmation": ["Volleyball", "RC racing"],
    "bookableSports": [
      { "name": "Box cricket", "resource": "main-turf" },
      { "name": "5-a-side football", "resource": "main-turf" },
      { "name": "7-a-side football", "resource": "main-turf" }
    ],
    "bookableResources": [
      {
        "key": "main-turf",
        "label": "Main turf",
        "sports": ["Box cricket", "5-a-side football", "7-a-side football"]
      }
    ],
    "bookingUnit": "hour",
    "lighting": true,
    "washrooms": true,
    "changingRooms": false,
    "parking": true,
    "mapsUrl": "https://www.google.com/maps/search/?api=1&query=Oval+Box+Arena+Chandapura",
    "seoTitle": "Oval Box Arena, Chandapura | Sports turf in Bengaluru | VenueOne",
    "seoDescription": "Book Oval Box Arena in Chandapura, Bengaluru by the hour for box cricket, football, pickleball and 3x3 basketball. See turf specifications, facilities, pricing and live hourly availability.",
    "provisional": true,
    "verificationStatus": "provisional",
    "demo": true,
    "demoMode": true,
    "highlights": [
      "Approximately 15,000 sq ft of artificial turf",
      "Box cricket, 5-a-side and 7-a-side football",
      "Three advertised outdoor pickleball courts",
      "One convertible 3x3 basketball court",
      "Protective perimeter netting and floodlights",
      "Open 05:00 to 01:00, all seven days",
      "Parking for cars and two-wheelers"
    ],
    "specifications": [
      { "label": "Turf area", "value": "Approximately 15,000 sq ft" },
      { "label": "Turf dimensions", "value": "Approximately 140 x 108 ft" },
      { "label": "Enclosure height", "value": "Approximately 40 ft" },
      { "label": "Surface", "value": "Artificial turf" },
      { "label": "Perimeter", "value": "Protective netting" },
      { "label": "Lighting", "value": "Floodlights" },
      { "label": "Layout", "value": "Multipurpose area" }
    ],
    "capacityNotes": [
      { "label": "5-a-side football", "value": "12 to 14 players" },
      { "label": "7-a-side football", "value": "14 to 18 players" },
      { "label": "Pickleball", "value": "Three advertised outdoor courts" },
      { "label": "3x3 basketball", "value": "One convertible court" },
      { "label": "Box cricket", "value": "Capacity not verified" },
      { "label": "Spectators", "value": "Capacity not verified" },
      { "label": "Overall arena", "value": "Capacity not verified" }
    ],
    "pricingNotes": [
      { "label": "Main turf booking (demo rate)", "value": "Rs 2,000 per hour" },
      { "label": "Monday to Thursday reference", "value": "Rs 2,000 per hour" },
      { "label": "Friday to Sunday reference", "value": "Rs 2,400 per hour" },
      { "label": "Pickleball paddle rental", "value": "Rs 100 per paddle per hour" },
      { "label": "Bulk events", "value": "Rs 80 per person, subject to confirmation" }
    ],
    "hourlyPricing": {
      "weekdayPaise": 200000,
      "weekendPaise": 240000,
      "bookablePaise": 200000,
      "currency": "INR"
    },
    "rules": [
      "Metal studs are not permitted on the turf.",
      "Sports footwear is recommended.",
      "External coaches are not allowed.",
      "Cricket players must bring their own balls.",
      "Outside food is restricted during events.",
      "Damage to rented equipment may incur charges.",
      "Pickleball balls may need to be purchased at the venue.",
      "Follow staff instructions during play.",
      "Rain rescheduling follows the operator's policy.",
      "Bulk events may incur additional charges, subject to confirmation."
    ],
    "contacts": [
      { "label": "Primary contact", "value": "+91 70900 99122" },
      { "label": "Secondary contact", "value": "+91 96200 00961" }
    ],
    "unpricedFacilities": [
      "Pickleball courts",
      "3x3 basketball court",
      "Volleyball",
      "RC racing"
    ],
    "galleryNote": "No venue photographs have been supplied. An illustrative placeholder is shown until the operator provides images."
  }$attributes$::jsonb,
  'instant',
  30,
  true,
  'approved',
  now()
)
on conflict (slug) do nothing;

insert into venue_amenities (venue_id, name)
select v.id, a.name
from venues v
cross join (
  values
    ('Car parking'),
    ('Two-wheeler parking'),
    ('Floodlights'),
    ('Wi-Fi'),
    ('Drinking water'),
    ('Restrooms'),
    ('Shower rooms'),
    ('Generator backup'),
    ('First aid'),
    ('Executive lounge'),
    ('Food and refreshments'),
    ('Protective netting'),
    ('Sports equipment rental')
) as a(name)
where v.slug = 'oval-box-arena-chandapura'
on conflict do nothing;

insert into venue_pricing (venue_id, slot, amount_paise)
select v.id, 'hour', 200000
from venues v
where v.slug = 'oval-box-arena-chandapura'
on conflict (venue_id, slot) do update
set amount_paise = excluded.amount_paise;

insert into venue_hours (venue_id, weekday, opens_at, closes_at, is_closed, closes_next_day)
select v.id, d.weekday, time '05:00', time '01:00', false, true
from venues v
cross join generate_series(0, 6) as d(weekday)
where v.slug = 'oval-box-arena-chandapura'
on conflict (venue_id, weekday) do update
set opens_at = excluded.opens_at,
    closes_at = excluded.closes_at,
    is_closed = excluded.is_closed,
    closes_next_day = excluded.closes_next_day;

update venues
set booking_policy = 'instant',
    accepting_bookings = true,
    payment_window_minutes = 30,
    status = 'approved',
    published_at = coalesce(published_at, now())
where slug = 'oval-box-arena-chandapura';

insert into venue_reviews (venue_id, from_status, to_status, note)
select v.id, null, 'approved',
       'Seeded from public venue information. Provisional demo listing pending operator verification.'
from venues v
where v.slug = 'oval-box-arena-chandapura'
  and not exists (select 1 from venue_reviews r where r.venue_id = v.id);
