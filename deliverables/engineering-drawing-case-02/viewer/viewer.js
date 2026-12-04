const modelViewer = document.querySelector("#case-model");
const statusText = document.querySelector("#view-status");
const loadingIndicator = document.querySelector(".loading");
const viewButtons = [...document.querySelectorAll("[data-view]")];
const resetButton = document.querySelector("#reset-view");

const names = { front:"主视图", top:"俯视图", left:"左视图", iso:"轴测图" };

function setView(button) {
  viewButtons.forEach((candidate) => {
    const active = candidate === button;
    candidate.classList.toggle("active", active);
    candidate.setAttribute("aria-pressed", String(active));
  });
  modelViewer.fieldOfView = "30deg";
  modelViewer.cameraOrbit = button.dataset.orbit;
  statusText.textContent = names[button.dataset.view];
}

viewButtons.forEach((button) => {
  button.setAttribute("aria-pressed", String(button.classList.contains("active")));
  button.addEventListener("click", () => setView(button));
});

resetButton.addEventListener("click", () => setView(viewButtons.find((button) => button.dataset.view === "iso")));

modelViewer.addEventListener("camera-change", (event) => {
  if (event.detail?.source === "user-interaction") {
    viewButtons.forEach((button) => {
      button.classList.remove("active");
      button.setAttribute("aria-pressed", "false");
    });
    statusText.textContent = "自由视角";
  }
});

modelViewer.addEventListener("load", () => { loadingIndicator.hidden = true; });
modelViewer.addEventListener("error", () => { statusText.textContent = "模型加载失败"; });
if (modelViewer.loaded) loadingIndicator.hidden = true;
