import { Wrench } from "lucide-react";
import { InfoPage } from "@/components/storefront/info-page";

export default function CareMaintenancePage() {
  return (
    <InfoPage
      icon={Wrench}
      title="Care & Maintenance"
      intro="A little care keeps every piece looking as radiant as the day it arrived."
      sections={[
        {
          heading: "Everyday care",
          body: "Put jewelry on last, after perfume and makeup, and remove it before swimming, exercising, or sleeping. Store each piece separately in its box or a soft pouch to avoid scratching.",
        },
        {
          heading: "Cleaning at home",
          body: "Wipe gently with a soft, lint-free cloth after wearing. For gemstones and diamonds, a soft brush with mild soap and lukewarm water works well — avoid this for pearls and opals, which are more delicate.",
        },
        {
          heading: "Complimentary professional cleaning",
          body: "Every SparkleAI piece is eligible for free cleaning and polishing — book a visit via Find a Store or send it in via Contact Us.",
        },
        {
          heading: "Storage",
          body: "Keep pieces away from direct sunlight and humidity. Chains are best hung or laid flat to avoid tangling; store rings and earrings in their original compartments.",
        },
      ]}
    />
  );
}
