ObjC.import("AppKit");

function run(argv) {
  const mode = argv[0];
  const screen = $.NSScreen.screens.objectAtIndex(0);
  const vf = screen.visibleFrame, f = screen.frame;
  // Cocoa frames start bottom-left, Accessibility positions start top-left of the primary display.
  const x = vf.origin.x, y = f.size.height - (vf.origin.y + vf.size.height), w = vf.size.width, h = vf.size.height;
  const se = Application("System Events");

  function place(app, proc, px, pw) {
    Application(app).activate();
    const p = se.processes.byName(proc);
    const win = p.windows[0];
    win.position = [px, y];
    win.size = [pw, h];
    // Some apps clamp to a minimum size on the first try, so set the size again after the move.
    win.size = [pw, h];
    return win;
  }

  if (mode === "split") {
    const half = Math.floor(w / 2);
    place("Zen", "zen", x + half, w - half);
    place("Herdr", "Herdr", x, half);
  } else if (mode === "full") {
    place("Herdr", "Herdr", x, w);
  } else {
    throw new Error("usage: window_layout.js split|full");
  }
}
