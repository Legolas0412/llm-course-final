const modelViewer = document.querySelector("#case-model");
const statusText = document.querySelector("#view-status");
const loadingIndicator = document.querySelector(".loading");
const viewButtons = [...document.querySelectorAll("[data-view]")];
const resetButton = document.querySelector("#reset-view");

const viewNames = {
  front: "正视图",
  top: "俯视图",
  right: "侧视图",
  iso: "轴测视图",
};

function setActiveView(button) {
  viewButtons.forEach((candidate) => {
    const active = candidate === button;
    candidate.classList.toggle("active", active);
    candidate.setAttribute("aria-pressed", String(active));
  });

  modelViewer.cameraTarget = "0m 0m 0m";
  modelViewer.fieldOfView = "30deg";
  modelViewer.cameraOrbit = button.dataset.orbit;
  statusText.textContent = viewNames[button.dataset.view];
}

viewButtons.forEach((button) => {
  button.setAttribute("aria-pressed", String(button.classList.contains("active")));
  button.addEventListener("click", () => setActiveView(button));
});

resetButton.addEventListener("click", () => {
  const isoButton = viewButtons.find((button) => button.dataset.view === "iso");
  setActiveView(isoButton);
});

modelViewer.addEventListener("camera-change", (event) => {
  if (event.detail?.source === "user-interaction") {
    viewButtons.forEach((button) => {
      button.classList.remove("active");
      button.setAttribute("aria-pressed", "false");
    });
    statusText.textContent = "自由视角";
  }
});

modelViewer.addEventListener("error", () => {
  statusText.textContent = "模型加载失败";
});

modelViewer.addEventListener("load", () => {
  loadingIndicator.hidden = true;
});

if (modelViewer.loaded) {
  loadingIndicator.hidden = true;
}
