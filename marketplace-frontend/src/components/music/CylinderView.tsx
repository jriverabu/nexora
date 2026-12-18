"use client";
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { isWebGLAvailable } from "@/components/viewer3d/webgl";
import { type CylinderSpec, type Pin } from "@/lib/music/melody";

/** Rotating 3D view of the pin cylinder: the drum, its axis and one small cylinder per pin. */
export function CylinderView({ pins, cylinder }: { pins: readonly Pin[]; cylinder: CylinderSpec }) {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = host.current;
    if (!el || !isWebGLAvailable()) return;
    const width = el.clientWidth || 480;
    const height = 260;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(width, height);
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(35, width / height, 1, 1000);
    const radius = cylinder.diameterMm / 2;
    camera.position.set(cylinder.lengthMm * 0.3, radius * 3.2, cylinder.lengthMm * 1.15);
    camera.lookAt(0, 0, 0);
    scene.add(new THREE.AmbientLight(0xffffff, 1.4));
    const light = new THREE.DirectionalLight(0xffffff, 2.2);
    light.position.set(40, 60, 80);
    scene.add(light);

    const drum = new THREE.Group();
    const body = new THREE.Mesh(
      new THREE.CylinderGeometry(radius, radius, cylinder.lengthMm, 48),
      new THREE.MeshStandardMaterial({ color: 0xc8a25a, metalness: 0.6, roughness: 0.4 }),
    );
    body.rotation.z = Math.PI / 2; // axis along X
    drum.add(body);
    const pinGeometry = new THREE.CylinderGeometry(
      cylinder.pinDiameterMm / 2,
      cylinder.pinDiameterMm / 2,
      1.6,
      10,
    );
    const pinMaterial = new THREE.MeshStandardMaterial({ color: 0xe9e4d8, metalness: 0.8, roughness: 0.3 });
    for (const pin of pins) {
      const mesh = new THREE.Mesh(pinGeometry, pinMaterial);
      const a = (pin.angleDeg * Math.PI) / 180;
      const x = pin.axialMm - cylinder.lengthMm / 2;
      mesh.position.set(x, Math.cos(a) * (radius + 0.6), Math.sin(a) * (radius + 0.6));
      mesh.rotation.x = a - Math.PI / 2 + Math.PI / 2 * 0; // pin axis radial
      mesh.quaternion.setFromUnitVectors(
        new THREE.Vector3(0, 1, 0),
        new THREE.Vector3(0, Math.cos(a), Math.sin(a)),
      );
      drum.add(mesh);
    }
    scene.add(drum);

    let frame = 0;
    const tick = () => {
      drum.rotation.x += 0.012;
      renderer.render(scene, camera);
      frame = requestAnimationFrame(tick);
    };
    tick();
    return () => {
      cancelAnimationFrame(frame);
      renderer.dispose();
      body.geometry.dispose();
      pinGeometry.dispose();
      pinMaterial.dispose();
      renderer.domElement.remove();
    };
  }, [pins, cylinder]);
  return <div ref={host} className="melody-3d" role="img" aria-label="Cilindro de pines en 3D" />;
}
