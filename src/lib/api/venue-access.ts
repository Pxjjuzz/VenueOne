import "server-only";
import { getSessionUser } from "@/lib/auth/session";
import { apiError } from "@/lib/api/response";

export async function venueAccessError(): Promise<Response | null> {
  const user = await getSessionUser();
  if (!user) return apiError(401, "authentication_required", "Sign in to view venues.");
  if (user.isSuspended) return apiError(403, "account_suspended", "Your account is suspended.");
  return null;
}
