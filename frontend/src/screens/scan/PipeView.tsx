// The pipe's wall in 3D (three.js): the section as blocks in their readings' band colours, outside and
// in the bore, with each face's edges drawn (fading out where they get too small to see apart), a pin
// on the thinnest valid reading, and a ruler along the pipe. It is seen from outside or from inside the
// bore, looking along it. A cell picked (a click, not a drag)
// is outlined with v1's indicators: its angle round from 0° (a reference line, a line at the cell and
// an arc between, labelled in degrees) and where it is along (a ring round the pipe dropping to a
// marker on the ruler, labelled in mm). Drag turns it, the wheel zooms, a right drag pans; hovering a
// cell says which it is. The cell under the pointer is found from where the ray crosses the wall, not
// by testing triangles, so it stays quick at hundreds of thousands of cells. Drawn only when
// something changes, so an idle view costs nothing.
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { Line2 } from "three/examples/jsm/lines/Line2.js";
import { LineGeometry } from "three/examples/jsm/lines/LineGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";

import { cellUnderRay, type PipeSurface } from "./pipe3d";

export type Rgb = [number, number, number];   // 0-1

const ANGLE = "#3b82f6";      // v1's angle indicator: blue
const ALONG = "#ef4444";      // v1's position indicator: red
const GUIDE = "#57534e";      // reference line, ruler and ticks
const PICKED = "#f5b301";     // the picked cell's outline
const TICKS = 10;
const one = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const whole = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

type Props = {
  surface: PipeSurface;
  colourOf: (code: number) => string;   // a reading class's colour, as CSS hex (sRGB)
  background: Rgb;
  marker: [number, number, number] | null;   // a point on the wall: a pin stands out from it
  markerColour: Rgb;
  fitKey: string;               // when it changes, the camera frames the section again
  view: "outside" | "inside";   // where the camera frames it from: outside, or in the bore looking along it
  faceAngle: number;            // radians round the pipe: the camera faces this side (the thinnest reading's)
  selected: number | null;      // the cell picked, in the section
  startMm: number;              // where the section starts along the scan, for the ruler
  onHover: (cell: number | null, x: number, y: number) => void;   // x, y in the view
  onPick: (cell: number | null) => void;                           // null: a click off the pipe
};

type Label = { el: HTMLDivElement; at: THREE.Vector3; space: THREE.Object3D | null };

type World = {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  wall: THREE.Mesh;
  inner: THREE.Mesh;
  marker: THREE.Mesh;
  stem: THREE.Mesh;
  pipe: THREE.Group;           // turns with the view's framing; the ruler stays put below it
  guides: THREE.Group;         // the ruler, in the world
  picked: THREE.Group;         // the picked cell's indicators in the pipe's frame
  pickedWorld: THREE.Group;    // and those in the world's (down to the ruler)
  lineMaterials: Set<LineMaterial>;
  labels: Map<string, Label>;
  overlay: HTMLDivElement;
  draw: () => void;
};

