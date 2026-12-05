import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { websiteDestination } from "@/lib/mobile-routes";

export async function proxy(request: NextRequest) {
  const destination = websiteDestination(request.nextUrl.pathname, request.nextUrl.search);
  if (destination && (request.method === "GET" || request.method === "HEAD")) {
    return NextResponse.redirect(new URL(destination, request.url));
  }

  const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const anonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

  if (!supabaseUrl || !anonKey) {
    return NextResponse.next({ request });
  }

  let response = NextResponse.next({ request });

  const allCookies = request.cookies.getAll();
  const hasAuthCookie = allCookies.some(
    (c) => c.name.includes("-auth-token") || (c.name.startsWith("sb-") && c.name.endsWith("-token")),
  );

  // Skip remote auth handshake if the visitor has no Supabase session cookie
  if (!hasAuthCookie) {
    return response;
  }

  const supabase = createServerClient(supabaseUrl, anonKey, {
    cookies: {
      getAll() {
        return request.cookies.getAll();
      },
      setAll(cookiesToSet) {
        for (const { name, value } of cookiesToSet) {
          request.cookies.set(name, value);
        }
        response = NextResponse.next({ request });
        for (const { name, value, options } of cookiesToSet) {
          response.cookies.set(name, value, options);
        }
      },
    },
  });

  try {
    await supabase.auth.getUser();
  } catch {
    // Network failure should not take the public website down.
  }

  return response;
}

export const config = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|api/webhooks|api/cron|api/media|.*\\.(?:svg|png|jpg|jpeg|gif|webp|ico)$).*)",
  ],
};
