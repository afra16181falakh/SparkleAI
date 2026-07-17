import Link from "next/link";
import { MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";
import { InfoPage } from "@/components/storefront/info-page";

export default function StoresPage() {
  return (
    <>
      <InfoPage
        icon={MapPin}
        title="Find a Store"
        intro="Prefer to try pieces on in person? Book a private appointment with a stylist at one of our boutiques."
        sections={[
          {
            heading: "Private appointments",
            body: "Get one-on-one time with a stylist, away from the crowds — ideal for engagement rings and bridal sets.",
          },
          {
            heading: "Try before you buy",
            body: "See and try on pieces in natural light, with a specialist on hand to answer questions about fit, care, and customisation.",
          },
          {
            heading: "Complimentary services",
            body: "Every visit includes complimentary cleaning and polishing for any SparkleAI piece you bring in.",
          },
        ]}
      />
      <div className="mx-auto max-w-3xl px-4 pb-14 text-center sm:px-6 lg:px-8">
        <Button render={<Link href="/contact">Book an appointment</Link>} />
      </div>
    </>
  );
}
