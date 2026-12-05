export function websiteDestination(pathname: string, search: string): string | null {
  const params = new URLSearchParams(search);
  let destination: string;
  if (pathname === "/app" || pathname === "/app/") {
    destination = params.get("category") === "ground" ? "/grounds" : "/halls";
    params.delete("category");
    const price = params.get("maxPricePaise");
    if (price && Number.isFinite(Number(price)) && Number(price) > 0) {
      params.set("maxPrice", String(Number(price) / 100));
    }
    params.delete("maxPricePaise");
  } else if (/^\/app\/venues\/[^/]+\/?$/.test(pathname)) {
    destination = pathname.replace(/^\/app/, "");
  } else if (/^\/app\/bookings(?:\/[^/]+)?\/?$/.test(pathname)) {
    destination = pathname.replace(/^\/app/, "/dashboard");
  } else if (pathname === "/app/account" || pathname === "/app/account/") {
    destination = "/dashboard";
  } else if (/^\/app\/account\/(profile|notifications)\/?$/.test(pathname)) {
    destination = pathname.replace(/^\/app\/account/, "/dashboard");
  } else {
    return null;
  }
  return `${destination}${params.size ? `?${params}` : ""}`;
}