export function PipeView(props: Props) {
  const { surface, colourOf, background, marker, markerColour, fitKey, view, faceAngle, selected, startMm, onHover, onPick } = props;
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
    // The canvas fills its box by CSS and its pixel size follows the box, never the other way: sized in
    // pixels it could push the page past the window, bring in a scrollbar that narrows the box, shrink,
    // drop the scrollbar and grow again, flickering for ever
    renderer.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
    const overlay = document.createElement("div");   // labels, placed over the canvas each draw
    overlay.style.cssText = "position:absolute;inset:0;pointer-events:none;overflow:hidden";
    el.appendChild(overlay);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 1, 1e7);
    scene.add(camera);
    // Low ambient and a key light from above and to the left of the view, so blocks and dents shade
    scene.add(new THREE.HemisphereLight(0xffffff, 0x5c5a55, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 1.05);
    key.position.set(-0.5, 1, 0.7);
    camera.add(key);   // the light turns with the view, so the side looked at is lit

    const wall = new THREE.Mesh(new THREE.BufferGeometry(), edgeMaterial());
    const inner = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshLambertMaterial({ color: 0x77736b, side: THREE.DoubleSide }));
    const markerMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial());
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 12), markerMesh.material);
    const picked = new THREE.Group();
    const pipe = new THREE.Group();
    pipe.add(wall, inner, markerMesh, stem, picked);
    const guides = new THREE.Group();
    const pickedWorld = new THREE.Group();
    scene.add(pipe, guides, pickedWorld);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = false;
    const labels = new Map<string, Label>();
    const lineMaterials = new Set<LineMaterial>();
    const projected = new THREE.Vector3();
    const draw = () => {
      renderer.render(scene, camera);
      const w = el.clientWidth;
      const h = el.clientHeight;
      for (const label of labels.values()) {
        projected.copy(label.at);
        if (label.space) projected.applyMatrix4(label.space.matrixWorld);
        projected.project(camera);
        const shown = projected.z < 1 && Math.abs(projected.x) < 1.2 && Math.abs(projected.y) < 1.2;
        label.el.style.display = shown ? "" : "none";
        if (shown) label.el.style.transform = `translate(${((projected.x + 1) / 2) * w}px, ${((1 - projected.y) / 2) * h}px) translate(-50%, -50%)`;
      }
    };
    controls.addEventListener("change", draw);

    const resized = new ResizeObserver(() => {
      const { clientWidth: w, clientHeight: h } = el;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      for (const m of lineMaterials) m.resolution.set(w, h);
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
      if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 4 && e.button === 0) handlers.current.onPick(cellAt(e));
      down = null;
    };
    const onLeave = () => handlers.current.onHover(null, 0, 0);
    const canvas = renderer.domElement;
    canvas.addEventListener("pointermove", onMove);
    canvas.addEventListener("pointerdown", onDown);
    canvas.addEventListener("pointerup", onUp);
    canvas.addEventListener("pointerleave", onLeave);

    world.current = { renderer, scene, camera, controls, wall, inner, marker: markerMesh, stem, pipe, guides, picked, pickedWorld, lineMaterials, labels, overlay, draw };
    return () => {
      resized.disconnect();
      canvas.removeEventListener("pointermove", onMove);
      canvas.removeEventListener("pointerdown", onDown);
      canvas.removeEventListener("pointerup", onUp);
      canvas.removeEventListener("pointerleave", onLeave);
      controls.dispose();
      for (const g of [guides, picked, pickedWorld]) clearGroup(g, lineMaterials);
      stem.geometry.dispose();
      for (const m of [wall, inner, markerMesh]) {
        m.geometry.dispose();
        (m.material as THREE.Material).dispose();
      }
      renderer.dispose();
      renderer.forceContextLoss();   // free the GPU context now, not whenever the page is garbage collected
      canvas.remove();
      overlay.remove();
      world.current = null;
    };
  }, []);

  // The blocks, the inner wall, the pin and the ruler, whenever the section, its depth or the colours change
  useEffect(() => {
    const w = world.current;
    if (!w) return;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(surface.positions, 3));
    geometry.setIndex(new THREE.BufferAttribute(surface.indices, 1));
    // A byte a channel, in linear light (the colours are sRGB; three.js converts them as it sets them)
    const linear = new Map<number, [number, number, number]>();
    const colours = new Uint8Array(surface.quads * 12);
    for (let q = 0; q < surface.quads; q++) {
      const code = surface.cellCodes[surface.quadCell[q]!]!;
      let rgb = linear.get(code);
      if (!rgb) {
        const col = new THREE.Color(colourOf(code));
        rgb = [Math.round(col.r * 255), Math.round(col.g * 255), Math.round(col.b * 255)];
        linear.set(code, rgb);
      }
      for (let k = 0; k < 4; k++) colours.set(rgb, q * 12 + k * 3);
    }
    geometry.setAttribute("color", new THREE.BufferAttribute(colours, 3, true));
    geometry.setAttribute("corner", new THREE.BufferAttribute(surface.corners, 2, true));
    geometry.computeVertexNormals();
    w.wall.geometry.dispose();
    w.wall.geometry = geometry;

    // A very large section draws only the loss's face: its round face is a plain cylinder
    const roundR = surface.side === "outside" ? surface.innerRadiusMm : surface.outerRadiusMm;
    const inner = new THREE.CylinderGeometry(roundR, roundR, surface.lengthMm, 96, 1, true);
    inner.rotateZ(Math.PI / 2);   // its axis along x, as the wall's
    w.inner.geometry.dispose();
    w.inner.geometry = inner;
    w.inner.visible = !surface.full;

    // A pin on the thinnest reading: a stem from the face that shows the loss, out past the outside
    // (or in towards the axis, when the loss is drawn in the bore), a head on its end
    w.marker.visible = w.stem.visible = marker !== null;
    if (marker) {
      const R = surface.outerRadiusMm;
      const out = new THREE.Vector3(0, marker[1], marker[2]).normalize();
      const foot = new THREE.Vector3(...marker);
      const head = new THREE.Vector3(marker[0], 0, 0).addScaledVector(out, surface.side === "outside" ? R * 1.35 : surface.innerRadiusMm * 0.45);
      w.marker.position.copy(head);
      w.marker.scale.setScalar(R * (surface.side === "outside" ? 0.06 : 0.03));   // smaller in the bore, where the eye is close
      w.stem.position.copy(foot.clone().add(head).multiplyScalar(0.5));
      w.stem.scale.set(R * 0.012, foot.distanceTo(head), R * 0.012);
      w.stem.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), out);
      (w.marker.material as THREE.MeshBasicMaterial).color.setRGB(...markerColour, THREE.SRGBColorSpace);
    }

    // The ruler: below and in front of the pipe as framed, the section's length with ticks labelled along the scan
    clearGroup(w.guides, w.lineMaterials);
    for (const key of [...w.labels.keys()]) if (key.startsWith("tick")) dropLabel(w, key);
    const R = surface.outerRadiusMm;
    const at = rulerOffset(R);
    const half = surface.lengthMm / 2;
    w.guides.add(line(w, [[-half, at.y, at.z], [half, at.y, at.z]], GUIDE, 2));
    for (let t = 0; t <= TICKS; t++) {
      const x = -half + (t / TICKS) * surface.lengthMm;
      w.guides.add(line(w, [[x, at.y - R * 0.08, at.z], [x, at.y + R * 0.08, at.z]], GUIDE, 1.5));
      putLabel(w, `tick${t}`, new THREE.Vector3(x, at.y - R * 0.28, at.z), null, whole.format(startMm + x + half), "tick");
    }
    w.scene.background = new THREE.Color().setRGB(...background, THREE.SRGBColorSpace);
    w.draw();
  }, [surface, colourOf, background, marker, markerColour, startMm]);

  // The picked cell: outlined, its angle from 0° and its place along, as v1 showed them
  useEffect(() => {
    const w = world.current;
    if (!w) return;
    clearGroup(w.picked, w.lineMaterials);
    clearGroup(w.pickedWorld, w.lineMaterials);
    for (const key of ["angle", "along"]) dropLabel(w, key);
    if (selected !== null && selected < surface.cells) {
      const row = Math.floor(selected / surface.cols);
      const col = selected % surface.cols;
      const R = surface.outerRadiusMm;
      const r = surface.radius[selected]! + (surface.side === "outside" ? 1 : -1) * R * 0.004;   // just off the face that shows the loss
      const x0 = row * surface.spacingMm - surface.lengthMm / 2;
      const x1 = x0 + surface.spacingMm;
      const xm = (x0 + x1) / 2;
      const t0 = (col / surface.cols) * 2 * Math.PI;
      const t1 = ((col + 1) / surface.cols) * 2 * Math.PI;
      const tm = (t0 + t1) / 2;
      const p = (x: number, rad: number, t: number): [number, number, number] => [x, rad * Math.cos(t), rad * Math.sin(t)];
      // the cell's outline
      w.picked.add(line(w, [p(x0, r, t0), p(x0, r, t1), p(x1, r, t1), p(x1, r, t0), p(x0, r, t0)], PICKED, 4));
      // the angle: a 0° reference, a line to the cell, the arc between
      const reach = R * 1.3;
      w.picked.add(line(w, [p(xm, 0, 0), p(xm, reach, 0)], GUIDE, 2));
      w.picked.add(line(w, [p(xm, 0, 0), p(xm, reach, tm)], ANGLE, 3));
      const arc: [number, number, number][] = [];
      for (let k = 0; k <= 48; k++) arc.push(p(xm, reach * 0.9, (k / 48) * tm));
      w.picked.add(line(w, arc, ANGLE, 3));
      putLabel(w, "angle", new THREE.Vector3(...p(xm, reach * 1.1, tm)), w.pipe, `${one.format((t0 * 180) / Math.PI)}°`, "angle");
      // along: a ring round the pipe, dropping to a marker on the ruler
      const ring: [number, number, number][] = [];
      for (let k = 0; k <= 96; k++) ring.push(p(xm, R * 1.05, (k / 96) * 2 * Math.PI));
      w.picked.add(line(w, ring, ALONG, 3));
      const at = rulerOffset(R);
      const toward = new THREE.Vector3(0, at.y, at.z).normalize();
      w.pickedWorld.add(line(w, [[xm, toward.y * R * 1.05, toward.z * R * 1.05], [xm, at.y, at.z]], ALONG, 2));
      const tri = new THREE.Mesh(new THREE.ConeGeometry(R * 0.07, R * 0.14, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(ALONG) }));
      tri.position.set(xm, at.y - R * 0.07, at.z);
      w.pickedWorld.add(tri);
      putLabel(w, "along", new THREE.Vector3(xm, at.y - R * 0.55, at.z), null, `${one.format(startMm + x0 + surface.lengthMm / 2)} mm`, "along");
    }
    w.draw();
  }, [selected, surface, startMm]);

  // The camera frames the section and the ruler under it, facing the side asked for, a little along the
  // pipe; or, from inside, stands in the bore near one end looking along it to the other
  useEffect(() => {
    const w = world.current;
    if (!w) return;
    if (view === "inside") {
      const rIn = surface.innerRadiusMm;
      w.pipe.rotation.x = Math.PI / 2 - faceAngle;   // the thinnest reading's side up, where the eye looks along
      w.pipe.updateMatrixWorld();
      w.camera.position.set(-surface.lengthMm * 0.48, -rIn * 0.25, 0);
      w.camera.near = rIn / 200;
      w.camera.far = surface.lengthMm * 4 + rIn * 40;
      w.camera.updateProjectionMatrix();
      w.controls.target.set(surface.lengthMm * 0.1, rIn * 0.15, 0);
      w.controls.update();
      w.draw();
      return;
    }
    const half = Math.hypot(surface.lengthMm / 2, surface.outerRadiusMm * 1.8);
    const vFov = THREE.MathUtils.degToRad(w.camera.fov);
    const hFov = 2 * Math.atan(Math.tan(vFov / 2) * w.camera.aspect);
    const distance = (half / Math.sin(Math.min(vFov, hFov) / 2)) * 0.68;
    const dir = new THREE.Vector3(0.12, 0.8, 0.58).normalize();   // from above and in front, a little along
    w.pipe.rotation.x = Math.atan2(dir.z, dir.y) - faceAngle;   // the side at faceAngle turned towards the camera
    w.pipe.updateMatrixWorld();
    const target = new THREE.Vector3(0, -surface.outerRadiusMm * 0.4, surface.outerRadiusMm * 0.3);
    w.camera.position.copy(target).addScaledVector(dir, distance);
    w.camera.near = distance / 100;
    w.camera.far = distance * 20;
    w.camera.updateProjectionMatrix();
    w.controls.target.copy(target);
    w.controls.update();
    w.draw();
  }, [fitKey]);   // eslint-disable-line react-hooks/exhaustive-deps

  return <div ref={box} className="absolute inset-0 overflow-hidden cursor-grab active:cursor-grabbing" role="img" aria-label="The pipe's wall in 3D, coloured by thickness band" />;
}

