// The pipe's wall in 3D (three.js): the section's surface in its readings' band colours with each
// cell's edge drawn (fading out where cells get too small to see apart), the inner wall for depth, and
// a pin on the thinnest valid reading. Drag turns it, the wheel zooms, a right drag pans. Hovering a
// cell says which it is; a click (not a drag) picks it. The cell under the pointer is found from where
// the ray crosses the wall, not by testing triangles, so it stays quick at hundreds of thousands of
// cells. Drawn only when something changes, so an idle view costs nothing.
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

import { cellUnderRay, type PipeSurface } from "./pipe3d";

export type Rgb = [number, number, number];   // 0-1

type Props = {
  surface: PipeSurface;
  colourOf: (code: number) => string;   // a reading class's colour, as CSS hex (sRGB)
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
  const surfaceRef = useRef(surface);
  surfaceRef.current = surface;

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
    // Low ambient and a key light from above and to the left of the view, so dents shade
    scene.add(new THREE.HemisphereLight(0xffffff, 0x5c5a55, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 1.05);
    key.position.set(-0.5, 1, 0.7);
    camera.add(key);   // the light turns with the view, so the side looked at is lit

    const wall = new THREE.Mesh(new THREE.BufferGeometry(), cellEdgeMaterial());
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
    const toPipe = new THREE.Matrix4();
    const cellAt = (e: PointerEvent): number | null => {
      const r = renderer.domElement.getBoundingClientRect();
      pointer.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      raycaster.setFromCamera(pointer, camera);
      toPipe.copy(pipe.matrixWorld).invert();
      const ray = raycaster.ray.clone().applyMatrix4(toPipe);
      return cellUnderRay(ray.origin.toArray(), ray.direction.toArray(), surfaceRef.current);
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
    // A byte a channel, in linear light (the colours are sRGB; three.js converts them as it sets them)
    const linear = new Map<number, [number, number, number]>();
    const colours = new Uint8Array(surface.cells * 12);
    for (let c = 0; c < surface.cells; c++) {
      const code = surface.cellCodes[c]!;
      let rgb = linear.get(code);
      if (!rgb) {
        const col = new THREE.Color(colourOf(code));
        rgb = [Math.round(col.r * 255), Math.round(col.g * 255), Math.round(col.b * 255)];
        linear.set(code, rgb);
      }
      for (let k = 0; k < 4; k++) colours.set(rgb, c * 12 + k * 3);
    }
    geometry.setAttribute("color", new THREE.BufferAttribute(colours, 3, true));
    geometry.setAttribute("corner", new THREE.BufferAttribute(surface.corners, 2, true));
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

/**
 * The wall's material: lit vertex colours, with each cell's edge darkened a pixel wide. The edge fades
 * out as cells shrink below a few pixels on screen, so a far or long view isn't a grey mesh.
 */
function cellEdgeMaterial(): THREE.MeshLambertMaterial {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec2 corner;\nvarying vec2 vCorner;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvCorner = corner;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vCorner;")
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
        vec2 fw = max(fwidth(vCorner), vec2(1e-6));
        vec2 toEdge = min(vCorner, 1.0 - vCorner) / fw;           // pixels to the cell's nearest edges
        float line = 1.0 - clamp(min(toEdge.x, toEdge.y) - 0.5, 0.0, 1.0);
        float big = clamp((1.0 / max(fw.x, fw.y) - 5.0) / 8.0, 0.0, 1.0);   // cells over ~5 px across get edges
        diffuseColor.rgb *= 1.0 - 0.5 * line * big;`,
      );
  };
  return material;
}
