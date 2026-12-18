// Captures the footage for the sales video from the running app.  NEXORA_CREDS=creds.json node capture.mjs
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { BASE, creds, launch } from "../common.mjs";

const out = new URL("./public/", import.meta.url).pathname.replace(/^\/(\w:)/, "$1");
const browser = await launch();
const context = await browser.newContext({ viewport: { width: 1366, height: 900 }, deviceScaleFactor: 2, colorScheme: "light", acceptDownloads: true });
const page = await context.newPage();
const wait = (ms) => page.waitForTimeout(ms);

await page.goto(`${BASE}/`);
await wait(2500);
await page.screenshot({ path: `${out}hero.png` });

await page.goto(`${BASE}/login`);
await page.getByLabel(/correo/i).fill(creds.client.email);
await page.getByLabel(/contraseña/i).fill(creds.client.password);
await page.getByRole("button", { name: /iniciar sesión|entrar/i }).click();
await page.waitForURL((url) => !url.pathname.startsWith("/login"));
const products = await page.evaluate(async () => (await (await fetch("/api/v1/products")).json()));
const id = Object.fromEntries(products.map((p) => [p.code, p.id]));

// Each model: a turn followed by the exploded view, one still per frame.
for (const [name, code] of [["caja", "MUSIC_BOX_3D"], ["escritorio", "INTERIOR_DESK_3D"], ["mesa", "EXTERIOR_TABLE_3D"], ["dron", "DRONE_FRAME_FPV"]]) {
  await page.goto(`${BASE}/products/${id[code]}`);
  const canvas = page.locator("canvas").first();
  await canvas.waitFor({ timeout: 30000 });
  await wait(4000);
  await canvas.scrollIntoViewIfNeeded();
  const box = await canvas.boundingBox();
  mkdirSync(`${out}${name}`, { recursive: true });
  const slider = page.getByLabel(/despiece/i).first();
  const y = box.y + box.height / 2;
  let x = box.x + box.width * 0.3;
  await page.mouse.move(x, y);
  await page.mouse.down();
  for (let i = 0; i < 60; i++) {
    x += (box.width * 0.4) / 60;
    await page.mouse.move(x, y);
    await wait(60);
    await canvas.screenshot({ path: `${out}${name}/${String(i).padStart(3, "0")}.png` });
  }
  await page.mouse.up();
  const hasSlider = await slider.count();
  for (let i = 60; i < 90; i++) {
    if (hasSlider) {
      await slider.evaluate((el, t) => {
        const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
        set.call(el, String(Number(el.min || 0) + (Number(el.max || 1) - Number(el.min || 0)) * t));
        el.dispatchEvent(new Event("input", { bubbles: true }));
        el.dispatchEvent(new Event("change", { bubbles: true }));
      }, ((i - 59) / 30) * 0.8);
    }
    await wait(80);
    await canvas.screenshot({ path: `${out}${name}/${String(i).padStart(3, "0")}.png` });
  }
  console.log("captured", name, "slider", hasSlider);
}

// The quotation of the music box: price card, delivery card and the drawing PDF.
await page.goto(`${BASE}/quotations`);
await wait(1500);
await page.locator('a[href^="/quotations/"]').first().click();
await page.waitForURL(/quotations\/.+/);
await wait(5000);
const card = (title) => page.getByRole("heading", { name: title, exact: true }).locator("..");
await card("Precio").screenshot({ path: `${out}precio.png` });
await card("Estimación de entrega").screenshot({ path: `${out}entrega.png` });
const [download] = await Promise.all([page.waitForEvent("download"), page.getByText("Descargar plano (PDF)").click()]);
await download.saveAs(`${out}plano.pdf`);
execFileSync("python", ["-c", "import pypdfium2 as p,sys; p.PdfDocument(sys.argv[1])[0].render(scale=2.2).to_pil().save(sys.argv[2])", `${out}plano.pdf`, `${out}plano.png`]);
console.log("captured quotation");
await browser.close();