/** Where the ruler runs: below the pipe and towards the camera's side, so the pipe doesn't hide it. */
function rulerOffset(R: number): { y: number; z: number } {
  return { y: -R * 1.25, z: R * 0.95 };
}

/** A line some pixels wide (WebGL's own lines are always one). */
function line(w: World, points: [number, number, number][], colour: string, px: number): Line2 {
  const geometry = new LineGeometry();
  geometry.setPositions(points.flat());
  const material = new LineMaterial({ color: new THREE.Color(colour).getHex(), linewidth: px });
  material.resolution.set(w.renderer.domElement.clientWidth || 1, w.renderer.domElement.clientHeight || 1);
  w.lineMaterials.add(material);
  return new Line2(geometry, material);
}

function clearGroup(group: THREE.Group, lineMaterials: Set<LineMaterial>) {
  for (const child of [...group.children]) {
    group.remove(child);
    const m = child as THREE.Mesh;
    m.geometry?.dispose();
    const material = m.material as THREE.Material | undefined;
    if (material instanceof LineMaterial) lineMaterials.delete(material);
    material?.dispose();
  }
}

const LABEL_STYLE: Record<string, string> = {
  tick: "font:500 10px/1 var(--font-mono);color:var(--muted-foreground)",
  angle: `font:600 12px/1 var(--font-mono);color:${ANGLE};background:var(--surface);padding:2px 4px;border-radius:2px;box-shadow:0 0 0 1px ${ANGLE}`,
  along: `font:600 12px/1 var(--font-mono);color:${ALONG};background:var(--surface);padding:2px 4px;border-radius:2px;box-shadow:0 0 0 1px ${ALONG}`,
};

