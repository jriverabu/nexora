// Renders the category pictures from real catalog GLB models, with a transparent background.
// Run from marketplace-frontend: node scripts/brand/render_categories.mjs <exported catalog folder>
// then open http://localhost:3999 in any browser with WebGL; it saves the pictures and can be stopped.
import { createServer } from "node:http";
import { readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const models = {
  "mueble-interior": "muebles_interior/compacto-con-blanco-luzusb",
  "mueble-exterior": "muebles_exterior/rectangular-6-abierta-madera",
  "caja-musical": "cajas_musicales/floral-mediano",
  "chasis-dron": "drones/hexa-5-plegables-con",
};
const source = resolve(process.argv[2]);
const root = resolve(".");
const page = `<!doctype html><body style="margin:0"><canvas id="c" width="1200" height="750"></canvas>
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const renderer = new THREE.WebGLRenderer({ canvas: c, alpha: true, antialias: true, preserveDrawingBuffer: true });
const render = async (url) => {
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x555577, 2.1));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(2, 4, 3);
  scene.add(sun);
  const model = (await new GLTFLoader().loadAsync(url)).scene;
  model.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.material.metalness = Math.min(o.material.metalness ?? 0, 0.2); } });
  const box = new THREE.Box3().setFromObject(model);
  const size = box.getSize(new THREE.Vector3());
  model.position.sub(box.getCenter(new THREE.Vector3()));
  scene.add(model);
  const radius = size.length() / 2;
  const camera = new THREE.PerspectiveCamera(28, 1.6, radius / 100, radius * 20);
  const distance = radius / Math.sin((14 * Math.PI) / 180) * 0.86;
  camera.position.set(1, 0.7, 1.25).normalize().multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
  renderer.render(scene, camera);
  return c.toDataURL("image/png");
};
for (const [name, folder] of Object.entries(${JSON.stringify(models)})) {
  const data = await render("/models/" + folder + "/modelo.glb");
  await fetch("/save/" + name, { method: "POST", body: data });
}
document.title = "done";
</script>`;
createServer((req, res) => {
  const url = decodeURIComponent(req.url);
  if (req.method === "POST" && url.startsWith("/save/")) {
    const name = url.slice(6);
    if (!(name in models)) return res.writeHead(404).end();
    let body = "";
    req.on("data", (chunk) => (body += chunk));
    req.on("end", () => {
      writeFileSync(`public/categorias/${name}.png`, Buffer.from(body.split(",")[1], "base64"));
      console.log("saved", name);
      res.end();
    });
    return;
  }
  if (url === "/") return res.writeHead(200, { "content-type": "text/html" }).end(page);
  const file = url.startsWith("/three/")
    ? join(root, "node_modules", url)
    : join(source, url.replace("/models/", ""));
  try {
    const data = readFileSync(file);
    res.setHeader("content-type", file.endsWith(".js") ? "text/javascript" : "model/gltf-binary");
    res.end(data);
  } catch {
    res.writeHead(404).end();
  }
}).listen(3999, "127.0.0.1");
