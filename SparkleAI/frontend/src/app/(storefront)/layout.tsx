import { AnnouncementBar } from "@/components/storefront/announcement-bar";
import { Header } from "@/components/storefront/header";
import { Footer } from "@/components/storefront/footer";
import { TryOnModal } from "@/components/storefront/tryon-modal";
import { CartProvider } from "@/lib/storefront/cart-context";
import { WishlistProvider } from "@/lib/storefront/wishlist-context";
import { TryOnProvider } from "@/lib/storefront/tryon-context";

export default function StorefrontLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="storefront flex min-h-screen flex-1 flex-col bg-background text-foreground">
      <CartProvider>
        <WishlistProvider>
          <TryOnProvider>
            <AnnouncementBar />
            <Header />
            <main className="flex-1">{children}</main>
            <Footer />
            <TryOnModal />
          </TryOnProvider>
        </WishlistProvider>
      </CartProvider>
    </div>
  );
}
