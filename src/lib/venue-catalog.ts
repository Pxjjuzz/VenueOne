import type { VenueCategory } from "./types";

export const HALL_AMENITIES = [
  "Parking",
  "Kitchen",
  "Stage",
  "Air conditioning",
  "Power backup",
  "Washrooms",
  "Seating",
  "Sound system",
  "Green room",
  "Wheelchair access",
  "Drinking water",
  "Security",
] as const;

export const GROUND_AMENITIES = [
  "Floodlights",
  "Changing rooms",
  "Washrooms",
  "Parking",
  "Drinking water",
  "Seating",
  "First aid",
  "Equipment rental",
  "Scoreboard",
  "Covered dugout",
  "Wheelchair access",
  "Security",
] as const;

export const GROUND_TYPES = [
  "Football ground",
  "Cricket ground",
  "College playground",
  "Sports turf",
  "Community ground",
  "Multi-use ground",
] as const;

export const SURFACE_TYPES = [
  "Natural grass",
  "Artificial turf",
  "Clay",
  "Concrete",
  "Wooden",
  "Synthetic",
  "Gravel",
] as const;

export const SPORTS = [
  "Football",
  "Cricket",
  "Hockey",
  "Basketball",
  "Volleyball",
  "Badminton",
  "Athletics",
  "Multi-sport",
] as const;

export const INDOOR_OUTDOOR = ["Indoor", "Outdoor", "Indoor & outdoor"] as const;

export const EVENT_TYPES = [
  "Wedding",
  "Family function",
  "Birthday celebration",
  "Meeting",
  "Public gathering",
  "Workshop or class",
  "Sports event",
  "Other",
] as const;

export function amenitiesForCategory(category: VenueCategory): readonly string[] {
  return category === "hall" ? HALL_AMENITIES : GROUND_AMENITIES;
}

// Free-form label/value pairs keep venue policy copy data-driven. The venue
// pages render them as written, so "Pending confirmation" stays honest instead
// of being flattened into a boolean.
export type VenueDetailLine = { label: string; value: string };

export type VenueExternalRating = {
  value: number;
  count: number;
  source: string;
  verified: boolean;
  breakdown: VenueDetailLine[];
};

export type HallAttributes = {
  kind: "hall";
  indoorOutdoor: "Indoor" | "Outdoor" | "Indoor & outdoor";
  rooms: number | null;
  stage: boolean;
  parking: boolean;
  kitchen: boolean;
  seatingCapacity: number | null;
  // Optional profile used by listings that carry more than the base schema.
  // Every field is absent on the original venues, so their pages are unchanged.
  kannadaName: string;
  venueType: string;
  locality: string;
  district: string;
  floatingCapacity: number | null;
  parkingSpaces: number | null;
  eventCategories: string[];
  highlights: string[];
  catering: VenueDetailLine[];
  policies: VenueDetailLine[];
  mapsUrl: string;
  seoTitle: string;
  seoDescription: string;
  externalRating: VenueExternalRating | null;
  provisional: boolean;
};

export type GroundAttributes = {
  kind: "ground";
  groundType: string;
  surfaceType: string;
  sports: string[];
  lighting: boolean;
  washrooms: boolean;
  changingRooms: boolean;
  parking: boolean;
};

export type VenueAttributes = HallAttributes | GroundAttributes;

function attributeRecord(raw: unknown): Record<string, unknown> {
  if (typeof raw === "string") {
    try {
      const parsed: unknown = JSON.parse(raw);
      return parsed && typeof parsed === "object"
        ? (parsed as Record<string, unknown>)
        : {};
    } catch {
      return {};
    }
  }
  return raw && typeof raw === "object" ? (raw as Record<string, unknown>) : {};
}

function optionalString(raw: unknown): string {
  return typeof raw === "string" ? raw.trim() : "";
}

function optionalNumber(raw: unknown): number | null {
  return typeof raw === "number" && Number.isFinite(raw) ? raw : null;
}

function stringList(raw: unknown): string[] {
  return Array.isArray(raw)
    ? raw.filter((item): item is string => typeof item === "string" && item.trim() !== "")
    : [];
}

function detailLines(raw: unknown): VenueDetailLine[] {
  if (!Array.isArray(raw)) return [];
  return raw.flatMap((item) => {
    if (!item || typeof item !== "object") return [];
    const line = item as Record<string, unknown>;
    const label = optionalString(line.label);
    const value = optionalString(line.value);
    return label && value ? [{ label, value }] : [];
  });
}

function externalRating(raw: unknown): VenueExternalRating | null {
  if (!raw || typeof raw !== "object") return null;
  const record = raw as Record<string, unknown>;
  const value = optionalNumber(record.value);
  const count = optionalNumber(record.count);
  if (value == null || count == null) return null;
  return {
    value,
    count,
    source: optionalString(record.source),
    verified: record.verified === true,
    breakdown: detailLines(record.breakdown),
  };
}

export function parseVenueAttributes(
  category: VenueCategory,
  raw: unknown,
): VenueAttributes {
  // The postgres driver is configured without type fetching, so jsonb columns
  // can arrive as strings. Accept both shapes here rather than at every caller.
  const value = attributeRecord(raw);
  if (category === "hall") {
    const indoor = value.indoorOutdoor;
    return {
      kind: "hall",
      indoorOutdoor:
        indoor === "Indoor" || indoor === "Outdoor" || indoor === "Indoor & outdoor"
          ? indoor
          : "Indoor & outdoor",
      rooms: typeof value.rooms === "number" ? value.rooms : null,
      stage: value.stage === true,
      parking: value.parking === true,
      kitchen: value.kitchen === true,
      seatingCapacity:
        typeof value.seatingCapacity === "number" ? value.seatingCapacity : null,
      kannadaName: optionalString(value.kannadaName),
      venueType: optionalString(value.venueType),
      locality: optionalString(value.locality),
      district: optionalString(value.district),
      floatingCapacity: optionalNumber(value.floatingCapacity),
      parkingSpaces: optionalNumber(value.parkingSpaces),
      eventCategories: stringList(value.eventCategories),
      highlights: stringList(value.highlights),
      catering: detailLines(value.catering),
      policies: detailLines(value.policies),
      mapsUrl: optionalString(value.mapsUrl),
      seoTitle: optionalString(value.seoTitle),
      seoDescription: optionalString(value.seoDescription),
      externalRating: externalRating(value.externalRating),
      provisional: value.provisional === true,
    };
  }

  return {
    kind: "ground",
    groundType: typeof value.groundType === "string" ? value.groundType : "",
    surfaceType: typeof value.surfaceType === "string" ? value.surfaceType : "",
    sports: Array.isArray(value.sports)
      ? value.sports.filter((sport): sport is string => typeof sport === "string")
      : [],
    lighting: value.lighting === true,
    washrooms: value.washrooms === true,
    changingRooms: value.changingRooms === true,
    parking: value.parking === true,
  };
}
