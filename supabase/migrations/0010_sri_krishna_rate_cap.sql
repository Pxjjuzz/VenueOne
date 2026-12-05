-- Sri Krishna Convention Center: keep every rate inside the Razorpay cap.
--
-- The project Razorpay account accepts at most INR 50,000 per transaction in
-- test mode. Any checkout above that fails before payment initiation with
-- "Amount exceeds maximum amount allowed", so the earlier Rs 55,000 and
-- Rs 1,00,000 rates could never be paid in a demo. These demonstration rates
-- sit below the cap. Raise the account's per-transaction limit and restore the
-- original tariff before taking real bookings.

update venue_pricing p
set amount_paise = case p.slot
    when 'half_day' then 2500000
    when 'full_day' then 4500000
    else p.amount_paise
  end
from venues v
where v.id = p.venue_id
  and v.slug = 'sri-krishna-convention-center';
