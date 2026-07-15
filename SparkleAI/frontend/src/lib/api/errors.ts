/**
 * Two distinct error body shapes come back from the backend, and the
 * OpenAPI schema only documents one of them:
 *
 * 1. FastAPI's own request-validation errors (malformed body/query before a
 *    route even runs): { detail: [{ loc, msg, type }, ...] } — this IS in
 *    the generated schema as HTTPValidationError.
 * 2. This app's own domain exceptions (NotFoundError, ConflictError,
 *    PermissionDeniedError, InvalidCredentialsError, UnprocessableEntityError
 *    — see backend app/middleware/error_handler.py): { error: { code,
 *    message } }. These are registered via FastAPI exception handlers, which
 *    FastAPI does NOT reflect in the OpenAPI schema, so openapi-fetch's
 *    types don't know about this shape at all. Confirmed by inspecting the
 *    generated schema.d.ts — no ErrorResponse/ErrorDetail component exists.
 *
 * This is a real backend/frontend contract gap (see INTEGRATION_NOTES.md) —
 * this parser handles both shapes defensively at runtime rather than
 * trusting the generated types for error bodies.
 */

export interface AppError {
  status: number;
  code: string;
  message: string;
  fieldErrors?: Record<string, string>;
}

interface ValidationErrorItem {
  loc?: (string | number)[];
  msg?: string;
  type?: string;
}

function isDomainErrorBody(body: unknown): body is { error: { code: string; message: string } } {
  if (typeof body !== "object" || body === null) return false;
  const err = (body as Record<string, unknown>).error;
  return typeof err === "object" && err !== null && "message" in err;
}

function isValidationErrorBody(body: unknown): body is { detail: ValidationErrorItem[] } {
  if (typeof body !== "object" || body === null) return false;
  return Array.isArray((body as Record<string, unknown>).detail);
}

export function parseApiError(status: number, body: unknown): AppError {
  if (isDomainErrorBody(body)) {
    return { status, code: body.error.code, message: body.error.message };
  }

  if (isValidationErrorBody(body)) {
    const fieldErrors: Record<string, string> = {};
    for (const item of body.detail) {
      const field = item.loc?.filter((p) => p !== "body").join(".") || "value";
      fieldErrors[field] = item.msg ?? "Invalid value";
    }
    const firstMessage = body.detail[0]?.msg ?? "Validation failed";
    return { status, code: "validation_error", message: firstMessage, fieldErrors };
  }

  return { status, code: "unknown_error", message: `Request failed with status ${status}` };
}

export function isAppError(error: unknown): error is AppError {
  return typeof error === "object" && error !== null && "status" in error && "message" in error;
}
