(() => {
  "use strict";

  // Shadow DOM pour isoler l'interface des styles de la page.
  const host = document.createElement("div");
  host.style.cssText = "all:initial!important;position:fixed!important;left:0!important;top:0!important;z-index:2147483647!important;";
  const shadow = host.attachShadow({ mode: "closed" });
  const style = document.createElement("style");
  style.textContent = `
    button { position: fixed; display: flex; align-items: center; gap: 7px;
      border: 1px solid #ffffff24; border-radius: 100px; padding: 9px 14px;
      background: #225e49; color: white; font: 550 12px/18px 'Segoe UI', system-ui; cursor: pointer;
      box-shadow: 0 3px 12px #143e2f26; transition: background .15s, box-shadow .15s; }
    button::before { content: ''; width: 16px; height: 18px; flex-shrink: 0;
      background: center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 26' fill='none'%3E%3Cpath d='m12 2 9 3v7c0 6-5 10-9 12-4-2-9-6-9-12V5l9-3Z' stroke='%23b8ddc3' stroke-width='1.6'/%3E%3Cpath d='M7 12h.1M12 12h.1M17 12h.1' stroke='white' stroke-width='2.7' stroke-linecap='round'/%3E%3C/svg%3E"); }
    button:hover:not(:disabled) { background: #194b39; box-shadow: 0 4px 16px #143e2f33; }
    button:focus-visible { outline: 3px solid #80bca1; outline-offset: 3px; }
    button:disabled { opacity: .7; cursor: wait; }
    [hidden] { display: none !important; }
    p { position: fixed; right: 20px; bottom: 20px; max-width: min(380px, 85vw);
      margin: 0; background: #fff; color: #264839; border: 1px solid #dce8df;
      border-left: 3px solid #4c9571; border-radius: 12px; padding: 15px 19px;
      font: 12px/1.65 'Segoe UI', system-ui; box-shadow: 0 6px 30px #153b251a; }
    @media (prefers-reduced-motion: reduce) { button { transition: none; } }
  `;
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Anonymiser";
  button.hidden = true;
  button.title = "Analyser et remplacer avec le moteur local Anonymis";
  const notification = document.createElement("p");
  notification.setAttribute("role", "status");
  notification.setAttribute("aria-live", "polite");
  notification.hidden = true;
  shadow.append(style, button, notification);
  document.documentElement.append(host);

  let active = null;
  let busy = false;
  let notificationTimer;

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

  function notify(message) {
    clearTimeout(notificationTimer);
    notification.textContent = message;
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
      notify("Le texte dépasse la limite de 20 000 caractères.");
      return;
    }
    busy = true;
    button.disabled = true;
    button.textContent = "Analyse…";
    try {
      const result = await chrome.runtime.sendMessage({ type: "ANONYMIS_ANONYMIZE", text: original });
      if (!result?.ok) { notify(result?.error || "Erreur Anonymis."); return; }
      if (!field.isConnected || editable(field) !== field || read(field) !== original) {
        notify("Le champ a changé pendant l’analyse. Clique à nouveau sur Anonymiser.");
        return;
      }
      if (result.count > 0) write(field, result.text);
      await new Promise(requestAnimationFrame);
      if (result.count > 0 && read(field) !== result.text) {
        notify("Cet éditeur n’a pas conservé le remplacement. Vérifie le texte avant envoi.");
      } else {
        notify(`${result.count} donnée(s) remplacée(s).${result.nerEnabled ? "" : " Mode regex seul : noms non analysés."} Relis avant envoi.`);
      }
    } catch {
      notify("Connexion à l’extension interrompue. Recharge la page et réessaie.");
    } finally {
      busy = false;
      button.disabled = false;
      button.textContent = "Anonymiser";
      position();
    }
  });
})();
