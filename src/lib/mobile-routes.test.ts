import { describe, expect, it } from "vitest";
import { websiteDestination } from "./mobile-routes";

describe("installed app shares website screens", () => {
  it.each([
    ["/app", "", "/halls"],
    ["/app/", "?category=ground&q=football&maxPricePaise=150000&page=2", "/grounds?q=football&page=2&maxPrice=1500"],
    ["/app/venues/hall-one", "?date=2026-12-12", "/venues/hall-one?date=2026-12-12"],
    ["/app/bookings", "?status=confirmed", "/dashboard/bookings?status=confirmed"],
    ["/app/bookings/booking-1", "", "/dashboard/bookings/booking-1"],
    ["/app/account", "", "/dashboard"],
    ["/app/account/profile", "", "/dashboard/profile"],
    ["/app/account/notifications", "", "/dashboard/notifications"],
  ])("maps %s to the corresponding redesigned screen", (path, query, destination) => {
    expect(websiteDestination(path, query)).toBe(destination);
  });
  it.each(["/", "/halls", "/grounds", "/auth/sign-in", "/dashboard", "/app/offline", "/app/bookings/id/receipt", "/application", "/api/v1/venues"])("does not redirect %s into the app or create a loop", path => {
    expect(websiteDestination(path, "")).toBeNull();
  });
  it("drops invalid legacy price filters", () => {
    expect(websiteDestination("/app", "?maxPricePaise=oops")).toBe("/halls");
  });
});
