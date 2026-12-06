import { describe, expect, it } from "vitest";
import {
  hasConfiguredSports,
  parseVenueAttributes,
  resolveBookableSport,
} from "@/lib/venue-catalog";

const arenaAttributes = {
  groundType: "Multipurpose sports turf",
  surfaceType: "Artificial turf",
  sports: ["Box cricket", "Football", "Pickleball", "Basketball"],
  bookableSports: [
    { name: "Box cricket", resource: "main-turf" },
    { name: "5-a-side football", resource: "main-turf" },
    { name: "7-a-side football", resource: "main-turf" },
  ],
  bookableResources: [
    {
      key: "main-turf",
      label: "Main turf",
      sports: ["Box cricket", "5-a-side football", "7-a-side football"],
    },
  ],
  hourlyPricing: { weekdayPaise: 200000, weekendPaise: 240000, bookablePaise: 200000 },
  provisional: true,
  demo: true,
};

describe("ground attributes", () => {
  it("parses the optional sports-arena profile", () => {
    const parsed = parseVenueAttributes("ground", arenaAttributes);
    expect(parsed.kind).toBe("ground");
    if (parsed.kind !== "ground") return;

    expect(parsed.sports).toHaveLength(4);
    expect(parsed.bookableSports).toHaveLength(3);
    expect(parsed.bookableResources[0].key).toBe("main-turf");
    expect(parsed.hourlyPricing?.bookablePaise).toBe(200000);
    expect(parsed.provisional).toBe(true);
    expect(parsed.demo).toBe(true);
  });

  it("defaults every optional field for a plain ground", () => {
    const parsed = parseVenueAttributes("ground", {
      groundType: "Football ground",
      sports: ["Football"],
    });
    if (parsed.kind !== "ground") throw new Error("expected ground");

    expect(parsed.categoryLabel).toBe("");
    expect(parsed.bookableSports).toEqual([]);
    expect(parsed.hourlyPricing).toBeNull();
    expect(parsed.provisional).toBe(false);
  });
});

describe("bookable sport resolution", () => {
  it("accepts configured sports case-insensitively", () => {
    expect(resolveBookableSport(arenaAttributes, "box cricket")).toEqual({
      name: "Box cricket",
      resource: "main-turf",
    });
    expect(resolveBookableSport(arenaAttributes, "7-a-side football")?.resource).toBe(
      "main-turf",
    );
  });

  it("rejects a sport that is displayed but not configured for booking", () => {
    expect(resolveBookableSport(arenaAttributes, "Pickleball")).toBeNull();
    expect(resolveBookableSport(arenaAttributes, undefined)).toBeNull();
  });

  it("keeps the permissive behaviour for grounds with no configured list", () => {
    const plain = { sports: ["Football"] };
    expect(hasConfiguredSports(plain)).toBe(false);
    expect(resolveBookableSport(plain, "Football")).toEqual({
      name: "Football",
      resource: "",
    });
    expect(resolveBookableSport(plain, undefined)).toBeNull();
  });
});
