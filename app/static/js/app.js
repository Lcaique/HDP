(() => {
  const sidebar = document.getElementById("sidebar");
  const openButton = document.getElementById("menu-button");
  const scrim = document.getElementById("menu-scrim");
  const close = () => {
    sidebar?.classList.remove("open");
    scrim?.classList.remove("show");
  };
  openButton?.addEventListener("click", () => {
    sidebar?.classList.add("open");
    scrim?.classList.add("show");
  });
  scrim?.addEventListener("click", close);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") close();
  });
  document.getElementById("print-summary")?.addEventListener("click", () => window.print());
})();
