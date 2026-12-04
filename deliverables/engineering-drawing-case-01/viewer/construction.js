const slider = document.querySelector("#point-position");
const sliderValue = document.querySelector("#point-value");
const statusText = document.querySelector("#point-status");
const recordButton = document.querySelector("#record-point");
const clearButton = document.querySelector("#clear-points");
const curveButtons = [...document.querySelectorAll("[data-curve]")];
const diagram = document.querySelector("#construction-diagram");

const lines = {
  aToTurn: document.querySelector("#a-to-turn"),
  turnToSide: document.querySelector("#turn-to-side"),
  sideToFront: document.querySelector("#side-to-front"),
  aToFront: document.querySelector("#a-to-front"),
};

const points = {
  a: document.querySelector("#point-a"),
  aHit: document.querySelector("#point-a-hit"),
  turn: document.querySelector("#point-turn"),
  side: document.querySelector("#point-side"),
  front: document.querySelector("#point-front"),
  mirror: document.querySelector("#point-front-mirror"),
};

const labels = {
  a: document.querySelector("#label-a"),
  turn: document.querySelector("#label-turn"),
  side: document.querySelector("#label-side"),
  front: document.querySelector("#label-front"),
  mirror: document.querySelector("#label-front-mirror"),
};

const savedPointsLayer = document.querySelector("#saved-points");
const savedCurveLayer = document.querySelector("#saved-curve");
const svgNamespace = "http://www.w3.org/2000/svg";
const topCenter = { x: 285, y: 592 };
const sideCenter = { x: 760, y: 250 };
const frontCenterX = 285;
const turnOffset = 150;

const curveDefinitions = {
  "outer-top": { topRadius: 85, sideRadius: 125, half: -1, hidden: false, name: "第一条上部粗实线" },
  "inner-top": { topRadius: 50, sideRadius: 80, half: -1, hidden: true, name: "第二条上部细虚线" },
  "inner-bottom": { topRadius: 50, sideRadius: 80, half: 1, hidden: true, name: "第三条下部细虚线" },
  "outer-bottom": { topRadius: 85, sideRadius: 125, half: 1, hidden: false, name: "第四条下部粗实线" },
};

let activeCurve = "outer-top";
let savedSamples = [];
let draggingPointA = false;

function setLine(line, x1, y1, x2, y2) {
  line.setAttribute("x1", x1.toFixed(2));
  line.setAttribute("y1", y1.toFixed(2));
  line.setAttribute("x2", x2.toFixed(2));
  line.setAttribute("y2", y2.toFixed(2));
}

function setPoint(point, x, y) {
  point.setAttribute("cx", x.toFixed(2));
  point.setAttribute("cy", y.toFixed(2));
}

function setLabel(label, x, y) {
  label.setAttribute("x", x.toFixed(2));
  label.setAttribute("y", y.toFixed(2));
}

function calculateSample(angleDegrees) {
  const definition = curveDefinitions[activeCurve];
  const clampedAngle = Math.max(10, Math.min(85, angleDegrees));
  const angle = clampedAngle * Math.PI / 180;
  const pointA = {
    x: topCenter.x + definition.topRadius * Math.cos(angle),
    y: topCenter.y - definition.topRadius * Math.sin(angle),
  };
  const pointTurn = { x: pointA.y + turnOffset, y: pointA.y };
  const sideDx = pointTurn.x - sideCenter.x;
  const sideDy = Math.sqrt(Math.max(0, definition.sideRadius ** 2 - sideDx ** 2));
  const pointSide = {
    x: pointTurn.x,
    y: sideCenter.y + definition.half * sideDy,
  };
  const pointFront = { x: pointA.x, y: pointSide.y };
  const pointMirror = { x: 2 * frontCenterX - pointA.x, y: pointSide.y };
  return { angle: clampedAngle, pointA, pointTurn, pointSide, pointFront, pointMirror };
}

function updateDiagram(angleDegrees, announce = true) {
  const sample = calculateSample(angleDegrees);
  const { pointA, pointTurn, pointSide, pointFront, pointMirror } = sample;

  setLine(lines.aToTurn, pointA.x, pointA.y, pointTurn.x, pointTurn.y);
  setLine(lines.turnToSide, pointTurn.x, pointTurn.y, pointSide.x, pointSide.y);
  setLine(lines.sideToFront, pointSide.x, pointSide.y, pointFront.x, pointFront.y);
  setLine(lines.aToFront, pointA.x, pointA.y, pointFront.x, pointFront.y);

  setPoint(points.a, pointA.x, pointA.y);
  setPoint(points.aHit, pointA.x, pointA.y);
  setPoint(points.turn, pointTurn.x, pointTurn.y);
  setPoint(points.side, pointSide.x, pointSide.y);
  setPoint(points.front, pointFront.x, pointFront.y);
  setPoint(points.mirror, pointMirror.x, pointMirror.y);

  setLabel(labels.a, pointA.x + 14, pointA.y - 10);
  setLabel(labels.turn, pointTurn.x + 12, pointTurn.y + 24);
  setLabel(labels.side, pointSide.x + 14, pointSide.y - 10);
  setLabel(labels.front, pointFront.x + 14, pointFront.y - 10);
  setLabel(labels.mirror, pointMirror.x - 74, pointMirror.y - 10);

  sliderValue.value = `${Math.round(sample.angle)}°`;
  if (announce) {
    statusText.textContent = `当前取点角度 ${Math.round(sample.angle)}°；A″、A′及投影线已同步更新。已保留 ${savedSamples.length} 组对称点。`;
  }
  return sample;
}

