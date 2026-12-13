// Each option is an independent, linkable, precomputed comparison.
const menu = document.querySelector("#view");
const panels = [...document.querySelectorAll(".panel")];
function selectView() {
  const key = new URL(location.href).searchParams.get("view");
  const active = panels.find(p => p.id === key) || panels[0];
  menu.value = active.id;
  document.querySelector("#comparison").textContent = active.dataset.heading;
  for (const panel of panels) panel.hidden = panel !== active;
  document.querySelector("#status").textContent = menu.selectedOptions[0].text + " · " + active.dataset.summary;
}
menu.addEventListener("change", () => {
  const url = new URL(location.href);
  url.searchParams.set("view", menu.value);
  history.pushState(null, "", url);
  selectView();
});
window.addEventListener("popstate", selectView);
selectView();

// Give the first and last conditions predictable keyboard shortcuts across platforms.
menu.addEventListener("keydown", event => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (event.key !== "Home" && event.key !== "End") return;
  event.preventDefault();
  const index = event.key === "Home" ? 0 : menu.options.length - 1;
  if (menu.selectedIndex === index) return;
  menu.selectedIndex = index;
  menu.dispatchEvent(new Event("change", { bubbles: true }));
});
