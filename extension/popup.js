"use strict";

const inspectButton = document.querySelector("#inspect-context");
inspectButton.addEventListener("click", async () => {
  const input = document.querySelector("#diagnostic-text");
  const status = document.querySelector("#diagnostic-status");
  const list = document.querySelector("#diagnostic-results");
  list.replaceChildren();
  const text = input.value;
  if (!text.trim() || Array.from(text).length > 20000) {
    status.textContent = "Saisissez entre 1 et 20 000 caractères.";
    return;
  }
  inspectButton.disabled = true;
  status.textContent = "Analyse locale en cours…";
  try {
    const response = await fetch("http://127.0.0.1:8000/api/context/inspect", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }), credentials: "omit", cache: "no-store",
      redirect: "error", signal: AbortSignal.timeout(90000)
    });
    if (!response.ok) throw new Error("Analyse indisponible. Vérifiez le moteur local.");
    const data = await response.json();
    if (input.value !== text) throw new Error("Le texte a changé. Relancez l’analyse.");
    const labels = {
      ok: "Décisions du modèle · leur exactitude reste à vérifier.",
      fallback: "Repli technique · tous les candidats restent à masquer.",
      disabled: "Filtre contextuel désactivé · tous les candidats restent à masquer.",
      not_used: "Aucune entité détectée. Cela ne garantit pas l’absence de données sensibles."
    };
    if (!labels[data.status] || !Array.isArray(data.entities)) throw new Error("Réponse invalide du moteur.");
    const characters = Array.from(text);
    for (const entity of data.entities) {
      const row = document.createElement("li");
      row.textContent = `${characters.slice(entity.start, entity.end).join("")} · ${entity.type} · ${entity.source} · ${entity.action}`;
      list.append(row);
    }
    status.textContent = labels[data.status];
  } catch (error) {
    status.textContent = error.message || "Analyse indisponible.";
  } finally {
    inspectButton.disabled = false;
  }
});

const checkButton = document.querySelector("#check");
const checkLabel = document.querySelector("#check-label");
const statusText = document.querySelector("#status");
const statusDetail = document.querySelector("#status-detail");
const engine = document.querySelector("#engine");
const stateLabel = document.querySelector("#state-label");
const fileInput = document.querySelector("#file-input");
const dropZone = document.querySelector("#drop-zone");
const fileName = document.querySelector("#file-name");
const fileDetail = document.querySelector("#file-detail");
const fileButton = document.querySelector("#anonymize-file");
const fileButtonLabel = document.querySelector("#file-button-label");
const fileStatus = document.querySelector("#file-status");
let selectedFile = null;
let fileBusy = false;
const documentSessionSelect = document.querySelector("#document-session");
const restoreFileButton = document.querySelector("#rehydrate-file");
const documentSessionsKey = "anonymis.documentSessions";
let documentSessions = [];

function updateFileRestore() {
  restoreFileButton.disabled = !selectedFile || !documentSessionSelect.value || fileButton.disabled;
}

async function loadDocumentSessions(selected = "") {
  const saved = (await chrome.storage.session.get(documentSessionsKey))[documentSessionsKey] || [];
  documentSessions = saved.filter(item => item.expiresAt > Date.now());
  await chrome.storage.session.set({ [documentSessionsKey]: documentSessions });
  documentSessionSelect.replaceChildren();
  const empty = document.createElement("option");
  empty.value = "";
  empty.textContent = "Conversation de l’onglet · texte uniquement";
  documentSessionSelect.append(empty);
  for (const item of documentSessions) {
    const option = document.createElement("option");
    option.value = item.sessionId;
    option.textContent = `${item.label} · ${Math.ceil((item.expiresAt - Date.now()) / 60000)} min restantes`;
    documentSessionSelect.append(option);
  }
  documentSessionSelect.value = documentSessions.some(item => item.sessionId === selected) ? selected : "";
  updateFileRestore();
}

documentSessionSelect.addEventListener("change", () => {
  updateFileRestore();
  clearRestored();
});

