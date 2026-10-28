"use strict";

const API_URL = "http://127.0.0.1:8000";
const OFFLINE_MESSAGE = "Le moteur local Anonymis n’est pas démarré.";
const queues = new Map();

async function api(path, body) {
  let response;
  try {
    response = await fetch(API_URL + path, {
      method: body ? "POST" : "GET",
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(body ? 90000 : 5000),
      credentials: "omit", cache: "no-store", redirect: "error"
    });
  } catch (error) {
    throw new Error(error.name === "TimeoutError"
      ? "Le moteur local met trop de temps à répondre. Réessayez avec un texte plus court."
      : OFFLINE_MESSAGE);
  }
  if (!response.ok) {
    if (response.status === 404) throw new Error("Session expirée ou moteur à redémarrer. Le texte est resté inchangé.");
    if (response.status === 422 || response.status === 413) throw new Error("Texte refusé : vérifiez sa longueur et son contenu.");
    if (response.status === 429) throw new Error("Trop de sessions actives. Fermez une session depuis l’extension.");
    throw new Error("Le moteur local a rencontré une erreur.");
  }
  try { return await response.json(); }
  catch { throw new Error("Réponse invalide du moteur local."); }
}

function pageKey(value) {
  const url = new URL(value);
  if (!["http:", "https:"].includes(url.protocol)) throw new Error("Ouvrez une page web pour utiliser Anonymis.");
  return url.origin + url.pathname + url.search + url.hash;
}

const storageKey = (tabId) => `anonymis.sessions.${tabId}`;

async function recordsFor(tabId) {
  const key = storageKey(tabId);
  const records = (await chrome.storage.session.get(key))[key] || [];
  const live = records.filter((record) => record.expiresAt > Date.now());
  if (live.length !== records.length) await chrome.storage.session.set({ [key]: live });
  return live;
}

async function handle(message, sender) {
  if (message.type === "ANONYMIS_HEALTH") {
    const data = await api("/health");
    if (data.status !== "ok" || typeof data.model_loaded !== "boolean") throw new Error("Réponse invalide du moteur local.");
    return { ok: true, modelLoaded: data.model_loaded, nerEnabled: data.ner_enabled !== false };
  }
  const isPopup = sender.url === chrome.runtime.getURL("popup.html");
  const tabId = sender.tab?.id ?? (isPopup ? message.tabId : undefined);
  if (!Number.isInteger(tabId)) throw new Error("Rechargez la page puis réessayez.");
  if (message.type !== "ANONYMIS_ANONYMIZE" && !isPopup) throw new Error("Action réservée à la fenêtre de l’extension.");
  if (message.type !== "ANONYMIS_CLOSE" && (typeof message.text !== "string" ||
      !message.text.trim() || Array.from(message.text).length > 20000)) {
    throw new Error("Le texte doit contenir entre 1 et 20 000 caractères.");
  }
  const previous = queues.get(tabId) || Promise.resolve();
  const task = previous.catch(() => {}).then(async () => {
    const records = await recordsFor(tabId);
    if (message.type === "ANONYMIS_CLOSE") {
      let localOnly = false;
      for (const record of records) {
        await api("/api/sessions/close", { session_id: record.sessionId }).catch(() => { localOnly = true; });
      }
      await chrome.storage.session.remove(storageKey(tabId));
      return { ok: true, localOnly };
    }
    if (message.type === "ANONYMIS_REHYDRATE") {
      const matching = records.filter((record) => message.text.includes(`_${record.prefix}_`));
      if (!matching.length) throw new Error("Aucune session correspondante dans cet onglet. Vérifiez les marqueurs ; la session peut avoir expiré.");
      const markerPattern = /\[[A-Z_]+_[0-9a-f]{16}_[0-9]+\]/g;
      const originals = new Map();
      // Restaurer uniquement les marqueurs présents dans la réponse initiale,
      // sans réinterpréter une valeur originale provenant d’une autre session.
      for (const marker of new Set(message.text.match(markerPattern) || [])) {
        const record = matching.find((item) => marker.includes(`_${item.prefix}_`));
        if (!record) continue;
        const data = await api("/api/rehydrate", { session_id: record.sessionId, text: marker });
        if (typeof data.rehydrated_text !== "string") throw new Error("Réponse invalide du moteur local.");
        originals.set(marker, data.rehydrated_text);
      }
      const text = message.text.replace(markerPattern, (marker) => originals.get(marker) ?? marker);
      // Cette réponse est réservée au popup ; aucune valeur originale dans la page.
      return { ok: true, text, changed: text !== message.text };
    }
    const url = pageKey(message.pageUrl || sender.url);
    if (new URL(url).origin !== new URL(sender.url).origin) throw new Error("Page non autorisée.");
    const record = records.find((item) => item.url === url);
    const data = await api(record ? "/api/sessions/anonymize" : "/api/sessions", {
      text: message.text, ...(record ? { session_id: record.sessionId } : {})
    });
    if (typeof data.anonymized_text !== "string" || !/^[A-Za-z0-9_-]{43}$/.test(data.session_id) ||
        !/^[0-9a-f]{16}$/.test(data.marker_prefix) || !Number.isInteger(data.entity_count) || data.entity_count < 0 ||
        !Number.isFinite(data.expires_in_seconds)) throw new Error("Réponse invalide du moteur local.");
    const saved = { url, sessionId: data.session_id, prefix: data.marker_prefix,
      expiresAt: Date.now() + Math.max(0, data.expires_in_seconds - 2) * 1000 };
    await chrome.storage.session.set({ [storageKey(tabId)]: [...records.filter((item) => item !== record), saved] });
    return { ok: true, text: data.anonymized_text, count: data.entity_count, nerEnabled: data.ner_enabled !== false };
  });
  queues.set(tabId, task);
  try { return await task; }
  finally { if (queues.get(tabId) === task) queues.delete(tabId); }
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (sender.id !== chrome.runtime.id || !message || ![
    "ANONYMIS_HEALTH", "ANONYMIS_ANONYMIZE", "ANONYMIS_REHYDRATE", "ANONYMIS_CLOSE"
  ].includes(message.type)) return false;
  handle(message, sender).then(sendResponse).catch((error) => sendResponse({ ok: false,
    error: error.message || "Erreur Anonymis." }));
  return true;
});

chrome.tabs.onRemoved.addListener((tabId) => {
  const previous = queues.get(tabId) || Promise.resolve();
  return previous.catch(() => {}).then(async () => {
    for (const record of await recordsFor(tabId)) {
      await api("/api/sessions/close", { session_id: record.sessionId }).catch(() => {});
    }
    await chrome.storage.session.remove(storageKey(tabId));
  }).catch(() => {});
});
