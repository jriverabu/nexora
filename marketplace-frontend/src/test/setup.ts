import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterAll, afterEach, beforeAll } from "vitest";
import { setSessionExpiredHandler } from "@/lib/api/client";
import { clearAccessToken } from "@/lib/api/token-store";
import { server } from "./api-mock";

// The app formats numbers in the visitor's locale. Tests pin it, so they pass on any computer.
const NativeNumberFormat = Intl.NumberFormat;
Intl.NumberFormat = function (locales?: Intl.LocalesArgument, options?: Intl.NumberFormatOptions) {
  return new NativeNumberFormat(locales ?? "en-US", options);
} as unknown as typeof Intl.NumberFormat;

process.env.NEXT_PUBLIC_API_BASE_URL = "http://api.test/api/v1";

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => {
  cleanup();
  server.resetHandlers();
  clearAccessToken();
  setSessionExpiredHandler(null);
});
afterAll(() => server.close());
