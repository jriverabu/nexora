import { Box3, Vector3 } from "three";
import type { Mesh, Object3D } from "three";

const BASE = "explodeBase";

function meshes(root: Object3D): Mesh[] {
  const found: Mesh[] = [];
  root.traverse((node) => {
    if ((node as Mesh).isMesh) found.push(node as Mesh);
  });
  return found;
}

/**
 * Exploded view: every mesh moves away from the centre of the model in a straight line, `factor` times the distance
 * between its own centre and the model centre (0 = assembled, 1 = each part twice as far from the centre).
 * The first call remembers each part's assembled position, so calling it again with 0 puts everything back exactly.
 */
export function setExplode(root: Object3D, factor: number): void {
  const parts = meshes(root);
  if (parts.length === 0) return;
  root.updateWorldMatrix(true, true);
  for (const part of parts) {
    if (!part.userData[BASE]) part.userData[BASE] = part.position.clone();
  }
  // Centres are measured on the assembled model, so they never drift while the slider moves.
  const assembled = new Map<Mesh, Vector3>();
  const all = new Box3();
  for (const part of parts) {
    const saved = part.position.clone();
    part.position.copy(part.userData[BASE] as Vector3);
    part.updateWorldMatrix(true, false);
    const box = new Box3().setFromObject(part);
    assembled.set(part, box.getCenter(new Vector3()));
    all.union(box);
    part.position.copy(saved);
  }
  const centre = all.getCenter(new Vector3());
  for (const part of parts) {
    const base = part.userData[BASE] as Vector3;
    const world = assembled.get(part) ?? centre;
    const delta = world.clone().sub(centre).multiplyScalar(Math.max(0, factor));
    const parent = part.parent;
    part.position.copy(base);
    if (parent && delta.lengthSq() > 0) {
      parent.updateWorldMatrix(true, false);
      const from = parent.worldToLocal(world.clone());
      const to = parent.worldToLocal(world.clone().add(delta));
      part.position.add(to.sub(from));
    }
  }
}
