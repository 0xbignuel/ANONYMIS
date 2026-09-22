const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname, "../background.js"), "utf8");

function worker(fetch) {
  let listener;
  vm.runInNewContext(source, {
    fetch, AbortSignal,
    chrome: { runtime: { id: "test-extension", onMessage: { addListener(fn) { listener = fn; } } } }
  });
  return (message, id = "test-extension") => new Promise((resolve) => {
    if (!listener(message, { id }, resolve)) resolve(null);
  });
}

test("adresse fixe, POST et aucune table originale relayée", async () => {
  const send = worker(async (url, options) => {
    assert.equal(url, "http://127.0.0.1:8000/api/anonymize");
    assert.equal(options.method, "POST");
    assert.equal(options.credentials, "omit");
    assert.equal(JSON.parse(options.body).text, "test@example.com");
    return { ok: true, json: async () => ({ anonymized_text: "[EMAIL_1]", entities: [{ value: "test@example.com" }], ner_enabled: false }) };
  });
  const result = await send({ type: "ANONYMIS_ANONYMIZE", text: "test@example.com" });
  assert.equal(result.text, "[EMAIL_1]");
  assert.equal(result.count, 1);
  assert.equal(result.nerEnabled, false);
  assert.equal(JSON.stringify(result).includes("test@example.com"), false);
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
  assert.ok(!manifest.permissions?.includes("storage"));
});
