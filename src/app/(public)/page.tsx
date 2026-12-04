import { VenueExperience } from "@/components/venue-experience";
import { listPublicVenues } from "@/lib/venues/queries";
import { photoPublicUrl } from "@/lib/storage";

export default async function HomePage() {
  const result = await listPublicVenues({ category: "hall", pageSize: 3 });
  const featured = result.items.find(venue => venue.photo_path);
  return <VenueExperience featured={featured ? {
    name: featured.name,
    city: featured.city ?? "",
    slug: featured.slug,
    image: photoPublicUrl(featured.photo_path!),
    capacity: featured.capacity,
  } : undefined} />;
}
