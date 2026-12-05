import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/session", () => ({ getSessionUser: vi.fn() }));
vi.mock("@/lib/venues/queries", () => ({ listPublicVenues: vi.fn(), getPublicVenueBySlug: vi.fn() }));
vi.mock("@/lib/db", () => ({ dbQuery: vi.fn() }));
vi.mock("@/lib/rate-limit", () => ({ limitByIp: vi.fn(async () => ({ ok: true })) }));
vi.mock("@/lib/booking/availability", () => ({ loadMonthAvailability: vi.fn() }));
vi.mock("@/lib/models/queries", () => ({ getPublishedVenueModel: vi.fn() }));
vi.mock("@/lib/models/storage", () => ({ modelPublicUrl: vi.fn() }));
vi.mock("@/lib/storage", () => ({ photoPublicUrl: vi.fn() }));

import { getSessionUser, type SessionUser } from "@/lib/auth/session";
import { listPublicVenues, getPublicVenueBySlug } from "@/lib/venues/queries";
import { dbQuery } from "@/lib/db";
import { GET as list } from "@/app/api/v1/venues/route";
import { GET as detail } from "@/app/api/v1/venues/[slug]/route";
import { GET as availability } from "@/app/api/v1/venues/[slug]/availability/route";
import { GET as legacyAvailability } from "@/app/api/venues/[id]/availability/route";

const request = new Request("http://localhost/api/v1/venues?category=hall&month=2026-12");
const routes = [
  ["catalog", () => list(request)],
  ["detail", () => detail(request, { params: Promise.resolve({ slug: "example-hall" }) })],
  ["availability", () => availability(request, { params: Promise.resolve({ slug: "example-hall" }) })],
  ["legacy availability", () => legacyAvailability(request, { params: Promise.resolve({ id: "00000000-0000-4000-8000-000000000001" }) })],
] as const;

beforeEach(() => vi.clearAllMocks());

describe("venue API authentication", () => {
  for (const [name, run] of routes) {
    it(`${name} denies anonymous requests before accessing data`, async () => {
      vi.mocked(getSessionUser).mockResolvedValue(null);
      const response = await run();
      expect(response.status).toBe(401);
      expect(response.headers.get("cache-control")).toBe("no-store");
      expect(listPublicVenues).not.toHaveBeenCalled();
      expect(getPublicVenueBySlug).not.toHaveBeenCalled();
      expect(dbQuery).not.toHaveBeenCalled();
    });
    it(`${name} denies suspended accounts`, async () => {
      vi.mocked(getSessionUser).mockResolvedValue({ isSuspended: true } as SessionUser);
      expect((await run()).status).toBe(403);
      expect(listPublicVenues).not.toHaveBeenCalled();
      expect(getPublicVenueBySlug).not.toHaveBeenCalled();
      expect(dbQuery).not.toHaveBeenCalled();
    });
  }
  it("serves signed-in catalog requests without public caching", async () => {
    vi.mocked(getSessionUser).mockResolvedValue({ isSuspended: false } as SessionUser);
    vi.mocked(listPublicVenues).mockResolvedValue({ items: [], total: 0, page: 1, pageSize: 12 });
    const response = await list(request);
    expect(response.status).toBe(200);
    expect(listPublicVenues).toHaveBeenCalledOnce();
    expect(response.headers.get("cache-control")).toBe("private, no-store");
  });
});
