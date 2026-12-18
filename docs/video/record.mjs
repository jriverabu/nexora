// Records a narrated tour of the running app and joins picture and voice.
//   NEXORA_CREDS=creds.json node record.mjs demo|completo
// The narration clips are audio/<segment id>.mp3; each segment lasts at least as long as its clip.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, rmSync } from "node:fs";
import { BASE, MAIL, creds, here, launch } from "./common.mjs";

const which = process.argv[2] ?? "demo";
const FFMPEG = process.env.FFMPEG ?? "ffmpeg";
const FFPROBE = process.env.FFPROBE ?? "ffprobe";
const SIZE = { width: 1600, height: 900 };
const tmp = `${here}tmp-${which}`;
rmSync(tmp, { recursive: true, force: true });
mkdirSync(tmp, { recursive: true });

const audio = (id) => `${here}audio/${id}.mp3`;
const seconds = (file) =>
  Number(execFileSync(FFPROBE, ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]).toString());

const browser = await launch();
const problems = [];

async function login(page, who) {
  await page.goto(`${BASE}/login`);
  await page.getByLabel(/correo/i).fill(creds[who].email);
  await page.getByLabel(/contraseña/i).fill(creds[who].password);
  await page.getByRole("button", { name: /iniciar sesión|entrar/i }).click();
  await page.waitForURL((url) => !url.pathname.startsWith("/login"));
}

// Session and product ids are prepared off camera.
const setup = await browser.newContext();
const setupPage = await setup.newPage();
await login(setupPage, "client");
const products = await setupPage.evaluate(async () => (await fetch("/api/v1/products")).json());
const id = Object.fromEntries(products.map((p) => [p.code, p.id]));
const clientState = await setup.storageState();
await setup.close();

const context = await browser.newContext({
  viewport: SIZE,
  colorScheme: "light",
  acceptDownloads: true,
  storageState: which === "demo" ? clientState : undefined,
  recordVideo: { dir: tmp, size: SIZE },
});
// Headless recordings have no mouse pointer; draw one.
await context.addInitScript(() => {
  addEventListener("DOMContentLoaded", () => {
    const dot = document.createElement("div");
    dot.style.cssText =
      "position:fixed;z-index:2147483647;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;" +
      "background:rgba(255,196,0,.55);border:2px solid #0e1033;pointer-events:none;left:-40px;top:-40px;transition:transform .12s";
    document.body.appendChild(dot);
    addEventListener("mousemove", (e) => {
      dot.style.left = `${e.clientX}px`;
      dot.style.top = `${e.clientY}px`;
    }, true);
    addEventListener("mousedown", () => (dot.style.transform = "scale(.65)"), true);
    addEventListener("mouseup", () => (dot.style.transform = ""), true);
  });
});
const page = await context.newPage();
page.setDefaultTimeout(8000);
const origin = Date.now();
const marks = [];
const wait = (ms) => page.waitForTimeout(ms);

async function go(path) {
  await page.goto(path.startsWith("http") ? path : BASE + path);
  await wait(900);
}
async function point(locator) {
  await locator.scrollIntoViewIfNeeded();
  const box = await locator.boundingBox();
  if (box) await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps: 22 });
}
async function click(locator) {
  await point(locator);
  await wait(250);
  await locator.click();
  await wait(500);
}
async function type(locator, text) {
  await click(locator);
  await locator.fill("");
  await locator.pressSequentially(text, { delay: 35 });
}
async function scrollTo(y, ms = 1600) {
  await page.evaluate(
    ([target, time]) =>
      new Promise((done) => {
        const from = scrollY;
        const to = Math.min(target, document.documentElement.scrollHeight - innerHeight);
        const start = performance.now();
        const step = (now) => {
          const k = Math.min(1, (now - start) / time);
          scrollTo({ top: from + (to - from) * (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2), behavior: "instant" });
          if (k < 1) requestAnimationFrame(step);
          else done();
        };
        requestAnimationFrame(step);
      }),
    [y, ms],
  );
}
async function slide(locator, to, ms = 1400) {
  await point(locator);
  const [min, max, value] = await locator.evaluate((e) => [+e.min || 0, +e.max || 100, +e.value]);
  const end = min + (max - min) * to;
  for (let i = 1; i <= 24; i++) {
    await locator.fill(String(Math.round((value + ((end - value) * i) / 24) * 100) / 100)).catch(() => {});
    await wait(ms / 24);
  }
}
/** Scrolls so the whole viewer, with its controls, is on screen. */
async function frameViewer() {
  const viewer = page.locator(".viewer3d").first();
  await viewer.waitFor({ timeout: 20000 });
  const top = await viewer.evaluate((e) => e.getBoundingClientRect().top + scrollY);
  await scrollTo(Math.max(0, top - 95), 900);
}
async function orbit() {
  const canvas = page.locator(".viewer3d canvas").first();
  await canvas.waitFor({ timeout: 20000 });
  await frameViewer();
  await point(canvas);
  const box = await canvas.boundingBox();
  const [x, y] = [box.x + box.width / 2, box.y + box.height / 2];
  await page.mouse.down();
  await page.mouse.move(x + 170, y + 30, { steps: 45 });
  await page.mouse.move(x - 120, y - 20, { steps: 55 });
  await page.mouse.up();
}
const explode = () => page.locator(".viewer3d input[type=range]").first();
const view = (name) => click(page.getByRole("button", { name, exact: true }));
const link = (name) => page.getByRole("link", { name }).first();
const button = (name) => page.getByRole("button", { name }).first();
const bench = () => page.locator(".bench input[type=range]");

