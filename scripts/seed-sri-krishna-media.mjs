// Seeds the Sri Krishna Convention Center photographs and 3D model.
//
// Reads the supplied files from "assets/venues/sri-krishna/", converts
// photographs to WebP, uploads everything to the public venue-photos bucket and
// upserts the venue_photos and venue_models rows. Safe to re-run: paths are
// deterministic and every write upserts.
//
// Usage: node scripts/seed-sri-krishna-media.mjs
import fs from "node:fs/promises";
import path from "node:path";
import postgres from "postgres";
import sharp from "sharp";
import { createClient } from "@supabase/supabase-js";

process.loadEnvFile(".env.local");

const SLUG = "sri-krishna-convention-center";
const SOURCE_DIR = "assets/venues/sri-krishna";
const BUCKET = process.env.SUPABASE_STORAGE_BUCKET || "venue-photos";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !serviceKey) throw new Error("Supabase storage credentials are missing");

const storage = createClient(url, serviceKey, {
  auth: { persistSession: false, autoRefreshToken: false },
});

const sql = postgres(process.env.DATABASE_URL, {
  ssl: "require",
  max: 1,
  prepare: false,
  connect_timeout: 20,
});

const PHOTOS = [
  {
    file: "outside.jpg",
    name: "01-outside",
    alt: "Sri Krishna Convention Center at dusk, its porch and columns outlined in warm lights",
  },
  {
    file: "Interior1.jpg",
    name: "02-interior",
    alt: "The main hall at Sri Krishna Convention Center with a decorated mandap, gold chairs and red carpet",
  },
  {
    file: "outside2.jpg",
    name: "03-facade-night",
    alt: "The cream facade and illuminated arches of Sri Krishna Convention Center at night",
  },
  {
    file: "outside3.jpg",
    name: "04-facade-day",
    alt: "Sri Krishna Convention Center in daylight, framed by columns and a green lawn",
  },
  {
    file: "Stairs.jpg",
    name: "05-stairs",
    alt: "The flower-decorated staircase leading up to the entrance of Sri Krishna Convention Center",
  },
];

async function upload(storagePath, body, contentType) {
  const { error } = await storage.storage.from(BUCKET).upload(storagePath, body, {
    contentType,
    cacheControl: "31536000",
    upsert: true,
  });
  if (error) throw new Error(`${storagePath}: ${error.message}`);
  const { data } = storage.storage.from(BUCKET).getPublicUrl(storagePath);
  return data.publicUrl;
}

function glbSummary(buffer) {
  if (buffer.readUInt32LE(0) !== 0x46546c67) throw new Error("Not a GLB file");
  if (buffer.readUInt32LE(4) !== 2) throw new Error("Not glTF 2.0");
  if (buffer.readUInt32LE(8) !== buffer.byteLength) throw new Error("GLB length mismatch");
  let offset = 12;
  let json = null;
  let triangles = 0;
  while (offset + 8 <= buffer.byteLength) {
    const length = buffer.readUInt32LE(offset);
    const type = buffer.readUInt32LE(offset + 4);
    if (type === 0x4e4f534a) {
      json = JSON.parse(buffer.subarray(offset + 8, offset + 8 + length).toString("utf8"));
    }
    offset += 8 + length;
  }
  for (const mesh of json?.meshes ?? []) {
    for (const primitive of mesh.primitives ?? []) {
      if (typeof primitive.indices !== "number") continue;
      const accessor = json.accessors?.[primitive.indices];
      if (typeof accessor?.count === "number") triangles += accessor.count / 3;
    }
  }
  return {
    triangles: Math.round(triangles),
    meshes: json?.meshes?.length ?? 0,
    materials: json?.materials?.length ?? 0,
    generator: json?.asset?.generator ?? null,
  };
}

try {
  const venues = await sql`
    select id, name from venues where slug = ${SLUG} limit 1
  `;
  const venue = venues[0];
  if (!venue) throw new Error(`Venue ${SLUG} does not exist`);

  const photoRows = [];
  for (const [index, photo] of PHOTOS.entries()) {
    const input = await fs.readFile(path.join(SOURCE_DIR, photo.file));
    const processed = await sharp(input, { failOn: "error" })
      .rotate()
      .resize({ width: 2000, height: 2000, fit: "inside", withoutEnlargement: true })
      .webp({ quality: 84, effort: 4 })
      .toBuffer({ resolveWithObject: true });

    const storagePath = `venues/${venue.id}/sri-krishna-${photo.name}.webp`;
    const publicUrl = await upload(storagePath, processed.data, "image/webp");

    await sql`
      insert into venue_photos (venue_id, storage_path, alt_text, sort_order, width, height)
      values (${venue.id}, ${storagePath}, ${photo.alt}, ${index}, ${processed.info.width}, ${processed.info.height})
      on conflict (storage_path) do update set
        alt_text = excluded.alt_text,
        sort_order = excluded.sort_order,
        width = excluded.width,
        height = excluded.height
    `;

    photoRows.push({
      file: photo.file,
      url: publicUrl,
      width: processed.info.width,
      height: processed.info.height,
    });
  }

  const modelDir = path.join("assets", "3d", "sri-krishna");
  const glb = await fs.readFile(path.join(modelDir, "sri-krishna.glb"));
  const summary = glbSummary(glb);
  if (summary.triangles > 400_000) throw new Error("Model exceeds the triangle limit");

  const version = 1;
  const modelPath = `venue-models/${venue.id}/${version}/model.glb`;
  const previewPath = `venue-models/${venue.id}/${version}/preview.webp`;

  const modelUrl = await upload(modelPath, glb, "model/gltf-binary");

  const preview = await sharp(path.join(modelDir, "preview.png"))
    .resize({ width: 1600, withoutEnlargement: true })
    .webp({ quality: 84 })
    .toBuffer();
  const previewUrl = await upload(previewPath, preview, "image/webp");

  const admins = await sql`
    select id from profiles where role = 'admin' order by created_at limit 1
  `;
  const adminId = admins[0]?.id ?? null;

  await sql`
    insert into venue_models (
      venue_id, storage_path, preview_path, status, accuracy, version, file_bytes,
      notes, uploaded_by, uploaded_at, reviewed_by, reviewed_at, published_at
    ) values (
      ${venue.id}, ${modelPath}, ${previewPath}, 'published', 'conceptual', ${version},
      ${glb.byteLength},
      'Conceptual reconstruction from the supplied photographs. Not a measured survey.',
      ${adminId}, now(), ${adminId}, now(), now()
    )
    on conflict (venue_id) do update set
      storage_path = excluded.storage_path,
      preview_path = excluded.preview_path,
      status = 'published',
      accuracy = excluded.accuracy,
      version = excluded.version,
      file_bytes = excluded.file_bytes,
      notes = excluded.notes,
      uploaded_by = excluded.uploaded_by,
      uploaded_at = now(),
      reviewed_by = excluded.reviewed_by,
      reviewed_at = now(),
      published_at = now(),
      rejection_reason = null,
      updated_at = now()
  `;

  console.log(
    JSON.stringify(
      {
        venue: { id: venue.id, name: venue.name },
        photos: photoRows,
        model: {
          url: modelUrl,
          previewUrl,
          bytes: glb.byteLength,
          ...summary,
        },
      },
      null,
      2,
    ),
  );
} finally {
  await sql.end({ timeout: 5 });
}