function showState(state, label, title, detail) {
  engine.dataset.state = state;
  stateLabel.textContent = label;
  statusText.textContent = title;
  statusDetail.textContent = detail;
}

async function checkConnection() {
  checkButton.disabled = true;
  checkLabel.textContent = "Vérification…";
  engine.setAttribute("aria-busy", "true");
  showState("pending", "Connexion…", "Vérification du moteur", "Un instant, vérification en cours.");
  try {
    const result = await chrome.runtime.sendMessage({ type: "ANONYMIS_HEALTH" });
    if (!result?.ok) throw new Error(result?.error || "Connexion indisponible.");
    if (result.modelLoaded && result.nerEnabled) {
      showState("ok", "Connecté", "Prêt à anonymiser", "Regex + NER · Analyse sur cet ordinateur.");
    } else {
      showState("warning", "Mode limité", "Le moteur est disponible", "Regex seul · Les noms ne sont pas analysés.");
    }
  } catch (error) {
    showState("error", "Hors ligne", "Démarrez le moteur local", error.message || "Le moteur local Anonymis n’est pas démarré.");
  } finally {
    checkButton.disabled = false;
    checkLabel.textContent = "Tester la connexion";
    engine.setAttribute("aria-busy", "false");
  }
}

checkButton.addEventListener("click", checkConnection);

function selectFile(file) {
  if (fileBusy) return;
  fileStatus.textContent = "";
  const extension = file?.name.split(".").pop()?.toLowerCase();
  if (!file || !["docx", "pdf"].includes(extension)) {
    selectedFile = null;
    fileName.textContent = "Choisir un fichier";
    fileDetail.textContent = "Format refusé · DOCX ou PDF uniquement";
    fileButton.disabled = true;
    updateFileRestore();
    return;
  }
  if (file.size > 10_000_000) {
    selectedFile = null;
    fileName.textContent = file.name;
    fileDetail.textContent = "Fichier trop volumineux · 10 Mo maximum";
    fileButton.disabled = true;
    updateFileRestore();
    return;
  }
  selectedFile = file;
  fileName.textContent = file.name;
  fileDetail.textContent = `${(file.size / 1_000_000).toFixed(2)} Mo · Prêt pour l’analyse locale`;
  fileButton.disabled = false;
  updateFileRestore();
}

function responseFilename(response) {
  const disposition = response.headers.get("Content-Disposition") || "";
  const encoded = disposition.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
  if (encoded) return decodeURIComponent(encoded);
  return selectedFile.name.replace(/\.(docx|pdf)$/i, "_anonymise.$1");
}

