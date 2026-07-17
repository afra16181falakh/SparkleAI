import { Hammer } from "lucide-react";
import { InfoPage } from "@/components/storefront/info-page";

export default function CraftsmanshipPage() {
  return (
    <InfoPage
      icon={Hammer}
      title="Our Craftsmanship"
      intro="Every SparkleAI piece passes through the hands of artisans before it reaches yours."
      sections={[
        {
          heading: "Hand-finished, always",
          body: "From wax carving to final polish, every setting is finished by hand — no piece leaves the workshop without a craftsperson's final inspection.",
        },
        {
          heading: "Certified materials",
          body: "Every diamond and precious metal is certified for purity and origin, with hallmarking on every gold and platinum piece.",
        },
        {
          heading: "Decades of expertise",
          body: "Our artisan partners bring generations of jewelry-making tradition, blending time-honoured techniques with modern precision setting.",
        },
        {
          heading: "Quality you can verify",
          body: "Use AI virtual try-on to inspect a piece up close before you buy, and every order arrives with its certification documents included.",
        },
      ]}
    />
  );
}