/** One narrated block: run the actions, then hold until the voice has finished. */
async function segment(name, actions) {
  const start = Date.now();
  marks.push({ name, at: start - origin });
  try {
    await actions();
  } catch (error) {
    problems.push(`${name}: ${error.message.split("\n")[0]}`);
  }
  const rest = seconds(audio(name)) * 1000 + 700 - (Date.now() - start);
  if (rest > 0) await wait(rest);
  console.log(name, ((Date.now() - start) / 1000).toFixed(1), "s");
}

async function destination() {
  await type(page.getByLabel("Código de país"), "CO");
  await type(page.getByLabel("Ciudad"), "Bogotá");
  await type(page.getByLabel("Código postal"), "111321");
  await type(page.getByLabel("Dirección"), "Carrera 30 # 45-03");
}
async function order() {
  await click(button(/Pedir (cotización|este modelo)/));
  await page.waitForURL(/quotations/, { timeout: 30000 });
}

/** Waits for the progress page to finish and opens the quotation. */
async function openQuote() {
  await page.getByText("La cotización se envió a tu correo").first().waitFor({ timeout: 45000 });
  await click(link("Ver detalle de la cotización"));
  await page.getByRole("button", { name: "Confirmar pedido" }).waitFor({ timeout: 20000 });
}

async function demo() {
  await go("/");
  await segment("d1", async () => {
    await slide(bench().nth(0), 0.95);
    await slide(bench().nth(1), 0.8);
    await slide(bench().nth(2), 1);
  });
  await segment("d2", async () => {
    await scrollTo(620, 2000);
    await wait(1500);
    await scrollTo(1050, 1800);
  });
  await segment("d3", async () => {
    await go(`/products/${id.DRONE_FRAME_FPV}`);
    await orbit();
    await slide(explode(), 0.8);
    await slide(explode(), 0);
  });
  await segment("d4", async () => {
    await go(`/products/${id.MUSIC_BOX_3D}`);
    await destination();
    await order();
  });
  await segment("d5", async () => {
    await openQuote();
    await scrollTo(700, 2200);
    await wait(800);
    await go(MAIL);
    await click(page.getByText(/Tu cotización/).first());
  });
  await segment("d6", async () => {
    await go("/");
    await slide(bench().nth(2), 0.7);
    await slide(bench().nth(2), 0);
  });
}