async function anonymizeSelectedFile(restore = false) {
  if (!selectedFile || fileBusy) return;
  const originalFile = selectedFile;
  const token = documentSessionSelect.value;
  if (restore && !token) return;
  fileBusy = true;
  documentSessionSelect.disabled = true;
  document.querySelector("#close-document-session").disabled = true;
  fileButton.disabled = true;
  restoreFileButton.disabled = true;
  fileInput.disabled = true;
  fileButtonLabel.textContent = restore ? "Restauration en cours…" : "Analyse en cours…";
  fileStatus.textContent = "Le fichier reste sur cet ordinateur.";
  const form = new FormData();
  form.append("file", selectedFile, selectedFile.name);
  form.append("operation", restore ? "rehydrate" : "anonymize");
  if (restore) form.append("session_id", token);
  try {
    const response = await fetch("http://127.0.0.1:8000/api/files/anonymize", {
      method: "POST",
      body: form,
      signal: AbortSignal.timeout(120000),
      credentials: "omit",
      cache: "no-store",
      redirect: "error"
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || "Le fichier a été refusé.");
    }
    const blob = await response.blob();
    if (!restore) {
      const sessionId = response.headers.get("X-Anonymis-Session-Id");
      const prefix = response.headers.get("X-Anonymis-Marker-Prefix");
      const lifetime = Number(response.headers.get("X-Anonymis-Expires-In"));
      if (!/^[A-Za-z0-9_-]{43}$/.test(sessionId || "") || !/^[0-9a-f]{16}$/.test(prefix || "") || !(lifetime > 0)) {
        throw new Error("Session de document absente. Mettez à jour le moteur local.");
      }
      const saved = (await chrome.storage.session.get(documentSessionsKey))[documentSessionsKey] || [];
      saved.push({ sessionId, prefix, label: originalFile.name,
        expiresAt: Date.now() + Math.max(0, lifetime - 2) * 1000 });
      await chrome.storage.session.set({ [documentSessionsKey]: saved });
      await loadDocumentSessions(sessionId);
      clearRestored();
    }
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = responseFilename(response);
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    const count = Number(response.headers.get("X-Anonymis-Entity-Count") || 0);
    const warnings = JSON.parse(response.headers.get("X-Anonymis-Warnings") || "[]");
    fileStatus.textContent = restore ? "Fichier restauré localement. Téléchargement lancé." : `${count} donnée(s) pseudonymisée(s). Session disponible pour la réhydratation.`;
    fileStatus.textContent +=
      (warnings.length ? ` Attention : ${warnings.join(" ")}` : " Téléchargement lancé.");
  } catch (error) {
    fileStatus.textContent = error.name === "TimeoutError"
      ? "L’analyse a expiré. Réessayez avec un fichier plus petit."
      : error.message || "Le moteur local Anonymis n’est pas disponible.";
  } finally {
    fileBusy = false;
    documentSessionSelect.disabled = false;
    document.querySelector("#close-document-session").disabled = false;
    fileButton.disabled = false;
    fileInput.disabled = false;
    updateFileRestore();
    fileButtonLabel.textContent = "Anonymiser et télécharger";
  }
}

fileInput.addEventListener("change", () => selectFile(fileInput.files[0]));
dropZone.addEventListener("keydown", (event) => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    fileInput.click();
  }
});
for (const eventName of ["dragenter", "dragover"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.dataset.dragging = "true";
  });
}
for (const eventName of ["dragleave", "drop"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    delete dropZone.dataset.dragging;
  });
}
dropZone.addEventListener("drop", (event) => selectFile(event.dataTransfer.files[0]));
fileButton.addEventListener("click", () => anonymizeSelectedFile(false));
restoreFileButton.addEventListener("click", () => anonymizeSelectedFile(true));
document.querySelector("#close-document-session").addEventListener("click", async () => {
  const token = documentSessionSelect.value;
  if (!token) return;
  try {
    const response = await fetch("http://127.0.0.1:8000/api/sessions/close", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: token }), credentials: "omit", cache: "no-store",
      redirect: "error", signal: AbortSignal.timeout(5000)
    });
    if (!response.ok && response.status !== 404) throw new Error("Fermeture impossible.");
    const saved = (await chrome.storage.session.get(documentSessionsKey))[documentSessionsKey] || [];
    await chrome.storage.session.set({ [documentSessionsKey]: saved.filter(item => item.sessionId !== token) });
    await loadDocumentSessions();
    clearRestored();
    fileStatus.textContent = "Session oubliée dans l’extension. Les tables du moteur expirent au plus tard après 30 minutes.";
  } catch { fileStatus.textContent = "Moteur indisponible. Réessayez pour effacer la session."; }
});

const responseInput = document.querySelector("#ai-response");
const restoredOutput = document.querySelector("#restored-response");
const restoredBlock = document.querySelector("#restored-block");
const responseStatus = document.querySelector("#response-status");
const restoreButton = document.querySelector("#rehydrate");
const selectionButton = document.querySelector("#get-selection");
const closeSessionsButton = document.querySelector("#close-sessions");
let responseBusy = false;

async function currentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!Number.isInteger(tab?.id)) throw new Error("Ouvrez l’onglet de votre conversation IA.");
  return tab;
}

