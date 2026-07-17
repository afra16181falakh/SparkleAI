"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Mail, Phone, MessageCircle } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";

const contactSchema = z.object({
  name: z.string().min(1, "Name is required"),
  email: z.email("Enter a valid email address"),
  message: z.string().min(10, "Tell us a little more (10+ characters)"),
});
type ContactForm = z.infer<typeof contactSchema>;

export default function ContactPage() {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ContactForm>({ resolver: zodResolver(contactSchema) });

  // No contact/support backend exists — this is a local-only demo form.
  // Submitting doesn't send anywhere; it just confirms the UX flow works.
  async function onSubmit() {
    await new Promise((r) => setTimeout(r, 500));
    toast.success("Thanks — we'll be in touch shortly.");
    reset();
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-14 sm:px-6 lg:px-8">
      <div className="mb-10 flex flex-col items-center gap-3 text-center">
        <span className="flex size-12 items-center justify-center rounded-full bg-champagne/70 text-gold-deep">
          <MessageCircle className="size-5" />
        </span>
        <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">Contact Us</h1>
        <p className="max-w-xl text-sm text-muted-foreground">
          Questions about an order, a piece, or a try-on session? We&apos;re happy to help.
        </p>
      </div>

      <div className="mb-10 grid gap-4 sm:grid-cols-2">
        <a
          href="mailto:hello@sparkleai.example"
          className="flex items-center gap-3 rounded-xl border border-border/70 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-gold/40 hover:shadow-md"
        >
          <Mail className="size-5 shrink-0 text-gold-deep" />
          <div>
            <p className="text-sm font-medium text-brown-deep">Email</p>
            <p className="text-sm text-muted-foreground">hello@sparkleai.example</p>
          </div>
        </a>
        <a
          href="tel:+911234567890"
          className="flex items-center gap-3 rounded-xl border border-border/70 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-gold/40 hover:shadow-md"
        >
          <Phone className="size-5 shrink-0 text-gold-deep" />
          <div>
            <p className="text-sm font-medium text-brown-deep">Phone</p>
            <p className="text-sm text-muted-foreground">+91 12345 67890</p>
          </div>
        </a>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4 rounded-xl border border-border/70 bg-card p-6" noValidate>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="name">Name</Label>
          <Input id="name" {...register("name")} />
          {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" {...register("email")} />
          {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="message">Message</Label>
          <Textarea id="message" rows={4} {...register("message")} />
          {errors.message && <p className="text-sm text-destructive">{errors.message.message}</p>}
        </div>
        <Button type="submit" disabled={isSubmitting} className="mt-1">
          {isSubmitting ? "Sending…" : "Send message"}
        </Button>
      </form>
    </div>
  );
}