async function completo() {
  const newUser = { email: `recorrido${Date.now() % 100000}@example.com`, password: creds.client.password };
  await go("/");
  await segment("f01", async () => {
    await wait(5000);
    await slide(bench().nth(0), 0.95);
    await slide(bench().nth(1), 0.85);
    await slide(bench().nth(2), 1);
    await slide(bench().nth(2), 0);
  });
  await segment("f02", async () => {
    await click(link("Registrarse"));
    await type(page.getByLabel("Nombre"), "Camilo Demo");
    await type(page.getByLabel(/correo/i), newUser.email);
    await type(page.getByLabel("Contraseña", { exact: true }), newUser.password);
    await type(page.getByLabel("Confirmar contraseña"), newUser.password);
    await point(page.locator(".checkbox-row"));
    await wait(900);
    await click(button("Registrarse"));
    await page.waitForURL(/login/);
    await type(page.getByLabel(/correo/i), newUser.email);
    await type(page.getByLabel(/contraseña/i), newUser.password);
    await click(button(/iniciar sesión|entrar/i));
    await page.waitForURL((url) => !url.pathname.startsWith("/login"));
  });
  await segment("f03", async () => {
    await scrollTo(620, 1500);
    await type(page.getByLabel("Buscar productos"), "dron");
    await wait(1200);
    await page.getByLabel("Buscar productos").fill("");
    await wait(500);
    await go("/categorias/chasis-dron");
  });
  await segment("f04", async () => {
    await go(`/products/${id.EXTERIOR_TABLE_3D}`);
    await orbit();
    await page.mouse.wheel(0, -240);
    await wait(600);
    for (const name of ["Frontal", "Superior", "Lateral", "Isométrica"]) await view(name);
    await slide(explode(), 0.8);
    await slide(explode(), 0);
    const part = page.locator(".viewer3d input[type=checkbox]").first();
    if (await part.count()) {
      await click(part);
      await click(part);
    }
  });
  await segment("f05", async () => {
    await go(`/products/${id.INTERIOR_DESK_3D}`);
    await click(button("Personalizar"));
    await wait(1200);
    const sliders = page.getByRole("slider", { name: /Control deslizante de/ });
    const total = await sliders.count();
    for (let i = 0; i < Math.min(total, 3); i++) await slide(sliders.nth(i), [0.35, 0.5, 0.45][i], 900);
    const selects = page.locator(".configurator select, form select");
    const count = await selects.count();
    for (let i = 0; i < count; i++) {
      const select = selects.nth(i);
      await point(select);
      const options = await select.locator("option").evaluateAll((list) => list.map((o) => o.value).filter(Boolean));
      if (options.length > 1) await select.selectOption(options[options.length - 1]);
      await wait(500);
    }
    await scrollTo(0);
    await wait(2500);
    await orbit();
  });
  await segment("f06", async () => {
    await go(`/products/${id.MUSIC_BOX_3D}`);
    const melody = page.getByLabel("Melodía", { exact: true });
    await click(melody);
    await melody.fill("");
    await melody.pressSequentially("C4 D4 E4 C4 E4 F4 G4:2 G4 A4 G4 F4 E4 C4", { delay: 80 });
    await wait(1500);
    await point(button(/Descargar tabla de pines/));
    await wait(800);
    await click(button(/Descargar tabla de pines/));
  });
  await segment("f07", async () => {
    await go(`/products/${id.DRONE_FRAME_FPV}`);
    await click(button("Personalizar"));
    await wait(800);
    const radios = page.getByRole("radio");
    if (await radios.count()) await click(radios.nth(2));
    const selects = page.locator("form select, .configurator select");
    if (await selects.count()) {
      await point(selects.first());
      const values = await selects.first().locator("option").evaluateAll((list) => list.map((o) => o.value));
      await selects.first().selectOption(values[values.length - 1]);
    }
    await scrollTo(0);
    await wait(2500);
    await orbit();
    await slide(explode(), 0.7);
  });
  await segment("f08", async () => {
    await destination();
    await order();
    await wait(2000);
  });
  await segment("f09", async () => {
    await openQuote();
    await scrollTo(650, 2200);
    await wait(1200);
    await point(button(/Descargar plano/));
    await wait(1200);
    await scrollTo(1700, 2500);
    await wait(800);
    await click(button("Confirmar pedido"));
    const confirm = page.getByRole("button", { name: /^(Sí, )?[Cc]onfirmar/ });
    if (await confirm.count()) await click(confirm.first());
    await wait(1500);
  });
  await segment("f10", async () => {
    await go(MAIL);
    await click(page.getByText(/Tu cotización/).first());
    await wait(2000);
    await page.mouse.wheel(0, 500);
  });
  await segment("f11", async () => {
    await context.clearCookies();
    await login(page, "seller");
    await go("/seller");
    await type(page.getByLabel("Nombre"), "Repisa modular");
  });
  await segment("f12", async () => {
    await context.clearCookies();
    await login(page, "admin");
    await go("/admin");
    await wait(2000);
    await click(page.getByRole("link", { name: "Materiales e inventario", exact: true }));
    await scrollTo(600, 2000);
    await scrollTo(0, 600);
    await click(page.getByRole("link", { name: "Tarifas y precios", exact: true }));
    await scrollTo(700, 2200);
  });
  await segment("f13", async () => {
    await scrollTo(0, 500);
    await click(page.getByRole("link", { name: "Productos", exact: true }));
    await scrollTo(400, 1200);
    await scrollTo(0, 400);
    await click(page.getByRole("link", { name: "Cotizaciones", exact: true }));
    await wait(1200);
    await click(page.getByRole("link", { name: "Trabajos y auditoría", exact: true }));
    await scrollTo(900, 2500);
  });
  await segment("f14", async () => {
    await go("/");
    await click(page.locator("header button").last());
    await wait(1200);
    await slide(bench().nth(0), 0.3);
    await slide(bench().nth(2), 0.8);
    await slide(bench().nth(2), 0);
  });
}

await (which === "demo" ? demo() : completo());
await wait(800);
const video = page.video();
await context.close();
await browser.close();
const raw = await video.path();

// The recording starts when the page is created, so every mark is also an offset in the video.
const trim = Math.max(0, marks[0].at - 300);
const inputs = ["-ss", (trim / 1000).toFixed(3), "-i", raw];
for (const mark of marks) inputs.push("-i", audio(mark.name));
const delays = marks.map((m, i) => `[${i + 1}:a]adelay=${Math.round(m.at - trim + 250)}:all=1[a${i}]`);
const mix = `${marks.map((_, i) => `[a${i}]`).join("")}amix=inputs=${marks.length}:normalize=0,loudnorm=I=-16:TP=-1.5[a]`;
const out = `${here}nexora-${which === "demo" ? "demo" : "recorrido-completo"}.mp4`;
execFileSync(FFMPEG, [
  "-y", "-loglevel", "error", ...inputs,
  "-filter_complex", `${delays.join(";")};${mix};[0:v]scale=1920:1080:flags=lanczos,fps=30[v]`,
  "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
  "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out,
]);
if (existsSync(out)) rmSync(tmp, { recursive: true, force: true });
console.log("saved", out, seconds(out).toFixed(1), "s");
console.log("problems:", problems.length ? problems : "none");
