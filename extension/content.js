(() => {
  "use strict";

  // Shadow DOM pour isoler l'interface des styles de la page.
  // Identité Foundry : encre #16181d, angles droits, aucune ombre, filet gauche de 3 px sur le message.
  const host = document.createElement("div");
  host.style.cssText = "all:initial!important;position:fixed!important;left:0!important;top:0!important;z-index:2147483647!important;";
  const shadow = host.attachShadow({ mode: "closed" });
  const style = document.createElement("style");
  style.textContent = `
    button { position: fixed; display: flex; align-items: center; gap: 8px; height: 36px; box-sizing: border-box;
      border: 1px solid #16181d; border-radius: 0; padding: 0 14px;
      background: #16181d; color: #ffffff; font: 500 13px/1 Inter, 'Segoe UI', system-ui, sans-serif;
      letter-spacing: 0; cursor: pointer; transition: background .15s, border-color .15s; }
    button::before { content: ''; width: 9px; height: 12px; flex-shrink: 0;
      background: center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 3 4' shape-rendering='crispEdges'%3E%3Cg fill='white'%3E%3Crect x='1' width='1' height='1'/%3E%3Crect x='2' width='1' height='1'/%3E%3Crect y='1' width='1' height='1'/%3E%3Crect x='1' y='2' width='1' height='1'/%3E%3Crect y='3' width='1' height='1'/%3E%3C/g%3E%3C/svg%3E"); }
    button:hover:not(:disabled) { background: #3a3e48; border-color: #3a3e48; }
    button:focus-visible { outline: 2px solid #3fbf8a; outline-offset: 2px; }
    button:disabled { background: #535a6c; border-color: #535a6c; cursor: wait; }
    [hidden] { display: none !important; }
    div { position: fixed; right: 20px; bottom: 20px; box-sizing: border-box; display: grid; gap: 4px;
      max-width: min(380px, 85vw); margin: 0; background: #ffffff; color: #16181d;
      border: 1px solid #a6a8ad; border-left: 3px solid #1f6b4f; border-radius: 0; padding: 12px 16px 13px;
      font: 400 13px/1.5 Inter, 'Segoe UI', system-ui, sans-serif; }
    div[data-tone="warn"] { border-left-color: #9a6700; }
    div[data-tone="error"] { border-left-color: #b4332e; }
    div span:first-child { font: 500 11px/1.4 Inter, 'Segoe UI', system-ui, sans-serif; letter-spacing: .01em; text-transform: uppercase; color: #535a6c; }
    @media (prefers-reduced-motion: reduce) { button { transition: none; } }
  `;
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Anonymiser";
  button.hidden = true;
  button.title = "Analyser et remplacer avec le moteur local Anonymis";
  const notification = document.createElement("div");
  notification.setAttribute("role", "status");
  notification.setAttribute("aria-live", "polite");
  notification.hidden = true;
  shadow.append(style, button, notification);
  document.documentElement.append(host);

  let active = null;
  let busy = false;
  let notificationTimer;

  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (sender.id !== chrome.runtime.id || sender.url !== chrome.runtime.getURL("popup.html") ||
        message?.type !== "ANONYMIS_SELECTION") return false;
    sendResponse({ text: window.getSelection()?.toString() || "", pageUrl: location.href });
    return false;
  });

  function editable(element) {
    if (!(element instanceof HTMLElement)) return null;
    if (element.closest('[contenteditable="false"]')) return null;
    if (element instanceof HTMLTextAreaElement ||
        (element instanceof HTMLInputElement && element.type === "text")) {
      return element.disabled || element.readOnly ? null : element;
    }
    if (!element.isContentEditable) return null;
    let root = element;
    while (root.parentElement?.isContentEditable) root = root.parentElement;
    return root;
  }

  function read(element) {
    return element.isContentEditable ? element.innerText : element.value;
  }

  function position() {
    if (!active?.isConnected || editable(active) !== active || !read(active).trim()) {
      button.hidden = true;
      return;
    }
    const rect = active.getBoundingClientRect();
    if (!rect.width || !rect.height || rect.bottom < 0 || rect.top > innerHeight) {
      button.hidden = true;
      return;
    }
    button.hidden = false;
    const width = button.offsetWidth;
    const height = button.offsetHeight;
    button.style.left = `${Math.max(8, Math.min(rect.right - width, innerWidth - width - 8))}px`;
    button.style.top = `${Math.max(8, Math.min(rect.top - height - 6, innerHeight - height - 8))}px`;
  }

  // tone : "ok" (filet vert), "warn" (ambre : à vérifier), "error" (rouge : rien n'a été remplacé)
  function notify(message, tone = "ok") {
    clearTimeout(notificationTimer);
    const kicker = document.createElement("span");
    kicker.textContent = "Foundry · Anonymis";
    const text = document.createElement("span");
    text.textContent = message;
    notification.replaceChildren(kicker, text);
    notification.dataset.tone = tone;
    notification.hidden = false;
    notificationTimer = setTimeout(() => { notification.hidden = true; }, 6500);
  }

  function write(element, text) {
    element.focus();
    if (element.isContentEditable) {
      // Texte uniquement : aucune interprétation HTML provenant du moteur.
      element.replaceChildren(document.createTextNode(text));
      element.style.whiteSpace = "pre-wrap";
    } else {
      // Le setter natif évite le suivi interne de valeur des champs React.
      const prototype = element instanceof HTMLTextAreaElement
        ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(prototype, "value").set.call(element, text);
    }
    element.dispatchEvent(new InputEvent("input", { bubbles: true, composed: true,
      inputType: "insertReplacementText", data: text }));
    element.dispatchEvent(new Event("change", { bubbles: true, composed: true }));
  }

  document.addEventListener("focusin", (event) => {
    if (event.target === host) return;
    active = editable(event.target);
    position();
  }, true);
  document.addEventListener("input", (event) => {
    const field = editable(event.target);
    if (field) active = field;
    position();
  }, true);
  document.addEventListener("pointerdown", (event) => {
    if (event.target !== host && !editable(event.target)) {
      active = null;
      position();
    }
  }, true);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") { active = null; position(); }
  }, true);
  window.addEventListener("scroll", position, true);
  window.addEventListener("resize", position);
  button.addEventListener("mousedown", (event) => event.preventDefault());

  button.addEventListener("click", async () => {
    if (busy || !active || editable(active) !== active) return;
    const field = active;
    const original = read(field);
    if (!original.trim()) return;
    if (Array.from(original).length > 20000) {
      notify("Le texte dépasse la limite de 20 000 caractères.", "error");
      return;
    }
    busy = true;
    button.disabled = true;
    button.textContent = "Analyse…";
    try {
      const result = await chrome.runtime.sendMessage({ type: "ANONYMIS_ANONYMIZE", text: original,
        pageUrl: location.href });
      if (!result?.ok) { notify(result?.error || "Erreur Anonymis.", "error"); return; }
      if (!field.isConnected || editable(field) !== field || read(field) !== original) {
        notify("Le champ a changé pendant l’analyse. Cliquez à nouveau sur Anonymiser.", "warn");
        return;
      }
      if (result.count > 0) write(field, result.text);
      await new Promise(requestAnimationFrame);
      if (result.count > 0 && read(field) !== result.text) {
        notify("Cet éditeur n’a pas conservé le remplacement. Vérifiez le texte avant envoi.", "warn");
      } else if (result.count === 0) {
        notify(`Aucune donnée détectée.${result.nerEnabled ? "" : " Mode regex seul : noms non analysés."} Relisez avant envoi.`, "warn");
      } else {
        notify(`${result.count} donnée(s) remplacée(s).${result.nerEnabled ? "" : " Mode regex seul : noms non analysés."} Après la réponse IA, ouvrez Anonymis pour réhydrater.`, result.nerEnabled ? "ok" : "warn");
      }
    } catch {
      notify("Connexion à l’extension interrompue. Rechargez la page et réessayez.", "error");
    } finally {
      busy = false;
      button.disabled = false;
      button.textContent = "Anonymiser";
      position();
    }
  });
})();
