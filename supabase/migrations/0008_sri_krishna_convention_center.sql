-- Sri Krishna Convention Center, Attibele.
--
-- A platform-managed listing seeded from public venue directories. Pricing,
-- opening hours, contact details, photographs and the 3D model are deliberately
-- absent: none of them were supplied, and the booking engine already refuses to
-- quote a slot without an approved price. Everything below is idempotent so the
-- migration can be re-run against an existing database.

insert into venues (
  id,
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
  'b1f4c2d9-7a3e-4c58-9f21-6d8b4a0e5c73',
  null,
  'Sri Krishna Convention Center',
  'sri-krishna-convention-center',
  'hall',
  $description$Sri Krishna Convention Center is a spacious indoor event venue located near Ballur Gate, Attibele, Bengaluru. Designed to accommodate traditional celebrations and large social gatherings, the convention center offers a dedicated event hall with seating for approximately 500 guests and a floating capacity of up to 1,000 guests.

The venue features a spacious event stage, separate dining facilities, guest accommodation, changing rooms, power backup and dedicated parking facilities.

With flexible decoration arrangements and facilities for traditional ceremonies, Sri Krishna Convention Center is suitable for weddings, receptions, engagements, family celebrations, religious ceremonies and community gatherings.$description$,
  'Ballur Gate, TVS Factory Road, near Attibele',
  'Bengaluru',
  'Karnataka',
  '562107',
  null,
  null,
  null,
  null,
  null,
  1000,
  null,
  null,
  $attributes${
    "kind": "hall",
    "indoorOutdoor": "Indoor",
    "rooms": 10,
    "stage": true,
    "parking": true,
    "kitchen": false,
    "seatingCapacity": 500,
    "kannadaName": "ಶ್ರೀ ಕೃಷ್ಣ ಕನ್ವೆನ್ಷನ್ ಸೆಂಟರ್",
    "venueType": "Convention center",
    "locality": "Attibele",
    "district": "Bengaluru Urban",
    "floatingCapacity": 1000,
    "parkingSpaces": 50,
    "mapsUrl": "https://maps.app.goo.gl/quY9Y8hgGCY5XFeq9",
    "seoTitle": "Sri Krishna Convention Center, Attibele | VenueOne",
    "seoDescription": "Explore Sri Krishna Convention Center in Attibele, Bengaluru, an indoor venue suitable for weddings, receptions, traditional ceremonies and large gatherings. Discover venue facilities, capacity and booking information on VenueOne.",
    "provisional": true,
    "eventCategories": [
      "Weddings",
      "Wedding receptions",
      "Engagement ceremonies",
      "Birthday celebrations",
      "Anniversaries",
      "Naming ceremonies",
      "Baby showers",
      "Sangeet ceremonies",
      "Religious ceremonies",
      "Traditional functions",
      "Family gatherings",
      "Community gatherings",
      "Corporate events",
      "Conferences",
      "Exhibitions",
      "Cultural programs"
    ],
    "highlights": [
      "Accommodates up to 1,000 guests",
      "Spacious indoor convention hall",
      "Seating for approximately 500 guests",
      "Separate dining facilities",
      "Dedicated event stage",
      "Parking for approximately 50 cars",
      "10 guest rooms",
      "Suitable for traditional wedding ceremonies",
      "Flexible decoration arrangements",
      "Power backup facilities"
    ],
    "catering": [
      { "label": "Vegetarian food", "value": "Allowed" },
      { "label": "Non-vegetarian food", "value": "Not allowed" },
      { "label": "Outside catering", "value": "Allowed" },
      { "label": "Banana leaf meal service", "value": "Allowed" }
    ],
    "policies": [
      { "label": "Alcohol", "value": "Prohibited" },
      { "label": "Outside decorators", "value": "Allowed" },
      { "label": "Decoration services", "value": "Reported available" },
      { "label": "DJ services", "value": "Reported available" },
      { "label": "Outside DJ", "value": "Allowed" },
      { "label": "Late-night events", "value": "Subject to permission and local rules" },
      { "label": "Traditional wedding ceremonies", "value": "Allowed" },
      { "label": "Homa and fire rituals", "value": "Restricted to approved areas" },
      { "label": "Advance payment", "value": "50% reported, to be confirmed" },
      { "label": "Cancellation", "value": "Pending confirmation" },
      { "label": "Refund", "value": "Pending confirmation" },
      { "label": "Check-in", "value": "Pending confirmation" },
      { "label": "Check-out", "value": "Pending confirmation" },
      { "label": "Security deposit", "value": "Pending confirmation" },
      { "label": "Additional charges", "value": "Pending confirmation" }
    ],
    "externalRating": {
      "value": 4.2,
      "count": 330,
      "source": "Public venue directory",
      "verified": false,
      "breakdown": [
        { "label": "Food", "value": "4.4 / 5" },
        { "label": "Cleanliness", "value": "4.3 / 5" },
        { "label": "Ambience", "value": "3.7 / 5" },
        { "label": "Service", "value": "3.7 / 5" }
      ]
    }
  }$attributes$::jsonb,
  'approval',
  20,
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
    ('Parking'),
    ('Power backup'),
    ('Stage'),
    ('Seating'),
    ('Dining hall'),
    ('Guest rooms'),
    ('Changing rooms')
) as a(name)
where v.slug = 'sri-krishna-convention-center'
on conflict do nothing;

-- Rows without an approved amount are what the admin queue shows as "Pending".
-- They also make availability report "Pricing is pending approval" instead of an
-- empty calendar, so nobody can reach a payment step for this venue.
insert into venue_pricing (venue_id, slot)
select v.id, s.slot
from venues v
cross join (values ('half_day'), ('full_day')) as s(slot)
where v.slug = 'sri-krishna-convention-center'
on conflict (venue_id, slot) do nothing;

insert into venue_reviews (venue_id, from_status, to_status, note)
select v.id, null, 'approved', 'Seeded from public venue directories, pending owner verification.'
from venues v
where v.slug = 'sri-krishna-convention-center'
  and not exists (select 1 from venue_reviews r where r.venue_id = v.id);
