const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname, "../background.js"), "utf8");

function worker(fetch, state = {}) {
  let listener;
  let onRemoved;
  vm.runInNewContext(source, {
    fetch, AbortSignal, URL,
    chrome: {
      runtime: { id: "test-extension", getURL: (file) => `chrome-extension://test-extension/${file}`,
        onMessage: { addListener(fn) { listener = fn; } } },
      tabs: { onRemoved: { addListener(fn) { onRemoved = fn; } } },
      storage: { session: {
        get: async (key) => ({ [key]: state[key] }),
        set: async (values) => Object.assign(state, values),
        remove: async (key) => { delete state[key]; }
      } }
    }
  });
  const send = (message, sender = "test-extension") => new Promise((resolve) => {
    const context = typeof sender === "string" ? { id: sender,
      tab: { id: 1 }, url: "https://example.test/chat/1" } : { id: "test-extension", ...sender };
    if (!listener(message, context, resolve)) resolve(null);
  });
  send.closeTab = (tabId) => onRemoved(tabId);
  return send;
}

const prefix = "1234567890abcdef";
const token = "a".repeat(43);
const marker = `[EMAIL_${prefix}_1]`;
const popup = { url: "chrome-extension://test-extension/popup.html" };
const response = (data) => ({ ok: true, json: async () => data });
const session = (extra = {}) => response({ anonymized_text: marker, session_id: token,
  entity_count: 1, marker_prefix: prefix, expires_in_seconds: 1800, ner_enabled: false, ...extra });

test("adresse fixe, POST et aucune table originale relayée", async () => {
  const send = worker(async (url, options) => {
    assert.equal(url, "http://127.0.0.1:8000/api/sessions");
    assert.equal(options.method, "POST");
    assert.equal(options.credentials, "omit");
    assert.equal(JSON.parse(options.body).text, "test@example.com");
    return session();
  });
  const result = await send({ type: "ANONYMIS_ANONYMIZE", text: "test@example.com" });
  assert.equal(result.text, marker);
  assert.equal(result.count, 1);
  assert.equal(result.nerEnabled, false);
  assert.equal(JSON.stringify(result).includes("test@example.com"), false);
  assert.equal(JSON.stringify(result).includes(token), false);
});

test("ne transmet pas les champs invalides ni les messages externes", async () => {
  const send = worker(() => { throw new Error("Ne doit pas être appelé"); });
  for (const text of ["", "  ", "x".repeat(20001), 123, null]) {
    assert.equal((await send({ type: "ANONYMIS_ANONYMIZE", text })).ok, false);
  }
  assert.equal(await send({ type: "ANONYMIS_HEALTH" }, "other-extension"), null);
  assert.equal(await send({ type: "ARBITRARY_URL", url: "https://example.com" }), null);
});

test("panne réseau explicite", async () => {
  const send = worker(async () => { throw new TypeError("Failed to fetch"); });
  assert.equal((await send({ type: "ANONYMIS_HEALTH" })).error, "Le moteur local Anonymis n’est pas démarré.");
});

test("état NER réel", async () => {
  const send = worker(async () => ({ ok: true, json: async () => ({ status: "ok", model_loaded: true, ner_enabled: true }) }));
  assert.equal((await send({ type: "ANONYMIS_HEALTH" })).modelLoaded, true);
});

test("réponses invalides et erreurs HTTP", async () => {
  const invalid = worker(async () => ({ ok: true, json: async () => ({}) }));
  assert.equal((await invalid({ type: "ANONYMIS_ANONYMIZE", text: "texte" })).ok, false);
  const rejected = worker(async () => ({ ok: false, status: 422 }));
  assert.equal((await rejected({ type: "ANONYMIS_ANONYMIZE", text: "texte" })).ok, false);
});

test("manifest MV3 et ressources présentes", () => {
  const root = path.join(__dirname, "..");
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));
  assert.equal(manifest.manifest_version, 3);
  assert.deepEqual(manifest.host_permissions, ["http://127.0.0.1:8000/*"]);
  for (const file of [manifest.background.service_worker, manifest.action.default_popup,
    ...manifest.content_scripts.flatMap((script) => script.js)]) {
    assert.ok(fs.existsSync(path.join(root, file)));
  }
  assert.deepEqual(manifest.permissions, ["storage", "activeTab"]);
});

test("même conversation : session réutilisée après redémarrage du worker", async () => {
  const state = {};
  await worker(async () => session(), state)({ type: "ANONYMIS_ANONYMIZE", text: "test@example.com" });
  const send = worker(async (url, options) => {
    assert.equal(url, "http://127.0.0.1:8000/api/sessions/anonymize");
    assert.equal(JSON.parse(options.body).session_id, token);
    return session();
  }, state);
  assert.equal((await send({ type: "ANONYMIS_ANONYMIZE", text: "test@example.com" })).ok, true);
});

