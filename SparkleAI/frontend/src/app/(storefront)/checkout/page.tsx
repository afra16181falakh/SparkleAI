"use client";

import { useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { CheckCircle2, Truck, CreditCard, Landmark, Wallet } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { useCart } from "@/lib/storefront/cart-context";
import { formatPrice, generateOrderNumber } from "@/lib/storefront/config";
import { trackEvent } from "@/hooks/use-storefront";
import { cn } from "@/lib/utils";

const checkoutSchema = z.object({
  fullName: z.string().min(1, "Required"),
  phone: z.string().min(8, "Enter a valid phone number"),
  address: z.string().min(4, "Required"),
  city: z.string().min(1, "Required"),
  state: z.string().min(1, "Required"),
  pincode: z.string().min(4, "Enter a valid PIN code"),
});
type CheckoutForm = z.infer<typeof checkoutSchema>;

const PAYMENT_METHODS = [
  { value: "card", label: "Card", icon: CreditCard },
  { value: "upi", label: "UPI", icon: Wallet },
  { value: "netbanking", label: "Net banking", icon: Landmark },
] as const;

/**
 * No /orders or /checkout backend endpoint exists — this simulates placing
 * an order against the local-only cart (see cart-context.tsx) rather than
 * inventing a fake backend call. The one real side effect is a genuine
 * `purchase_attributed` analytics event per line item, so the admin funnel
 * report reflects checkout completions even though no order record persists.
 */
export default function CheckoutPage() {
  const cart = useCart();
  const [payment, setPayment] = useState<(typeof PAYMENT_METHODS)[number]["value"]>("card");
  const [orderNumber, setOrderNumber] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<CheckoutForm>({ resolver: zodResolver(checkoutSchema) });

  const subtotal = cart.items.reduce((sum, i) => sum + Number(i.price) * i.quantity, 0);
  const currency = cart.items[0]?.currency ?? "INR";

  async function onSubmit() {
    await new Promise((r) => setTimeout(r, 700));
    for (const item of cart.items) {
      trackEvent("purchase_attributed", { productId: item.productId, payload: { sku: item.sku, quantity: item.quantity } });
    }
    setOrderNumber(generateOrderNumber());
    cart.clear();
  }

  if (orderNumber) {
    return (
      <div className="mx-auto flex max-w-xl flex-col items-center gap-4 px-4 py-24 text-center sm:px-6">
        <CheckCircle2 className="size-12 text-gold-deep" />
        <h1 className="font-display text-3xl font-semibold text-brown-deep">Order placed!</h1>
        <p className="text-sm text-muted-foreground">
          Thank you — your order <span className="font-medium text-brown-deep">{orderNumber}</span> has been received.
          This is a preview storefront, so no real payment was charged and no shipment will follow.
        </p>
        <Button render={<Link href="/">Continue shopping</Link>} className="mt-2" />
      </div>
    );
  }

  if (cart.items.length === 0) {
    return (
      <div className="mx-auto flex max-w-xl flex-col items-center gap-4 px-4 py-24 text-center sm:px-6">
        <h1 className="font-display text-2xl font-semibold text-brown-deep">Your bag is empty</h1>
        <p className="text-sm text-muted-foreground">Add something you love before checking out.</p>
        <Button render={<Link href="/collections">Browse collections</Link>} />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
      <h1 className="font-display mb-8 text-3xl font-semibold text-brown-deep">Checkout</h1>
      <div className="grid gap-10 lg:grid-cols-[1.3fr_1fr]">
        <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-6" noValidate>
          <div>
            <h2 className="mb-3 flex items-center gap-2 font-medium text-brown-deep">
              <Truck className="size-4 text-gold-deep" /> Shipping details
            </h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-1.5 sm:col-span-2">
                <Label htmlFor="fullName">Full name</Label>
                <Input id="fullName" {...register("fullName")} />
                {errors.fullName && <p className="text-sm text-destructive">{errors.fullName.message}</p>}
              </div>
              <div className="flex flex-col gap-1.5 sm:col-span-2">
                <Label htmlFor="phone">Phone</Label>
                <Input id="phone" {...register("phone")} />
                {errors.phone && <p className="text-sm text-destructive">{errors.phone.message}</p>}
              </div>
              <div className="flex flex-col gap-1.5 sm:col-span-2">
                <Label htmlFor="address">Address</Label>
                <Input id="address" {...register("address")} />
                {errors.address && <p className="text-sm text-destructive">{errors.address.message}</p>}
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="city">City</Label>
                <Input id="city" {...register("city")} />
                {errors.city && <p className="text-sm text-destructive">{errors.city.message}</p>}
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="state">State</Label>
                <Input id="state" {...register("state")} />
                {errors.state && <p className="text-sm text-destructive">{errors.state.message}</p>}
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="pincode">PIN code</Label>
                <Input id="pincode" {...register("pincode")} />
                {errors.pincode && <p className="text-sm text-destructive">{errors.pincode.message}</p>}
              </div>
            </div>
          </div>

          <div>
            <h2 className="mb-3 font-medium text-brown-deep">Payment method</h2>
            <div className="grid grid-cols-3 gap-3">
              {PAYMENT_METHODS.map(({ value, label, icon: Icon }) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setPayment(value)}
                  className={cn(
                    "flex flex-col items-center gap-2 rounded-xl border p-4 text-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md",
                    payment === value ? "border-gold-deep bg-champagne/40 text-brown-deep" : "border-border/70 text-muted-foreground",
                  )}
                >
                  <Icon className="size-5" />
                  {label}
                </button>
              ))}
            </div>
            <p className="mt-2 text-xs text-muted-foreground">
              Preview storefront — no real payment is processed.
            </p>
          </div>

          <Button type="submit" disabled={isSubmitting} className="mt-2 w-full sm:w-fit">
            {isSubmitting ? "Placing order…" : "Place order"}
          </Button>
        </form>

        <div className="h-fit rounded-xl border border-border/70 bg-card p-6">
          <h2 className="mb-4 font-medium text-brown-deep">Order summary</h2>
          <ul className="flex flex-col gap-3">
            {cart.items.map((item) => (
              <li key={item.productId} className="flex items-center justify-between gap-2 text-sm">
                <span className="text-muted-foreground">
                  {item.name} <span className="text-xs">× {item.quantity}</span>
                </span>
                <span className="shrink-0 font-medium text-brown-deep">
                  {formatPrice(Number(item.price) * item.quantity, item.currency)}
                </span>
              </li>
            ))}
          </ul>
          <div className="mt-4 flex items-center justify-between border-t border-border/70 pt-4 text-sm font-semibold text-brown-deep">
            <span>Total</span>
            <span>{formatPrice(subtotal, currency)}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
