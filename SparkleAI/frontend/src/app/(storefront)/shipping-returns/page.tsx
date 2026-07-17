import { Truck } from "lucide-react";
import { InfoPage } from "@/components/storefront/info-page";

export default function ShippingReturnsPage() {
  return (
    <InfoPage
      icon={Truck}
      title="Shipping & Returns"
      intro="Every order is insured, tracked, and packed with care from workshop to doorstep."
      sections={[
        {
          heading: "Complimentary insured shipping",
          body: "All orders ship free, fully insured for their full value until they reach you. Most pieces dispatch within 2–4 business days; made-to-order pieces may take longer — the exact estimate shows on the product page.",
        },
        {
          heading: "30-day returns",
          body: "Not the right fit? Return any unworn piece in its original packaging within 30 days of delivery for a full refund to your original payment method.",
        },
        {
          heading: "Lifetime exchange",
          body: "Beyond the return window, every SparkleAI piece can be exchanged at any time against its current value — see Care & Maintenance for how we assess condition.",
        },
        {
          heading: "International orders",
          body: "We currently ship within India. International shipping is on our roadmap — reach out via Contact Us if you'd like to be notified.",
        },
      ]}
    />
  );
}
