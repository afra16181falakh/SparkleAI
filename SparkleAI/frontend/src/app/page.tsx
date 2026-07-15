import { redirect } from "next/navigation";
import { cookies } from "next/headers";

export default async function RootPage() {
  const cookieStore = await cookies();
  const hasToken = cookieStore.has("sparkleai_access_token");
  redirect(hasToken ? "/dashboard" : "/login");
}
