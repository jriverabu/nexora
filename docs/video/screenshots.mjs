// Saves the screenshots used by the manuals.  NEXORA_CREDS=creds.json node screenshots.mjs
import { BASE, MAIL, creds, here, launch } from "./common.mjs";

const out = `${here}../capturas/`;
const browser = await launch();
const errors = [];

async function session(who, theme = "light") {
  const context = await browser.newContext({ viewport: { width: 1366, height: 850 }, colorScheme: theme });
  const page = await context.newPage();
  page.on("pageerror", (e) => errors.push(e.message.slice(0, 160)));
  if (who) {
    await page.goto(`${BASE}/login`);
    await page.getByLabel(/correo/i).fill(creds[who].email);
    await page.getByLabel(/contraseña/i).fill(creds[who].password);
    await page.getByRole("button", { name: /iniciar sesión|entrar/i }).click();
    await page.waitForURL((url) => !url.pathname.startsWith("/login"));
  }
  return page;
}

async function shot(page, name, path, { full = false, wait = 2500 } = {}) {
  if (path !== null) await page.goto(path.startsWith("http") ? path : BASE + path);
  await page.waitForTimeout(wait);
  await page.screenshot({ path: `${out}${name}.png`, fullPage: full });
  console.log("shot", name);
}

let page = await session(null);
await shot(page, "01-inicio", "/");
await shot(page, "02-catalogo", "/", { full: true });
await shot(page, "03-registro", "/register");
await shot(page, "04-ingreso", "/login");
await shot(page, "05-categoria", "/categorias/chasis-dron");

page = await session("client");
const products = await page.evaluate(async () => (await (await fetch("/api/v1/products")).json()));
const id = Object.fromEntries(products.map((p) => [p.code, p.id]));
await shot(page, "06-escritorio", `/products/${id.INTERIOR_DESK_3D}`, { wait: 7000, full: true });
await shot(page, "07-mesa-exterior", `/products/${id.EXTERIOR_TABLE_3D}`, { wait: 7000, full: true });
await shot(page, "08-caja-musical", `/products/${id.MUSIC_BOX_3D}`, { wait: 7000, full: true });
await shot(page, "09-dron", `/products/${id.DRONE_FRAME_FPV}`, { wait: 7000, full: true });
await shot(page, "10-mis-cotizaciones", "/quotations");
const link = page.locator('a[href^="/quotations/"]').first();
await shot(page, "11-cotizacion", await link.getAttribute("href"), { wait: 6000, full: true });
await shot(page, "12-pedidos", "/orders");
await shot(page, "13-cuenta", "/account");
await shot(page, "14-correo", MAIL, { wait: 3000 });

page = await session("seller");
await shot(page, "15-vendedor", "/seller");

page = await session("admin");
await shot(page, "16-admin", "/admin");
await shot(page, "17-admin-productos", "/admin/products");
await shot(page, "18-admin-materiales", "/admin/materials");
await shot(page, "19-admin-operaciones", "/admin/operations");
await shot(page, "20-admin-precios", "/admin/pricing");
await shot(page, "21-admin-cotizaciones", "/admin/quotations", { full: true });

page = await session("client", "dark");
await shot(page, "22-inicio-oscuro", "/");

console.log("errors", errors);
await browser.close();
