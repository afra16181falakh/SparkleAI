import { Leaf } from "lucide-react";
import { InfoPage } from "@/components/storefront/info-page";

export default function EthicalSourcingPage() {
  return (
    <InfoPage
      icon={Leaf}
      title="Ethical Sourcing"
      intro="Beautiful jewelry shouldn't come at the cost of the people or places behind it."
      sections={[
        {
          heading: "Conflict-free diamonds",
          body: "Every diamond we use is sourced in line with the Kimberley Process, ensuring it's conflict-free from mine to market.",
        },
        {
          heading: "Responsible metal sourcing",
          body: "Our gold and platinum are sourced from refiners committed to responsible mining practices and fair labour standards.",
        },
        {
          heading: "Traceability",
          body: "We work with a small, audited set of suppliers so every material in a SparkleAI piece can be traced back to its origin.",
        },
        {
          heading: "Ongoing commitment",
          body: "Ethical sourcing is a continuous process, not a checkbox — we regularly review our supply chain as standards evolve.",
        },
      ]}
    />
  );
}
