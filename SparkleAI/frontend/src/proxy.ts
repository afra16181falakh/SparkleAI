import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * Optimistic auth gate only — per Next.js's own guidance, Proxy (renamed
 * from Middleware in Next 16) shouldn't carry full session/authorization
 * logic. This just redirects obviously-logged-out visitors away from
 * protected pages before they render; the real check (is the token valid,
 * what can this user actually do) happens client-side in AuthProvider via
 * GET /auth/me, since that's where the source of truth (the backend) lives.
 *
 * Everything is public by default (the customer-facing storefront lives at
 * the root) — only /admin/* is gated. /admin/login below is the one
 * exception carved back out of that gate.
 */
const ACCESS_TOKEN_COOKIE = "sparkleai_access_token";

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (!pathname.startsWith("/admin") || pathname === "/login") {
    return NextResponse.next();
  }

  const hasToken = request.cookies.has(ACCESS_TOKEN_COOKIE);
  if (!hasToken) {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("from", pathname);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
