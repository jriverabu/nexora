// Shared helpers to capture the running app. Needs Google Chrome or Edge and the frontend node_modules.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(new URL("../../marketplace-frontend/package.json", import.meta.url));
export const { chromium } = require("@playwright/test");

export const BASE = process.env.NEXORA_URL ?? "http://localhost:3200";
export const MAIL = process.env.NEXORA_MAIL ?? "http://localhost:8225";
export const creds = JSON.parse(readFileSync(process.env.NEXORA_CREDS, "utf8"));
export const here = fileURLToPath(new URL(".", import.meta.url));

export async function launch() {
  return chromium.launch({
    channel: process.env.NEXORA_BROWSER ?? "chrome",
    args: ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"],
  });
}
