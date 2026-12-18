import { BoxGeometry, Group, Mesh, MeshBasicMaterial } from "three";
import { describe, expect, it } from "vitest";
import { setExplode } from "./explode";

function cube(x: number): Mesh {
  const mesh = new Mesh(new BoxGeometry(1, 1, 1), new MeshBasicMaterial());
  mesh.position.set(x, 0, 0);
  return mesh;
}

function model() {
  const root = new Group();
  const left = cube(-2);
  const right = cube(2);
  const centre = cube(0);
  root.add(left, right, centre);
  return { root, left, right, centre };
}

describe("setExplode", () => {
  it("moves each part away from the centre and leaves the central part in place", () => {
    const { root, left, right, centre } = model();
    setExplode(root, 0.5);
    expect(left.position.x).toBeCloseTo(-3);
    expect(right.position.x).toBeCloseTo(3);
    expect(centre.position.x).toBeCloseTo(0);
  });

  it("puts every part back exactly when the factor returns to 0", () => {
    const { root, left, right } = model();
    setExplode(root, 1);
    setExplode(root, 0.3);
    setExplode(root, 0);
    expect(left.position.x).toBeCloseTo(-2);
    expect(right.position.x).toBeCloseTo(2);
  });

  it("does not compound when called twice with the same factor", () => {
    const { root, right } = model();
    setExplode(root, 0.5);
    setExplode(root, 0.5);
    expect(right.position.x).toBeCloseTo(3);
  });

  it("ignores a model without meshes and negative factors", () => {
    expect(() => setExplode(new Group(), 1)).not.toThrow();
    const { root, right } = model();
    setExplode(root, -4);
    expect(right.position.x).toBeCloseTo(2);
  });
});
