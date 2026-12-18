import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import { JSDOM } from "jsdom";

const dom = new JSDOM("<!doctype html><html><body></body></html>", { url: "http://localhost:5173" });
Object.defineProperties(globalThis, {
  window: { value: dom.window, configurable: true },
  document: { value: dom.window.document, configurable: true },
  navigator: { value: dom.window.navigator, configurable: true },
});
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
window.scrollTo = () => {};
const { createElement: h, act } = await import("react");
const { createRoot } = await import("react-dom/client");
const { MemoryRouter, useLocation } = await import("react-router-dom");
const { default: App } = await import("../src/App.tsx");
const { fetchHistories, fetchHistoryDetail } = await import("../src/api/historyApi.ts");

const originalFetch = globalThis.fetch;
let root;

// 日付はどのタイムゾーンでも 2026/12/17 になる正午(UTC)にする
const histories = [
  { history_id: 5, nth_back: 1, score: 3, attempt: 4, percentage: 75, created_at: "2026-12-17T12:00:00+00:00" },
  { history_id: 2, nth_back: 2, score: 1, attempt: 2, percentage: 50, created_at: "2026-12-16T12:00:00+00:00" },
];
const detail = {
  history_id: 5, score: 1, attempt: 3, percentage: 33.33, created_at: "2026-12-17T12:00:00+00:00",
  words: [
    { word: "cat", is_correct: true, recent: [false, true, true, false, true] },
    { word: "dog", is_correct: false, recent: [false] },
    { word: "bird", is_correct: false, recent: [] },
  ],
};

function Location() {
  const { pathname } = useLocation();
  return h("output", { id: "test-path" }, pathname);
}
function mockApi(respond) {
  const calls = [];
  globalThis.fetch = async (url, options = {}) => {
    calls.push({ url, method: options.method ?? "GET", credentials: options.credentials });
    return respond(url);
  };
  return calls;
}
async function mount(path) {
  document.body.innerHTML = '<div id="root"></div>';
  root = createRoot(document.getElementById("root"));
  await act(async () => root.render(h(MemoryRouter, { initialEntries: [path] }, h(App), h(Location))));
}
function currentPath() { return document.getElementById("test-path").textContent; }
function text() { return document.body.textContent; }
function link(label) {
  const found = [...document.querySelectorAll("a")].find((a) => a.textContent.trim() === label);
  assert(found, "Link exists: " + label);
  return found;
}
async function click(element) { await act(async () => element.click()); }

afterEach(async () => {
  if (root) await act(async () => root.unmount());
  root = undefined;
  globalThis.fetch = originalFetch;
  document.body.innerHTML = "";
});

test("home 挑戦履歴 opens the history list with session credentials", async () => {
  const calls = mockApi(() => Response.json(histories));
  await mount("/");
  await click(link("挑戦履歴"));
  assert.equal(currentPath(), "/history");
  assert.deepEqual(calls, [{ url: "/api/history", method: "GET", credentials: "include" }]);
  assert.equal(document.querySelector("h1").textContent, "挑戦履歴");
  const rows = [...document.querySelectorAll(".history-row")];
  assert.equal(rows.length, 2);
  const first = [...rows[0].querySelector(".history-summary").children].map((cell) => cell.textContent);
  assert.deepEqual(first.slice(0, 3), ["1回前", "3 / 4点", "75%"]);
  assert(first[3].includes("2026/12/17"));
  assert(rows[1].textContent.startsWith("2回前"));
  const detailLink = rows[0].querySelector("a");
  assert.equal(detailLink.textContent, "詳細");
  assert.equal(detailLink.getAttribute("href"), "/history/5");
});

test("history list has a home button", async () => {
  mockApi(() => Response.json(histories));
  await mount("/history");
  await click(link("⌂ ホームへ"));
  assert.equal(currentPath(), "/");
});

test("empty history shows the no-history message", async () => {
  mockApi(() => Response.json([]));
  await mount("/history");
  assert(text().includes("挑戦した履歴が存在しません"));
  assert.equal(document.querySelector(".history-row"), null);
});

