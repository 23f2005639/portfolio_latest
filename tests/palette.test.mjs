// The custom-palette guard lives in index.html (it must run before first paint), so the test loads it from there.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1].split("// applies a saved")[0];
// in a browser `window` is the global object; globalThis plays that part here
const { contrast, readableText } = new Function("window", `${script}; return window;`)(globalThis);

test("unreadable colours are pushed until they pass", () => {
  for (const [fg, bg, min] of [["#eeeeee", "#ffffff", 7], ["#101010", "#000000", 7], ["#ffffff", "#ffffff", 2.5], ["#ff5722", "#efe8dd", 7]]) {
    const out = readableText(fg, bg, min);
    assert.ok(contrast(out, bg) >= min, `${fg} on ${bg} gave ${out}`);
    assert.match(out, /^#[0-9a-f]{6}$/);
  }
});

test("an unreachable target gets the better of black and white", () => {
  // black on mid-grey is only 5.3:1, white 3.9:1
  assert.equal(readableText("#777777", "#808080", 7), "#000000");
});

test("readable colours are left alone", () => {
  assert.equal(readableText("#303841", "#efe8dd", 7), "#303841"); // Paper's own text
  assert.equal(readableText("#ff5722", "#efe8dd", 2.5), "#ff5722"); // Paper's own accent
});
