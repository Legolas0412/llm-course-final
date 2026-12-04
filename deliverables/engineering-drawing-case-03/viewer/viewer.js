const model = document.querySelector("#case-model");
const viewLabel = document.querySelector("#view-label");
const viewButtons = [...document.querySelectorAll("[data-view]")];
const viewNames = { front: "主视图", top: "俯视图", left: "侧视图", iso: "轴测图" };
let programmaticCamera = false;

function setView(button) {
  programmaticCamera = true;
  model.cameraOrbit = button.dataset.orbit;
  model.jumpCameraToGoal();
  viewButtons.forEach((item) => item.classList.toggle("active", item === button));
  viewLabel.textContent = viewNames[button.dataset.view];
  setTimeout(() => { programmaticCamera = false; }, 250);
}

viewButtons.forEach((button) => button.addEventListener("click", () => setView(button)));
document.querySelector("#reset-view").addEventListener("click", () => setView(document.querySelector('[data-view="iso"]')));
model.addEventListener("camera-change", () => {
  if (!programmaticCamera) {
    viewButtons.forEach((item) => item.classList.remove("active"));
    viewLabel.textContent = "自由视角";
  }
});

const svg = document.querySelector("#projection-svg");
const projectors = document.querySelector("#projectors");
const pointLayer = document.querySelector("#point-layer");
const status = document.querySelector("#point-status");
const NS = "http://www.w3.org/2000/svg";

const layout = {
  main: { x: 20, y: 30, width: 240, height: 300 },
  side: { x: 430, y: 30, width: 228.32, height: 300 },
  plan: { cx: 140, cy: 520, radius: 126.18, halfWidth: 120 },
};

const initial = {
  A: { xNorm: .70, zNorm: .728, face: "rear_right", color: "#d63e32", frontVisible: false, sideVisible: false },
  B: { xNorm: .13, zNorm: .459, face: "front_left", color: "#198754", frontVisible: true, sideVisible: true },
  C: { xNorm: .93, zNorm: .280, face: "front_right", color: "#f29920", frontVisible: true, sideVisible: false },
};
const points = structuredClone(initial);

function node(tag, attrs = {}) {
  const element = document.createElementNS(NS, tag);
  Object.entries(attrs).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function faceDepth(face, xNorm) {
  const sin72 = Math.sin(72 * Math.PI / 180);
  const cos72 = Math.cos(72 * Math.PI / 180);
  const cos36 = Math.cos(36 * Math.PI / 180);
  const x = (2 * xNorm - 1) * sin72;
  const rearSlope = (1 - cos72) / sin72;
  const frontSlope = (cos36 + cos72) / (sin72 - Math.sin(36 * Math.PI / 180));
  if (face === "rear_right") return -1 + rearSlope * x;
  if (face === "front_left") return -cos72 + frontSlope * (x + sin72);
  return -cos72 + frontSlope * (sin72 - x);
}

function positions(point) {
  const mainX = layout.main.x + point.xNorm * layout.main.width;
  const mainY = layout.main.y + (1 - point.zNorm) * layout.main.height;
  const depth = faceDepth(point.face, point.xNorm);
  const planX = mainX;
  const planY = layout.plan.cy + depth * layout.plan.radius;
  const frontDepth = Math.cos(36 * Math.PI / 180);
  const sideX = layout.side.x + ((depth + 1) / (frontDepth + 1)) * layout.side.width;
  return { mainX, mainY, planX, planY, sideX, sideY: mainY };
}

function render() {
  projectors.replaceChildren();
  pointLayer.replaceChildren();
  Object.entries(points).forEach(([name, point]) => {
    const p = positions(point);
    const projectorPath = node("path", {
      d: `M${p.mainX} ${p.mainY} V${p.planY} M${p.mainX} ${p.mainY} H${p.sideX} M${p.planX} ${p.planY} H${p.sideX} V${p.sideY}`,
      class: "projector",
      stroke: point.color,
    });
    projectors.appendChild(projectorPath);

    const marks = [
      { x: p.mainX, y: p.mainY, label: point.frontVisible ? `${name.toLowerCase()}′` : `(${name.toLowerCase()}′)`, source: true },
      { x: p.planX, y: p.planY, label: name.toLowerCase(), source: false },
      { x: p.sideX, y: p.sideY, label: point.sideVisible ? `${name.toLowerCase()}″` : `(${name.toLowerCase()}″)`, source: false },
    ];
    marks.forEach((mark, index) => {
      const circle = node("circle", {
        cx: mark.x, cy: mark.y, r: mark.source ? 7 : 6,
        fill: point.color,
        class: mark.source ? "point-mark point-source" : "point-mark",
        "data-point": mark.source ? name : "",
      });
      pointLayer.appendChild(circle);
      const label = node("text", {
        x: mark.x + (index === 0 && name === "B" ? -30 : 9),
        y: mark.y - 9,
        fill: point.color,
        class: "point-label",
      });
      label.textContent = mark.label;
      pointLayer.appendChild(label);
    });
  });
}

function svgPoint(event) {
  const point = svg.createSVGPoint();
  point.x = event.clientX;
  point.y = event.clientY;
  return point.matrixTransform(svg.getScreenCTM().inverse());
}

let dragging = null;
svg.addEventListener("pointerdown", (event) => {
  const target = event.target.closest(".point-source");
  if (!target) return;
  dragging = target.dataset.point;
  svg.setPointerCapture(event.pointerId);
  status.textContent = `正在拖动 ${dragging}：另外两个投影同步更新`;
});

svg.addEventListener("pointermove", (event) => {
  if (!dragging) return;
  const cursor = svgPoint(event);
  const point = points[dragging];
  let xNorm = (cursor.x - layout.main.x) / layout.main.width;
  const leftFaceMax = (1 - Math.sin(36 * Math.PI / 180) / Math.sin(72 * Math.PI / 180)) / 2;
  const rightFaceMin = 1 - leftFaceMax;
  if (point.face === "front_left") xNorm = Math.min(leftFaceMax, Math.max(0, xNorm));
  else if (point.face === "front_right") xNorm = Math.min(1, Math.max(rightFaceMin, xNorm));
  else xNorm = Math.min(1, Math.max(.5, xNorm));
  const zNorm = Math.min(.96, Math.max(.04, 1 - (cursor.y - layout.main.y) / layout.main.height));
  point.xNorm = xNorm;
  point.zNorm = zNorm;
  render();
});

function finishDrag(event) {
  if (!dragging) return;
  status.textContent = `${dragging} 已更新；可继续拖动任意主视投影点`;
  dragging = null;
  if (svg.hasPointerCapture(event.pointerId)) svg.releasePointerCapture(event.pointerId);
}
svg.addEventListener("pointerup", finishDrag);
svg.addEventListener("pointercancel", finishDrag);

document.querySelector("#reset-points").addEventListener("click", () => {
  Object.entries(initial).forEach(([name, value]) => Object.assign(points[name], value));
  status.textContent = "已恢复题目给定位置";
  render();
});

render();
