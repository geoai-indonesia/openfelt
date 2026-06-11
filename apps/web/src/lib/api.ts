import type { ApiErrorBody } from "@openfelt/shared";

export const BASE_URL =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "http://localhost:8000";

export class ApiError extends Error {
  code: string;
  status: number;
  detail?: unknown;

  constructor(message: string, code: string, status: number, detail?: unknown) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
    this.detail = detail;
  }
}

const UNSAFE_METHODS = new Set(["POST", "PATCH", "PUT", "DELETE"]);

let csrfToken: string | null = null;

export function setCsrfToken(token: string | null): void {
  csrfToken = token;
}

/** Build request headers — content-type for bodies, CSRF token on writes.
 * Exported as a pure function so it is unit-testable. */
export function buildHeaders(
  method: string,
  hasBody: boolean,
  csrf: string | null,
): Record<string, string> {
  const headers: Record<string, string> = {};
  if (hasBody) headers["content-type"] = "application/json";
  if (UNSAFE_METHODS.has(method) && csrf) headers["x-csrf-token"] = csrf;
  return headers;
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const hasBody = body !== undefined;
  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    credentials: "include", // send the session cookie
    headers: buildHeaders(method, hasBody, csrfToken),
    body: hasBody ? JSON.stringify(body) : undefined,
  });

  if (res.status === 204) return undefined as T;

  const data = (await res.json().catch(() => null)) as unknown;
  if (!res.ok) {
    const err = data as ApiErrorBody | null;
    throw new ApiError(
      err?.error ?? "Request failed",
      err?.code ?? "error",
      res.status,
      err?.detail,
    );
  }
  return data as T;
}

async function upload<T>(path: string, formData: FormData): Promise<T> {
  // No content-type header — the browser sets the multipart boundary.
  const headers: Record<string, string> = {};
  if (csrfToken) headers["x-csrf-token"] = csrfToken;
  const res = await fetch(`${BASE_URL}${path}`, {
    method: "POST",
    credentials: "include",
    headers,
    body: formData,
  });
  const data = (await res.json().catch(() => null)) as unknown;
  if (!res.ok) {
    const err = data as ApiErrorBody | null;
    throw new ApiError(
      err?.error ?? "Upload failed",
      err?.code ?? "error",
      res.status,
      err?.detail,
    );
  }
  return data as T;
}

export const api = {
  get: <T>(path: string) => request<T>("GET", path),
  post: <T>(path: string, body?: unknown) => request<T>("POST", path, body),
  put: <T>(path: string, body?: unknown) => request<T>("PUT", path, body),
  patch: <T>(path: string, body?: unknown) => request<T>("PATCH", path, body),
  del: <T>(path: string) => request<T>("DELETE", path),
  upload,
};
