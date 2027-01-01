// Opens a filled scorecard without a browser and uses it like a person would.
// Usage: npm install jsdom, then: node tests/scorecard.test.mjs scorecard.html
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const { JSDOM } = createRequire(process.cwd() + "/")("jsdom");
const html = readFileSync(process.argv[2], "utf8");
const open = (options = {}) => new JSDOM(html, { runScripts: "dangerously", url: "https://example.test/", ...options }).window;
const click = (w, el) => { el.checked = !el.checked; el.dispatchEvent(new w.Event("change", { bubbles: true })); };

let w = open(), d = w.document;
const data = JSON.parse(d.getElementById("data").textContent);
const main = Object.values(data.areas).flat();
assert.equal(d.querySelectorAll(".area").length, 6, "six areas");
assert.equal(d.getElementById("title").textContent, `My goals for ${data.year}`);
const text = d.querySelector("main").textContent;
for (const g of [...main, ...(data.lists ?? []).flatMap((l) => l.parts), ...(data.trips ?? [])]) {
  const goal = g.goal ?? g;
  assert.equal(text.split(goal).length - 1, 1, `once on the page: ${goal}`);
}
assert.match(d.getElementById("sum").textContent, new RegExp(`of ${main.length} goals done`));
const done = () => Number(d.getElementById("sum").textContent.match(/^\d+/)[0]);
const before = done(), box = d.querySelector(".area label.goal:not(.done) input");
click(w, box);
assert.equal(done(), before + 1, "a tick counts");
if (data.numbers?.length) {
  const n = data.numbers[0], input = d.querySelector(".num input");
  input.value = String((n.start + n.target) / 2);
  input.dispatchEvent(new w.Event("input"));
  assert.match(d.querySelector(".num .soft").textContent, /50% of the way/);
}
d.getElementById("copy").click();
const copied = d.getElementById("out").value;
assert.match(copied, /\[x\]/);
for (const g of main) assert.ok(copied.includes(g.goal ?? g), "in the copied text: " + (g.goal ?? g));
assert.equal(d.querySelectorAll("main script, main b, header b").length, 0, "goal text is never run as code");

// The same page where the browser refuses to store anything.
w = open({ beforeParse(win) { Object.defineProperty(win, "localStorage", { get() { throw new Error("no"); } }); } });
d = w.document;
click(w, d.querySelector(".area label.goal:not(.done) input"));
assert.equal(done(), before + 1, "ticks work without storage");
assert.match(d.getElementById("note").textContent, /aren't kept/);

// The page remembers a change, until a newer page says something else about that goal.
const page = (goals) => html.replace(/(<script id="data" type="application\/json">)[\s\S]*?(<\/script>)/, (_, a, z) => a + JSON.stringify(goals) + z);
const goals = (done, now) => ({ year: 2027, made_on: "2027-01-03", resolution: "x", checkins: [], areas: { Work: [{ goal: "A", done }, { goal: "B" }], Health: [], Personal: [], Travel: [], Wealth: [], Relationship: [] },
  numbers: [{ goal: "Savings", area: "Wealth", start: 0, target: 2400, months: { Jan: now } }] });
const visit = (text, store) => new JSDOM(text, { runScripts: "dangerously", url: "https://example.test/", beforeParse(win) { for (const [k, v] of Object.entries(store)) win.localStorage.setItem(k, v); } }).window;
const state = (win) => [...win.document.querySelectorAll(".area input")].map((x) => x.checked).concat(win.document.querySelector(".num input").value);
w = visit(page(goals(false, 200)), {});
click(w, w.document.querySelectorAll(".area input")[1]);
const typed = w.document.querySelector(".num input");
typed.value = "650";
typed.dispatchEvent(new w.Event("input"));
const store = Object.fromEntries(Object.keys(w.localStorage).map((k) => [k, w.localStorage.getItem(k)]));
assert.deepEqual(state(visit(page(goals(false, 200)), store)), [false, true, "650"], "the same page remembers");
assert.deepEqual(state(visit(page(goals(true, 1300)), store)), [true, true, "1300"], "a newer page wins where it says something new");
console.log("scorecard ok");
