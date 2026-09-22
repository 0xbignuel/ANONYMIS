"use strict";

const API_URL = "http://127.0.0.1:8000";
const OFFLINE_MESSAGE = "Le moteur local Anonymis n’est pas démarré.";

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (sender.id !== chrome.runtime.id || !message ||
      !["ANONYMIS_HEALTH", "ANONYMIS_ANONYMIZE"].includes(message.type)) {
    return false;
  }

  async function handle() {
    const analyzing = message.type === "ANONYMIS_ANONYMIZE";
    if (analyzing && (typeof message.text !== "string" || !message.text.trim() ||
        Array.from(message.text).length > 20000)) {
      return { ok: false, error: "Le texte doit contenir entre 1 et 20 000 caractères." };
    }
    let response;
    try {
      // URL fixe : les pages ne peuvent pas utiliser ce relais pour une autre cible.
      response = await fetch(API_URL + (analyzing ? "/api/anonymize" : "/health"), {
        method: analyzing ? "POST" : "GET",
        headers: analyzing ? { "Content-Type": "application/json" } : {},
        body: analyzing ? JSON.stringify({ text: message.text }) : undefined,
        signal: AbortSignal.timeout(analyzing ? 90000 : 5000),
        credentials: "omit",
        cache: "no-store",
        redirect: "error"
      });
    } catch (error) {
      return { ok: false, error: error.name === "TimeoutError"
        ? "Le moteur local met trop de temps à répondre. Réessaie avec un texte plus court."
        : OFFLINE_MESSAGE };
    }
    if (!response.ok) {
      return { ok: false, error: response.status === 422 || response.status === 413
        ? "Texte refusé : vérifie sa longueur et son contenu."
        : "Le moteur local a rencontré une erreur." };
    }
    try {
      const data = await response.json();
      if (analyzing) {
        if (typeof data.anonymized_text !== "string" || !Array.isArray(data.entities)) {
          throw new Error("Réponse invalide");
        }
        // Ne pas relayer la table des valeurs originales au script de contenu.
        return { ok: true, text: data.anonymized_text, count: data.entities.length,
          nerEnabled: data.ner_enabled !== false };
      }
      if (data.status !== "ok" || typeof data.model_loaded !== "boolean") {
        throw new Error("Réponse invalide");
      }
      return { ok: true, modelLoaded: data.model_loaded, nerEnabled: data.ner_enabled !== false };
    } catch {
      return { ok: false, error: "Réponse invalide du moteur local." };
    }
  }

  handle().then(sendResponse).catch(() => sendResponse({ ok: false, error: "Erreur Anonymis." }));
  return true;
});