function createCircle(x, y, radius = 5) {
  const circle = document.createElementNS(svgNamespace, "circle");
  circle.setAttribute("cx", x.toFixed(2));
  circle.setAttribute("cy", y.toFixed(2));
  circle.setAttribute("r", String(radius));
  return circle;
}

function createPath(d, hidden) {
  const path = document.createElementNS(svgNamespace, "path");
  path.setAttribute("d", d);
  if (hidden) path.classList.add("hidden-curve");
  return path;
}

function renderSavedSamples() {
  savedPointsLayer.replaceChildren();
  savedCurveLayer.replaceChildren();

  savedSamples.forEach((sample) => {
    savedPointsLayer.append(
      createCircle(sample.pointFront.x, sample.pointFront.y),
      createCircle(sample.pointMirror.x, sample.pointMirror.y),
    );
  });

  if (savedSamples.length > 1) {
    const orderedRight = [...savedSamples].sort((a, b) => a.pointFront.x - b.pointFront.x);
    const orderedLeft = [...savedSamples].sort((a, b) => a.pointMirror.x - b.pointMirror.x);
    const allPoints = [
      ...orderedLeft.map((sample) => sample.pointMirror),
      ...orderedRight.map((sample) => sample.pointFront),
    ];
    const d = allPoints.map((point, index) => `${index === 0 ? "M" : "L"}${point.x.toFixed(2)} ${point.y.toFixed(2)}`).join(" ");
    savedCurveLayer.append(createPath(d, curveDefinitions[activeCurve].hidden));
  }

  updateDiagram(Number(slider.value), false);
  statusText.textContent = `${curveDefinitions[activeCurve].name}；已保留 ${savedSamples.length} 组对称点。`;
}

function recordCurrentPoint() {
  const angle = Number(slider.value);
  if (savedSamples.some((sample) => Math.abs(sample.angle - angle) < 0.5)) return;
  savedSamples.push(calculateSample(angle));
  renderSavedSamples();
}

slider.addEventListener("input", () => {
  updateDiagram(Number(slider.value));
});

recordButton.addEventListener("click", recordCurrentPoint);

clearButton.addEventListener("click", () => {
  savedSamples = [];
  renderSavedSamples();
  statusText.textContent = "已清空保留点；可继续拖动红色 A 点或滑块观察任意位置。";
});

function eventToSvgPoint(event) {
  const svgPoint = diagram.createSVGPoint();
  svgPoint.x = event.clientX;
  svgPoint.y = event.clientY;
  return svgPoint.matrixTransform(diagram.getScreenCTM().inverse());
}

function updateFromPointer(event) {
  const pointer = eventToSvgPoint(event);
  const dx = pointer.x - topCenter.x;
  const dy = topCenter.y - pointer.y;
  const angle = Math.atan2(dy, dx) * 180 / Math.PI;
  const clampedAngle = Math.max(10, Math.min(85, angle));
  slider.value = String(Math.round(clampedAngle));
  updateDiagram(clampedAngle);
}

function beginDrag(event) {
  draggingPointA = true;
  diagram.setPointerCapture(event.pointerId);
  points.a.classList.add("dragging");
  points.aHit.classList.add("dragging");
  updateFromPointer(event);
  event.preventDefault();
}

function endDrag(event) {
  if (!draggingPointA) return;
  draggingPointA = false;
  if (diagram.hasPointerCapture(event.pointerId)) diagram.releasePointerCapture(event.pointerId);
  points.a.classList.remove("dragging");
  points.aHit.classList.remove("dragging");
}

[points.a, points.aHit].forEach((handle) => handle.addEventListener("pointerdown", beginDrag));
diagram.addEventListener("pointermove", (event) => {
  if (draggingPointA) updateFromPointer(event);
});
diagram.addEventListener("pointerup", endDrag);
diagram.addEventListener("pointercancel", endDrag);

curveButtons.forEach((button) => {
  button.addEventListener("click", () => {
    activeCurve = button.dataset.curve;
    curveButtons.forEach((candidate) => {
      const active = candidate === button;
      candidate.classList.toggle("active", active);
      candidate.setAttribute("aria-pressed", String(active));
    });
    savedSamples = [];
    slider.value = "45";
    renderSavedSamples();
    statusText.textContent = `已切换到${curveDefinitions[activeCurve].name}；可拖动红色 A 点重新取点。`;
  });
});

updateDiagram(Number(slider.value));
