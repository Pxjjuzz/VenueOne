import { beforeEach, expect, it, vi } from "vitest";
vi.mock("@/lib/auth/session", () => ({ getSessionUser: vi.fn() }));
vi.mock("@/components/venue-experience", () => ({ VenueExperience: () => null }));
vi.mock("next/navigation", () => ({ redirect: vi.fn((path: string) => { throw new Error(`REDIRECT:${path}`); }) }));

import HomePage from "./page";
import { getSessionUser, type SessionUser } from "@/lib/auth/session";

beforeEach(() => vi.clearAllMocks());
it.each([
  ["customer", "none", false, "/dashboard"],
  ["owner", "approved", false, "/owner"],
  ["owner", "pending", false, "/dashboard"],
  ["admin", "none", false, "/admin"],
  ["customer", "none", true, "/account-suspended"],
] as const)("redirects %s/%s suspended=%s away from the landing page", async (role, ownerStatus, isSuspended, destination) => {
  vi.mocked(getSessionUser).mockResolvedValue({ role, ownerStatus, isSuspended } as SessionUser);
  await expect(HomePage()).rejects.toThrow(`REDIRECT:${destination}`);
});
