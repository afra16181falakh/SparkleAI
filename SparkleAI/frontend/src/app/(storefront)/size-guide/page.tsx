import { Ruler } from "lucide-react";
import { InfoPage } from "@/components/storefront/info-page";

export default function SizeGuidePage() {
  return (
    <InfoPage
      icon={Ruler}
      title="Size Guide"
      intro="Not sure of your size? Use AI virtual try-on to preview fit, or follow the guides below."
      sections={[
        {
          heading: "Rings",
          body: "Measure the inside diameter of a ring that already fits, in millimetres, or wrap a strip of paper around your finger and measure its length. Most of our rings are available in half-sizes — the exact size chart is on each product page.",
        },
        {
          heading: "Bangles & bracelets",
          body: "Measure around the widest part of your hand (with your thumb tucked in) for bangles, or around your wrist bone for bracelets. Add a few millimetres of ease for a comfortable fit.",
        },
        {
          heading: "Necklace length",
          body: "16\" sits at the collarbone, 18\" just below it, and 20\"+ falls at the neckline — use the AI try-on preview on any necklace to see exactly where it sits on you.",
        },
        {
          heading: "Still unsure?",
          body: "Use the Try It On button on any product to preview fit instantly, or reach out via Contact Us and our team will help you choose.",
        },
      ]}
    />
  );
}
