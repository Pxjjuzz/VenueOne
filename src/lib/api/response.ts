export const PUBLIC_API_VERSION = 1;

export type ApiErrorBody = {
  error: {
    code: string;
    message: string;
  };
};

const API_VERSION_HEADER = "X-VenueOne-API";

export function apiJson(
  body: unknown,
  options: { status?: number; cache?: string } = {},
): Response {
  const headers = new Headers({ [API_VERSION_HEADER]: String(PUBLIC_API_VERSION) });
  headers.set("Content-Type", "application/json; charset=utf-8");
  if (options.cache) headers.set("Cache-Control", options.cache);
  return new Response(JSON.stringify(body), {
    status: options.status ?? 200,
    headers,
  });
}

export function apiError(status: number, code: string, message: string): Response {
  return apiJson({ error: { code, message } } satisfies ApiErrorBody, {
    status,
    cache: "no-store",
  });
}

// The limiter fails closed when its own store is unreachable. That is an outage,
// not the caller being noisy, so it must not surface as 429.
export function rateLimitError(rate: { degraded: boolean }): Response {
  if (rate.degraded) {
    return apiError(
      503,
      "service_unavailable",
      "The venue service is temporarily unavailable. Try again shortly.",
    );
  }
  return apiError(429, "rate_limited", "Too many requests. Try again shortly.");
}
