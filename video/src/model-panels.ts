export type ModelPanelMode = "single" | "inset" | "split" | "triple";

export const modelViewportHeight = (height: number, heightScale: number, comparison: boolean) =>
  Math.round(height * heightScale * (comparison ? .43 : .66));

export function modelPanels(width: number, height: number, mode: ModelPanelMode) {
  const box = (x: number, y: number, w: number, h: number, border: boolean) => ({
    x: Math.round(width * x), y: Math.round(height * y),
    width: Math.round(width * w), height: Math.round(height * h), border,
  });
  if (mode === "triple") return [.04, .3525, .665].map(x => box(x, .035, .295, .93, true));
  if (mode === "split") return [.04, .51].map(x => box(x, .04, .45, .92, true));
  if (mode === "inset") return [box(0, 0, .66, 1, false), box(.661, .115, .299, .77, true)];
  return [box(0, 0, 1, 1, false)];
}

export function panelAspect(panel: ReturnType<typeof modelPanels>[number]) {
  const inset = panel.border ? 4 : 0;
  return (panel.width - inset) / (panel.height - inset);
}
