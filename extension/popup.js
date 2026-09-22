"use strict";

const checkButton = document.querySelector("#check");
const checkLabel = document.querySelector("#check-label");
const statusText = document.querySelector("#status");
const statusDetail = document.querySelector("#status-detail");
const engine = document.querySelector("#engine");
const stateLabel = document.querySelector("#state-label");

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
checkConnection();
