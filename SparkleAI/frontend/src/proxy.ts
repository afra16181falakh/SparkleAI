import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * Optimistic auth gate only — per Next.js's own guidance, Proxy (renamed
 * from Middleware in Next 16) shouldn't carry full session/authorization
 * logic. This just redirects obviously-logged-out visitors away from
 * protected pages before they render; the real check (is the token valid,
 * what can this user actually do) happens client-side in AuthProvider via
 * GET /auth/me, since that's where the source of truth (the backend) lives.
 */
const ACCESS_TOKEN_COOKIE = "sparkleai_access_token";
const PUBLIC_PATHS = ["/login"];

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (PUBLIC_PATHS.some((p) => pathname.startsWith(p)) || pathname.startsWith("/_next")) {
    return NextResponse.next();
  }

  const hasToken = request.cookies.has(ACCESS_TOKEN_COOKIE);
  if (!hasToken && pathname !== "/") {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("from", pathname);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
