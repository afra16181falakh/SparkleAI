import { QueryClient } from "@tanstack/react-query";
import { isAppError } from "@/lib/api/errors";

function shouldRetry(failureCount: number, error: unknown): boolean {
  if (isAppError(error) && [401, 403, 404, 409, 422].includes(error.status)) {
    return false; // these won't succeed on retry — surface immediately
  }
  return failureCount < 2;
}

export function createQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: shouldRetry,
        staleTime: 30_000,
        refetchOnWindowFocus: false,
      },
      mutations: {
        retry: false,
      },
    },
  });
}
