const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

function popup(fetch, savedState = {}) {
  const elements = new Map();
  const element = () => ({ value: "", textContent: "", dataset: {}, children: [], listeners: {},
    addEventListener(type, fn) { this.listeners[type] = fn; },
    setAttribute() {}, replaceChildren() { this.children = []; },
    append(child) { this.children.push(child); }, click() {}, remove() {} });
  const get = (id) => {
    if (!elements.has(id)) elements.set(id, element());
    return elements.get(id);
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../popup.js"), "utf8"), {
    document: { querySelector: get, createElement: element, body: { appendChild() {} } }, fetch, AbortSignal, URL,
    setTimeout: fn => fn(),
    FormData: class { constructor() { this.values = {}; } append(key, value) { this.values[key] = value; } get(key) { return this.values[key]; } },
    chrome: { runtime: { sendMessage: async () => ({ ok: true, modelLoaded: true, nerEnabled: true }) },
      storage: { session: { get: async () => savedState, set: async values => Object.assign(savedState, values) } } }
  });
  return get;
}

for (const status of ["ok", "fallback", "disabled", "not_used"]) {
  test(`diagnostic local : ${status}, Unicode et texte affiché sans HTML`, async () => {
    const text = "🔒 <script>";
    const get = popup(async (url, options) => {
      assert.equal(url, "http://127.0.0.1:8000/api/context/inspect");
      assert.equal(JSON.parse(options.body).text, text);
      assert.equal(options.credentials, "omit");
      assert.equal(options.redirect, "error");
      return { ok: true, json: async () => ({ status, entities: status === "not_used" ? [] : [
        { type: "AUTRE", source: "NER", start: 2, end: 10, action: "MASK" }] }) };
    });
    get("#diagnostic-text").value = text;
    await get("#inspect-context").listeners.click();
    assert.equal(get("#inspect-context").disabled, false);
    if (status !== "not_used") {
      assert.equal(get("#diagnostic-results").children[0].textContent, "<script> · AUTRE · NER · MASK");
    }
    assert.match(get("#diagnostic-status").textContent, {
      ok: /Décisions du modèle/, fallback: /Repli technique/, disabled: /désactivé/, not_used: /Aucune entité/
    }[status]);
  });
}

test("diagnostic : un texte modifié pendant la requête exige une nouvelle analyse", async () => {
  let get;
  get = popup(async () => {
    get("#diagnostic-text").value = "autre texte";
    return { ok: true, json: async () => ({ status: "ok", entities: [] }) };
  });
  get("#diagnostic-text").value = "texte initial";
  await get("#inspect-context").listeners.click();
  assert.match(get("#diagnostic-status").textContent, /texte a changé/);
  assert.equal(get("#diagnostic-results").children.length, 0);
});

test("un document crée une session locale puis peut être réhydraté", async () => {
  const token = "a".repeat(43);
  const saved = {};
  const calls = [];
  const get = popup(async (url, options) => {
    calls.push({ url, body: options.body });
    return { ok: true, blob: async () => new Blob(["test"]), headers: { get(name) {
      return { "X-Anonymis-Session-Id": token, "X-Anonymis-Marker-Prefix": "1234567890abcdef",
        "X-Anonymis-Expires-In": "1800", "X-Anonymis-Entity-Count": "2", "X-Anonymis-Warnings": "[]" }[name] || null;
    } } };
  }, saved);
  await new Promise(setImmediate);
  get("#file-input").files = [{ name: "test.docx", size: 100 }];
  get("#file-input").listeners.change();
  await get("#anonymize-file").listeners.click();
  assert.equal(saved["anonymis.documentSessions"][0].sessionId, token);
  assert.equal(get("#document-session").value, token);
  assert.equal(get("#rehydrate-file").disabled, false);
  await get("#rehydrate-file").listeners.click();
  assert.equal(calls[0].body.get("operation"), "anonymize");
  assert.equal(calls[1].body.get("operation"), "rehydrate");
  assert.equal(calls[1].body.get("session_id"), token);
  assert.match(get("#file-status").textContent, /restauré localement/);
});

test("une réponse texte peut utiliser la session du document sans onglet IA", async () => {
  const token = "b".repeat(43);
  const get = popup(async (url, options) => {
    assert.equal(url, "http://127.0.0.1:8000/api/rehydrate");
    assert.equal(JSON.parse(options.body).session_id, token);
    return { ok: true, json: async () => ({ rehydrated_text: "Bonjour test@example.com" }) };
  }, { "anonymis.documentSessions": [{ sessionId: token, prefix: "1234567890abcdef", label: "test.pdf", expiresAt: Date.now() + 60000 }] });
  await new Promise(setImmediate);
  get("#document-session").value = token;
  get("#ai-response").value = "Bonjour [EMAIL_1234567890abcdef_1]";
  await get("#rehydrate").listeners.click();
  assert.equal(get("#restored-response").value, "Bonjour test@example.com");
});

test("un échec de fermeture conserve le jeton du document pour réessayer", async () => {
  const token = "c".repeat(43);
  const saved = { "anonymis.documentSessions": [{ sessionId: token, label: "test.docx", expiresAt: Date.now() + 60000 }] };
  const get = popup(async () => ({ ok: false, status: 500 }), saved);
  await new Promise(setImmediate);
  get("#document-session").value = token;
  await get("#close-document-session").listeners.click();
  assert.equal(saved["anonymis.documentSessions"].length, 1);
  assert.match(get("#file-status").textContent, /Réessayez/);
});
