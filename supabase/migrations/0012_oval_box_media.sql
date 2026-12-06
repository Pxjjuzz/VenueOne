-- Oval Box Arena media follow-up.
--
-- The seven operator photographs and the approximate 3D reconstruction are
-- uploaded by scripts/seed-oval-box-media.mjs. This migration only updates the
-- public gallery note so the details page no longer says that no photographs
-- have been supplied. It is idempotent.

update venues
set attributes = jsonb_set(
  coalesce(attributes, '{}'::jsonb),
  '{galleryNote}',
  to_jsonb(
    'Photographs supplied for the arena. The 3D model is an approximate reconstruction from those photographs and the published turf dimensions.'::text
  ),
  true
)
where slug = 'oval-box-arena-chandapura';