test("réhydratation dans le popup malgré un changement d’URL, sans secret retourné", async () => {
  const send = worker(async (url, options) => {
    if (url.endsWith("/api/sessions")) return session();
    assert.equal(url, "http://127.0.0.1:8000/api/rehydrate");
    assert.deepEqual(JSON.parse(options.body), { session_id: token, text: marker });
    return response({ rehydrated_text: "test@example.com" });
  });
  await send({ type: "ANONYMIS_ANONYMIZE", text: "test@example.com", pageUrl: "https://example.test/" });
  const result = await send({ type: "ANONYMIS_REHYDRATE", tabId: 1, text: `Bonjour ${marker}` }, popup);
  assert.equal(result.text, "Bonjour test@example.com");
  assert.equal(result.changed, true);
  assert.equal(JSON.stringify(result).includes(token), false);
});

test("une page ne peut pas demander les valeurs originales ou fermer des sessions", async () => {
  let calls = 0;
  const send = worker(async () => { calls++; return session(); });
  for (const type of ["ANONYMIS_REHYDRATE", "ANONYMIS_CLOSE"]) {
    assert.equal((await send({ type, tabId: 1, text: marker })).ok, false);
  }
  assert.equal(calls, 0);
});

test("sessions isolées par onglet et par URL", async () => {
  let creates = 0;
  const send = worker(async (url) => { assert.ok(url.endsWith("/api/sessions")); creates++; return session(); });
  await send({ type: "ANONYMIS_ANONYMIZE", text: "first" });
  await send({ type: "ANONYMIS_ANONYMIZE", text: "second", pageUrl: "https://example.test/chat/2" });
  assert.equal(creates, 2);
  const result = await send({ type: "ANONYMIS_REHYDRATE", tabId: 2, text: marker }, popup);
  assert.equal(result.ok, false);
  assert.equal(creates, 2);
});

test("marqueurs inconnus conservés et valeurs restaurées sans récursion", async () => {
  const secondPrefix = "abcdef1234567890";
  const secondMarker = `[EMAIL_${secondPrefix}_1]`;
  const state = { "anonymis.sessions.1": [
    { sessionId: token, prefix, expiresAt: Date.now() + 60000 },
    { sessionId: "b".repeat(43), prefix: secondPrefix, expiresAt: Date.now() + 60000 }
  ] };
  let requests = 0;
  const send = worker(async (url, options) => {
    requests++;
    const body = JSON.parse(options.body);
    return response({ rehydrated_text: body.session_id === token ? secondMarker : "secret" });
  }, state);
  const unknown = "[EMAIL_ffffffffffffffff_1]";
  const result = await send({ type: "ANONYMIS_REHYDRATE", tabId: 1,
    text: `${marker} ${marker} ${secondMarker} ${unknown}` }, popup);
  assert.equal(result.text, `${secondMarker} ${secondMarker} secret ${unknown}`);
  assert.equal(requests, 2);
});

test("fermeture explicite et fermeture d’onglet suppriment les jetons", async () => {
  const state = {};
  let closes = 0;
  const send = worker(async (url) => {
    if (url.endsWith("/api/sessions/close")) { closes++; return response({ closed: true }); }
    return session();
  }, state);
  await send({ type: "ANONYMIS_ANONYMIZE", text: "first" });
  assert.equal((await send({ type: "ANONYMIS_CLOSE", tabId: 1 }, popup)).ok, true);
  assert.equal(state["anonymis.sessions.1"], undefined);
  await send({ type: "ANONYMIS_ANONYMIZE", text: "second" });
  await send.closeTab(1);
  assert.equal(state["anonymis.sessions.1"], undefined);
  assert.equal(closes, 2);
});

test("une session expirée ne déclenche pas de réhydratation", async () => {
  const state = { "anonymis.sessions.1": [{ sessionId: token, prefix, expiresAt: 0 }] };
  const send = worker(async () => { throw new Error("Ne doit pas être appelé"); }, state);
  const result = await send({ type: "ANONYMIS_REHYDRATE", tabId: 1, text: marker }, popup);
  assert.equal(result.ok, false);
  assert.equal(state["anonymis.sessions.1"].length, 0);
});

test("deux analyses simultanées utilisent la même session", async () => {
  const paths = [];
  const send = worker(async (url) => { paths.push(url); return session(); });
  const results = await Promise.all([send({ type: "ANONYMIS_ANONYMIZE", text: "first" }),
    send({ type: "ANONYMIS_ANONYMIZE", text: "second" })]);
  assert.ok(results.every((result) => result.ok));
  assert.deepEqual(paths, ["http://127.0.0.1:8000/api/sessions", "http://127.0.0.1:8000/api/sessions/anonymize"]);
});
