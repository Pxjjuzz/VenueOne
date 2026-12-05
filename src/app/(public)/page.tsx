import { VenueExperience } from "@/components/venue-experience";
import { redirect } from "next/navigation";
import { getSessionUser } from "@/lib/auth/session";
import { dashboardHome } from "@/lib/navigation";

export default async function HomePage() {
  const user = await getSessionUser();
  if (user) redirect(user.isSuspended ? "/account-suspended" : dashboardHome(user.role, user.ownerStatus));
  return <VenueExperience />;
}
