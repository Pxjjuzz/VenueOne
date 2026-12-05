import type { MetadataRoute } from "next";
import { brand } from "@/lib/brand";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: "/",
        disallow: [
          "/halls",
          "/grounds",
          "/venues",
          "/app",
          "/list-your-venue",
          "/dashboard",
          "/owner",
          "/admin",
          "/api",
          "/auth",
          "/account-suspended",
        ],
      },
    ],
    sitemap: `${brand.siteUrl}/sitemap.xml`,
    host: brand.siteUrl,
  };
}
