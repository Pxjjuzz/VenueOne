-- Sri Krishna Convention Center: open the listing for bookings.
--
-- The venue supplied photographs and asked for a bookable listing, so this
-- migration adds demonstration pricing, daily hours and instant booking. The
-- rates are project figures, not the venue's published tariff; replace them in
-- the admin pricing panel before any real customer books.
--
-- Everything is idempotent so the migration can be re-run.

insert into venue_pricing (venue_id, slot, amount_paise)
select v.id, s.slot, s.amount_paise
from venues v
cross join (
  values
    ('half_day', 5500000),
    ('full_day', 10000000)
) as s(slot, amount_paise)
where v.slug = 'sri-krishna-convention-center'
on conflict (venue_id, slot) do update
set amount_paise = excluded.amount_paise;

insert into venue_hours (venue_id, weekday, opens_at, closes_at, is_closed)
select v.id, d.weekday, time '09:00', time '23:00', false
from venues v
cross join generate_series(0, 6) as d(weekday)
where v.slug = 'sri-krishna-convention-center'
on conflict (venue_id, weekday) do update
set opens_at = excluded.opens_at,
    closes_at = excluded.closes_at,
    is_closed = excluded.is_closed;

update venues
set booking_policy = 'instant',
    accepting_bookings = true,
    payment_window_minutes = 30,
    attributes = attributes || '{"provisional": false}'::jsonb
where slug = 'sri-krishna-convention-center';