function clearRestored() {
  restoredOutput.value = "";
  restoredBlock.hidden = true;
}

async function responseAction(operation) {
  if (responseBusy) return;
  responseBusy = true;
  for (const button of [restoreButton, selectionButton, closeSessionsButton]) button.disabled = true;
  responseStatus.textContent = "Traitement local…";
  clearRestored();
  try { await operation(); }
  catch (error) { responseStatus.textContent = error.message || "Action impossible. Rechargez la page et réessayez."; }
  finally {
    responseBusy = false;
    for (const button of [restoreButton, selectionButton, closeSessionsButton]) button.disabled = false;
  }
}

selectionButton.addEventListener("click", () => responseAction(async () => {
  const tab = await currentTab();
  let selection;
  try { selection = await chrome.tabs.sendMessage(tab.id, { type: "ANONYMIS_SELECTION" }); }
  catch { throw new Error("Rechargez la page de l’IA, puis sélectionnez sa réponse. Vous pouvez aussi la coller ici."); }
  if (!selection?.text?.trim()) throw new Error("Sélectionnez d’abord la réponse de l’IA dans la page, ou collez-la ici.");
  if (Array.from(selection.text).length > 20000) throw new Error("Sélection trop longue : 20 000 caractères maximum.");
  responseInput.value = selection.text;
  responseStatus.textContent = "Réponse récupérée. Cliquez sur Réhydrater la réponse.";
}));

restoreButton.addEventListener("click", () => responseAction(async () => {
  const text = responseInput.value;
  if (!text.trim() || Array.from(text).length > 20000) throw new Error("Collez une réponse de 1 à 20 000 caractères.");
  let result;
  if (documentSessionSelect.value) {
    const response = await fetch("http://127.0.0.1:8000/api/rehydrate", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: documentSessionSelect.value, text }),
      credentials: "omit", cache: "no-store", redirect: "error", signal: AbortSignal.timeout(10000)
    });
    if (!response.ok) throw new Error("Session de document expirée ou moteur redémarré. Recommencez avec l’original.");
    const data = await response.json();
    result = { ok: true, text: data.rehydrated_text, changed: data.rehydrated_text !== text };
  } else {
    const tab = await currentTab();
    result = await chrome.runtime.sendMessage({ type: "ANONYMIS_REHYDRATE", tabId: tab.id, text });
  }
  if (!result?.ok) throw new Error(result?.error || "Réhydratation impossible.");
  // L’utilisateur peut modifier le champ pendant la requête.
  if (responseInput.value !== text) throw new Error("La réponse a changé. Cliquez à nouveau sur Réhydrater la réponse.");
  restoredOutput.value = result.text;
  restoredBlock.hidden = false;
  responseStatus.textContent = result.changed
    ? "Réponse restaurée ici. Rien n’a été réinjecté dans la page de l’IA."
    : "Aucun marqueur connu restauré. Vérifiez que l’IA a conservé les marqueurs exactement.";
}));

closeSessionsButton.addEventListener("click", () => responseAction(async () => {
  const tab = await currentTab();
  const result = await chrome.runtime.sendMessage({ type: "ANONYMIS_CLOSE", tabId: tab.id });
  if (!result?.ok) throw new Error(result?.error || "Fermeture impossible.");
  responseInput.value = "";
  responseStatus.textContent = result.localOnly
    ? "Sessions oubliées dans l’extension. Le moteur était indisponible ou la session expirée ; ses tables expirent automatiquement."
    : "Sessions de cet onglet effacées. Les anciennes réponses ne peuvent plus être réhydratées.";
}));

responseInput.addEventListener("input", clearRestored);
document.querySelector("#select-restored").addEventListener("click", () => {
  restoredOutput.focus();
  restoredOutput.select();
  responseStatus.textContent = "Texte sélectionné : faites Ctrl+C pour le copier.";
});

checkConnection();
loadDocumentSessions().catch(() => { fileStatus.textContent = "Impossible de lire les sessions de documents."; });