test("detail shows every word result and up to the latest 5 marks, omitting empty ones", async () => {
  const calls = mockApi((url) => Response.json(url === "/api/history" ? histories : detail));
  await mount("/history");
  await click(document.querySelector('a[href="/history/5"]'));
  assert.equal(currentPath(), "/history/5");
  assert.deepEqual(calls.at(-1), { url: "/api/history/5", method: "GET", credentials: "include" });
  const rows = [...document.querySelectorAll(".history-word")];
  assert.deepEqual(rows.map((row) => row.querySelector(".history-word-text").textContent), ["cat", "dog", "bird"]);
  assert.deepEqual(rows.map((row) => row.querySelector(".history-mark").textContent), ["〇", "✕", "✕"]);
  assert.equal(rows[0].querySelector(".history-recent").textContent, "✕〇〇✕〇");
  assert.equal(rows[1].querySelector(".history-recent").textContent, "✕");
  assert.equal(rows[2].querySelector(".history-recent"), null);
  assert(text().includes("1 / 3点"));
  assert(text().includes("33.33%"));
});

test("detail nav places 履歴画面へ and ホームへ side by side, both navigating", async () => {
  mockApi((url) => Response.json(url === "/api/history" ? histories : detail));
  await mount("/history/5");
  const navLinks = [...document.querySelector(".history-detail-nav").querySelectorAll("a")].map((a) => a.textContent.trim());
  assert.deepEqual(navLinks, ["← 履歴画面へ", "⌂ ホームへ"]);
  await click(link("← 履歴画面へ"));
  assert.equal(currentPath(), "/history");
  assert.equal(document.querySelectorAll(".history-row").length, 2);
  await click(document.querySelector('a[href="/history/5"]'));
  await click(link("⌂ ホームへ"));
  assert.equal(currentPath(), "/");
});

test("detail for another user's or missing history shows the 404 message without retry", async () => {
  mockApi(() => Response.json({ detail: "履歴が存在しません" }, { status: 404 }));
  await mount("/history/999");
  assert.equal(document.querySelector('[role="alert"]').textContent, "履歴が存在しません");
  assert.equal([...document.querySelectorAll("button")].find((b) => b.textContent === "再試行"), undefined);
});

test("invalid history id in the URL does not call the API", async () => {
  mockApi(() => assert.fail("Invalid id must not be requested"));
  await mount("/history/abc");
  assert.equal(document.querySelector('[role="alert"]').textContent, "履歴が存在しません");
});

for (const status of [401, 403]) {
  for (const path of ["/history", "/history/5"]) {
    test(path + " " + status + " navigates home with the API message", async () => {
      mockApi(() => Response.json({ detail: "ログインしてください" }, { status }));
      await mount(path);
      assert.equal(currentPath(), "/");
      assert.equal(document.querySelector('[role="alert"]').textContent, "ログインしてください");
    });
  }
}

test("server error shows an error and retry reloads the list", async () => {
  let fail = true;
  mockApi(() => fail ? new Response("error", { status: 500 }) : Response.json(histories));
  await mount("/history");
  assert(document.querySelector('[role="alert"]').textContent.includes("HTTP 500"));
  fail = false;
  await click([...document.querySelectorAll("button")].find((b) => b.textContent === "再試行"));
  assert.equal(document.querySelector('[role="alert"]'), null);
  assert.equal(document.querySelectorAll(".history-row").length, 2);
});

test("API rejects unexpected response shapes", async () => {
  globalThis.fetch = async () => Response.json([{ history_id: 1 }]);
  await assert.rejects(fetchHistories(), /予期しないレスポンス/);
  globalThis.fetch = async () => Response.json({ ...detail, words: [{ word: "cat", is_correct: true, recent: ["〇"] }] });
  await assert.rejects(fetchHistoryDetail(5), /予期しないレスポンス/);
});

test("API network failure becomes a connection error", async () => {
  globalThis.fetch = async () => { throw new TypeError("Failed to fetch"); };
  await assert.rejects(fetchHistories(), /接続できませんでした/);
});
