"use strict";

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
  showState("pending", "Connexion…", "Vérification du moteur", "Un instant, on regarde si tout est prêt.");
  try {
    const result = await chrome.runtime.sendMessage({ type: "ANONYMIS_HEALTH" });
    if (!result?.ok) throw new Error(result?.error || "Connexion indisponible.");
    if (result.modelLoaded && result.nerEnabled) {
      showState("ok", "Connecté", "Prêt à anonymiser", "Regex + NER · Analyse sur cet ordinateur.");
    } else {
      showState("warning", "Mode limité", "Le moteur est disponible", "Regex seul · Les noms ne sont pas analysés.");
    }
  } catch (error) {
    showState("error", "Hors ligne", "Démarre ton moteur local", error.message || "Le moteur local Anonymis n’est pas démarré.");
  } finally {
    checkButton.disabled = false;
    checkLabel.textContent = "Tester la connexion";
    engine.setAttribute("aria-busy", "false");
  }
}

checkButton.addEventListener("click", checkConnection);

function selectFile(file) {
  fileStatus.textContent = "";
  const extension = file?.name.split(".").pop()?.toLowerCase();
  if (!file || !["docx", "pdf"].includes(extension)) {
    selectedFile = null;
    fileName.textContent = "Choisir un fichier";
    fileDetail.textContent = "Format refusé · DOCX ou PDF uniquement";
    fileButton.disabled = true;
    return;
  }
  if (file.size > 10_000_000) {
    selectedFile = null;
    fileName.textContent = file.name;
    fileDetail.textContent = "Fichier trop volumineux · 10 Mo maximum";
    fileButton.disabled = true;
    return;
  }
  selectedFile = file;
  fileName.textContent = file.name;
  fileDetail.textContent = `${(file.size / 1_000_000).toFixed(2)} Mo · Prêt pour l’analyse locale`;
  fileButton.disabled = false;
}

function responseFilename(response) {
  const disposition = response.headers.get("Content-Disposition") || "";
  const encoded = disposition.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
  if (encoded) return decodeURIComponent(encoded);
  return selectedFile.name.replace(/\.(docx|pdf)$/i, "_anonymise.$1");
}

async function anonymizeSelectedFile() {
  if (!selectedFile) return;
  fileButton.disabled = true;
  fileButtonLabel.textContent = "Analyse en cours…";
  fileStatus.textContent = "Le fichier reste sur cet ordinateur.";
  const form = new FormData();
  form.append("file", selectedFile, selectedFile.name);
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
    fileStatus.textContent = `${count} donnée${count > 1 ? "s" : ""} anonymisée${count > 1 ? "s" : ""}.` +
      (warnings.length ? ` Attention : ${warnings.join(" ")}` : " Téléchargement lancé.");
  } catch (error) {
    fileStatus.textContent = error.name === "TimeoutError"
      ? "L’analyse a expiré. Réessaie avec un fichier plus petit."
      : error.message || "Le moteur local Anonymis n’est pas disponible.";
  } finally {
    fileButton.disabled = false;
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
fileButton.addEventListener("click", anonymizeSelectedFile);
checkConnection();
