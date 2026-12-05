// The pipe's wall in 3D (three.js): the section's surface in its readings' band colours, the inner wall
// for depth, and a marker on the thinnest valid reading. Drag turns it, the wheel zooms, a right drag
// pans. Hovering a cell says which it is; a click (not a drag) picks it. Drawn only when something
// changes, so an idle view costs nothing.
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

import type { PipeSurface } from "./pipe3d";

export type Rgb = [number, number, number];   // 0-1

type Props = {
  surface: PipeSurface;
  colourOf: (code: number) => Rgb;
  background: Rgb;
  innerRadiusMm: number;
  marker: [number, number, number] | null;   // a point on the wall: a pin stands out from it
  markerColour: Rgb;
  fitKey: string;               // when it changes, the camera frames the section again
  faceAngle: number;            // radians round the pipe: the camera faces this side (the thinnest reading's)
  onHover: (cell: number | null, x: number, y: number) => void;   // x, y in the view
  onPick: (cell: number) => void;
};

type World = {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  wall: THREE.Mesh;
  inner: THREE.Mesh;
  marker: THREE.Mesh;
  stem: THREE.Mesh;
  pipe: THREE.Group;
  draw: () => void;
};

export function PipeView({ surface, colourOf, background, innerRadiusMm, marker, markerColour, fitKey, faceAngle, onHover, onPick }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const world = useRef<World | null>(null);
  const handlers = useRef({ onHover, onPick });
  handlers.current = { onHover, onPick };

  // The scene, once
  useEffect(() => {
    const el = box.current!;
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    el.appendChild(renderer.domElement);
    renderer.domElement.style.display = "block";

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 1, 1e7);
    scene.add(camera);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8780, 0.75));
    const key = new THREE.DirectionalLight(0xffffff, 0.8);
    key.position.set(0.4, 1, 0.6);
    camera.add(key);   // the light turns with the view, so the side looked at is lit

    const wall = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    const inner = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshLambertMaterial({ color: 0x77736b, side: THREE.DoubleSide }));
    const markerMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial());
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 12), markerMesh.material);
    const pipe = new THREE.Group();   // turned so the side asked for faces the camera, the pipe level on screen
    pipe.add(wall, inner, markerMesh, stem);
    scene.add(pipe);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = false;
    const draw = () => renderer.render(scene, camera);
    controls.addEventListener("change", draw);

    const resized = new ResizeObserver(() => {
      const { clientWidth: w, clientHeight: h } = el;
      if (!w || !h) return;
      renderer.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      draw();
    });
    resized.observe(el);

    // Hover and pick: a press that doesn't move is a click, a moving one turns the view
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const cellAt = (e: PointerEvent): number | null => {
      const r = renderer.domElement.getBoundingClientRect();
      pointer.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      raycaster.setFromCamera(pointer, camera);
      const hit = raycaster.intersectObject(wall)[0];
      return hit?.faceIndex != null ? Math.floor(hit.faceIndex / 2) : null;
    };
    let down: [number, number] | null = null;
    const onMove = (e: PointerEvent) => {
      if (e.buttons) return handlers.current.onHover(null, 0, 0);
      const r = el.getBoundingClientRect();
      handlers.current.onHover(cellAt(e), e.clientX - r.left, e.clientY - r.top);
    };
    const onDown = (e: PointerEvent) => (down = [e.clientX, e.clientY]);
    const onUp = (e: PointerEvent) => {
      if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 4 && e.button === 0) {
        const cell = cellAt(e);
        if (cell !== null) handlers.current.onPick(cell);
      }
      down = null;
    };
    const onLeave = () => handlers.current.onHover(null, 0, 0);
    const canvas = renderer.domElement;
    canvas.addEventListener("pointermove", onMove);
    canvas.addEventListener("pointerdown", onDown);
    canvas.addEventListener("pointerup", onUp);
    canvas.addEventListener("pointerleave", onLeave);

    world.current = { renderer, scene, camera, controls, wall, inner, marker: markerMesh, stem, pipe, draw };
    return () => {
      resized.disconnect();
      canvas.removeEventListener("pointermove", onMove);
      canvas.removeEventListener("pointerdown", onDown);
      canvas.removeEventListener("pointerup", onUp);
      canvas.removeEventListener("pointerleave", onLeave);
      controls.dispose();
      stem.geometry.dispose();
      for (const m of [wall, inner, markerMesh]) {
        m.geometry.dispose();
        (m.material as THREE.Material).dispose();
      }
      renderer.dispose();
      canvas.remove();
      world.current = null;
    };
  }, []);

  // The wall, its inner face and the marker, whenever the section, its depth or the colours change
  useEffect(() => {
    const w = world.current;
    if (!w) return;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(surface.positions, 3));
    geometry.setIndex(new THREE.BufferAttribute(surface.indices, 1));
    // The tokens are sRGB; three.js works in linear light
    const linear = new Map<number, Rgb>();
    const colours = new Float32Array(surface.cells * 12);
    for (let c = 0; c < surface.cells; c++) {
      const code = surface.cellCodes[c]!;
      if (!linear.has(code)) {
        const col = new THREE.Color().setRGB(...colourOf(code), THREE.SRGBColorSpace);
        linear.set(code, [col.r, col.g, col.b]);
      }
      const rgb = linear.get(code)!;
      for (let k = 0; k < 4; k++) colours.set(rgb, c * 12 + k * 3);
    }
    geometry.setAttribute("color", new THREE.BufferAttribute(colours, 3));
    geometry.computeVertexNormals();
    w.wall.geometry.dispose();
    w.wall.geometry = geometry;

    const inner = new THREE.CylinderGeometry(innerRadiusMm, innerRadiusMm, surface.lengthMm, 96, 1, true);
    inner.rotateZ(Math.PI / 2);   // its axis along x, as the wall's
    w.inner.geometry.dispose();
    w.inner.geometry = inner;

    // A pin on the thinnest reading: a stem from the wall out past the outer surface, a head on top
    w.marker.visible = w.stem.visible = marker !== null;
    if (marker) {
      const R = surface.outerRadiusMm;
      const out = new THREE.Vector3(0, marker[1], marker[2]).normalize();
      const foot = new THREE.Vector3(...marker);
      const head = new THREE.Vector3(marker[0], 0, 0).addScaledVector(out, R * 1.35);
      w.marker.position.copy(head);
      w.marker.scale.setScalar(R * 0.06);
      w.stem.position.copy(foot.clone().add(head).multiplyScalar(0.5));
      w.stem.scale.set(R * 0.012, foot.distanceTo(head), R * 0.012);
      w.stem.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), out);
      (w.marker.material as THREE.MeshBasicMaterial).color.setRGB(...markerColour, THREE.SRGBColorSpace);
    }
    w.scene.background = new THREE.Color().setRGB(...background, THREE.SRGBColorSpace);
    w.draw();
  }, [surface, colourOf, background, innerRadiusMm, marker, markerColour]);

  // The camera frames the section, facing the side asked for, a little along the pipe
  useEffect(() => {
    const w = world.current;
    if (!w) return;
    const half = Math.hypot(surface.lengthMm / 2, surface.outerRadiusMm);
    const vFov = THREE.MathUtils.degToRad(w.camera.fov);
    const hFov = 2 * Math.atan(Math.tan(vFov / 2) * w.camera.aspect);
    const distance = (half / Math.sin(Math.min(vFov, hFov) / 2)) * 0.68;
    const dir = new THREE.Vector3(0.12, 0.8, 0.58).normalize();   // from above and in front, a little along
    w.pipe.rotation.x = Math.atan2(dir.z, dir.y) - faceAngle;   // the side at faceAngle turned towards the camera
    w.pipe.updateMatrixWorld();
    w.camera.position.copy(dir.multiplyScalar(distance));
    w.camera.near = distance / 100;
    w.camera.far = distance * 20;
    w.camera.updateProjectionMatrix();
    w.controls.target.set(0, 0, 0);
    w.controls.update();
    w.draw();
  }, [fitKey]);   // eslint-disable-line react-hooks/exhaustive-deps

  return <div ref={box} className="absolute inset-0 cursor-grab active:cursor-grabbing" role="img" aria-label="The pipe's wall in 3D, coloured by thickness band" />;
}