function putLabel(w: World, key: string, at: THREE.Vector3, space: THREE.Object3D | null, text: string, kind: string) {
  let label = w.labels.get(key);
  if (!label) {
    const el = document.createElement("div");
    el.style.cssText = `position:absolute;left:0;top:0;white-space:nowrap;${LABEL_STYLE[kind] ?? ""}`;
    w.overlay.appendChild(el);
    label = { el, at, space };
    w.labels.set(key, label);
  }
  label.at = at;
  label.space = space;
  label.el.textContent = text;
}

function dropLabel(w: World, key: string) {
  w.labels.get(key)?.el.remove();
  w.labels.delete(key);
}

/**
 * The blocks' material: lit vertex colours, with each face's edges darkened a pixel wide. The edges
 * fade out as faces shrink below a few pixels on screen, so a far or long view isn't a grey mesh.
 */
function edgeMaterial(): THREE.MeshLambertMaterial {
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
        vec2 toEdge = min(vCorner, 1.0 - vCorner) / fw;           // pixels to the face's nearest edges
        float line = 1.0 - clamp(min(toEdge.x, toEdge.y) - 0.5, 0.0, 1.0);
        float big = clamp((1.0 / max(fw.x, fw.y) - 5.0) / 8.0, 0.0, 1.0);   // faces over ~5 px across get edges
        diffuseColor.rgb *= 1.0 - 0.45 * line * big;`,
      );
  };
  return material;
}
