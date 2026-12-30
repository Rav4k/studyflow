import { readFileSync } from "node:fs";

const css = readFileSync(new URL("../src/styles/tokens.css", import.meta.url), "utf8");
const tokens = Object.fromEntries(
  [...css.matchAll(/--([\w-]+): #([\da-f]{6});/g)].map((m) => [m[1], m[2]]),
);
function luminance(name) {
  const values = tokens[name]
    .match(/../g)
    .map((h) => parseInt(h, 16) / 255)
    .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return values.reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
}
const pairs = {
  surface: ["text", "muted", "primary", "danger", "info"],
  primary: ["surface", "caption", "peach", "lime"],
  "primary-hover": ["surface"],
  background: ["text", "muted"],
  soft: ["primary", "muted"],
  "success-bg": ["success"],
  "warning-bg": ["warning"],
  "danger-bg": ["danger"],
  "info-bg": ["info"],
};
for (const [bg, colors] of Object.entries(pairs)) {
  for (const fg of colors) {
    const a = luminance(bg),
      b = luminance(fg);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    console.log(fg, bg, ratio.toFixed(2), ratio >= 4.5 ? "AA" : "FAIL");
    if (ratio < 4.5) process.exitCode = 1;
  }
}
