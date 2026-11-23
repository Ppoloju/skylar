const TOKEN_KEY = "skylar.token";
const SKIP_KEY = "skylar.noauth";

let unauthorizedHandler: (() => void) | null = null;

/** The token is kept in sessionStorage: it dies when the browser session does. */
export function getToken(): string {
  return sessionStorage.getItem(TOKEN_KEY) ?? "";
}

export function setToken(value: string): void {
  sessionStorage.setItem(TOKEN_KEY, value);
  sessionStorage.removeItem(SKIP_KEY);
}

export function clearToken(): void {
  sessionStorage.removeItem(TOKEN_KEY);
}

export function skipAuthentication(): void {
  sessionStorage.setItem(SKIP_KEY, "1");
}

export function skippedAuthentication(): boolean {
  return sessionStorage.getItem(SKIP_KEY) === "1";
}

export function clearSkip(): void {
  sessionStorage.removeItem(SKIP_KEY);
}

export function onUnauthorized(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

export class ApiError extends Error {
  status: number;
  code: string;
  retryAfter: number | null;

  constructor(status: number, code: string, message: string, retryAfter: number | null = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.retryAfter = retryAfter;
  }
}

export function headers(extra: Record<string, string> = {}): Record<string, string> {
  const all: Record<string, string> = { ...extra };
  const value = getToken();
  if (value) all.Authorization = `Bearer ${value}`;
  return all;
}

interface ErrorBody {
  error?: { code?: string; message?: string };
}

async function failure(response: Response): Promise<ApiError> {
  let code = "http_error";
  let message = `HTTP ${response.status}`;
  try {
    const body = (await response.json()) as ErrorBody;
    if (body.error?.code) code = body.error.code;
    if (body.error?.message) message = body.error.message;
  } catch {
    // Not the JSON error shape: keep the status line.
  }
  const retry = Number(response.headers.get("Retry-After") ?? "");
  return new ApiError(response.status, code, message, Number.isFinite(retry) ? retry : null);
}

/** One typed request. A 401 is handed to the app so it can ask for a new token. */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: headers({ "Content-Type": "application/json", ...(init.headers as Record<string, string>) }),
  });
  if (response.status === 401) {
    clearToken();
    unauthorizedHandler?.();
    throw await failure(response);
  }
  if (!response.ok) throw await failure(response);
  return (await response.json()) as T;
}
