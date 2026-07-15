import { parseApiError } from "./errors";

/**
 * openapi-fetch returns { data, error, response } instead of throwing.
 * Every hook in this app funnels through here so React Query's own error
 * channel (isError, error, onError) works normally instead of every call
 * site re-checking `error` by hand.
 */
export function unwrap<T>(result: { data?: T; error?: unknown; response: Response }): T {
  if (!result.response.ok) {
    throw parseApiError(result.response.status, result.error);
  }
  // 204 No Content (e.g. DELETE /products/{id}, PUT /users/{id}/roles) has
  // no body to parse — `data` is legitimately undefined on success here.
  if (result.response.status === 204) {
    return undefined as T;
  }
  if (result.data === undefined) {
    throw parseApiError(result.response.status, result.error);
  }
  return result.data;
}
