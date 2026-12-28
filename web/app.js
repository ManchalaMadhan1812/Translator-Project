const API = "/api";
const state = { token: localStorage.getItem("lingo_token") || "", username: localStorage.getItem("lingo_username") || "", mode: "login" };

const elements = Object.fromEntries([
  "auth-screen", "reset-screen", "translator-screen", "auth-title", "auth-copy", "email-field", "email",
  "username", "password", "auth-message", "auth-submit", "auth-mode", "forgot-button", "auth-button",
  "account-status", "home-button", "source", "target", "source-text", "counter", "result", "copy-button",
  "translate-button", "swap-button", "history-section", "history-list", "close-history", "language-count",
  "reset-email", "reset-request", "reset-confirm", "reset-password", "reset-request-button",
  "reset-confirm-button", "reset-message", "reset-back"
].map((id) => [id.replaceAll("-", "_"), document.getElementById(id)]));

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(state.token ? { Authorization: `Token ${state.token}` } : {}) };
  const response = await fetch(`${API}${path}`, { ...options, headers: { ...headers, ...options.headers } });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}

function showScreen(name) {
  elements.auth_screen.hidden = name !== "auth";
  elements.reset_screen.hidden = name !== "reset";
  elements.translator_screen.hidden = name === "auth" || name === "reset";
}

function setAuthMode(mode) {
  state.mode = mode;
  elements.auth_title.textContent = mode === "login" ? "Welcome back." : "Create account.";
  elements.auth_copy.textContent = mode === "login" ? "Sign in to save and review your translations." : "Create an account to keep your translation history.";
  elements.email_field.hidden = mode !== "register";
  elements.auth_submit.textContent = mode === "login" ? "Sign in" : "Create account";
  elements.auth_mode.textContent = mode === "login" ? "Create a new account" : "Already have an account? Sign in";
  elements.forgot_button.hidden = mode !== "login";
}

async function authenticate() {
  elements.auth_message.textContent = "Please wait...";
  try {
    const body = state.mode === "register"
      ? { username: elements.username.value.trim(), email: elements.email.value.trim(), password: elements.password.value }
      : { username: elements.username.value.trim(), password: elements.password.value };
    const data = await api(`/${state.mode}/`, { method: "POST", body: JSON.stringify(body) });
    state.token = data.token;
    state.username = data.username;
    localStorage.setItem("lingo_token", state.token);
    localStorage.setItem("lingo_username", state.username);
    elements.password.value = "";
    updateAccount();
    showScreen("translator");
  } catch (error) {
    elements.auth_message.textContent = error.message;
  }
}

function updateAccount() {
  if (state.token) {
    elements.account_status.textContent = state.username ? `Signed in as ${state.username}` : "Signed in";
    elements.auth_button.textContent = "Sign out";
  } else {
    elements.account_status.textContent = "";
    elements.auth_button.textContent = "Sign in";
  }
}

async function loadLanguages() {
  try {
    const languages = await api("/languages/");
    elements.language_count.textContent = `${languages.length} ISO language options`;
    const options = languages.map(({ code, name }) => `<option value="${code}">${name}</option>`).join("");
    elements.source.innerHTML = options;
    elements.target.innerHTML = options;
    elements.source.value = "en";
    elements.target.value = languages.some(({ code }) => code === "te") ? "te" : "es";
  } catch (error) {
    const fallback = [["en","English"],["te","Telugu"],["es","Spanish"],["fr","French"],["de","German"]];
    elements.source.innerHTML = fallback.map(([code,name]) => `<option value="${code}">${name}</option>`).join("");
    elements.target.innerHTML = elements.source.innerHTML;
    elements.source.value = "en";
    elements.target.value = "te";
  }
}

async function translate() {
  const text = elements.source_text.value.trim();
  if (!text) return;
  elements.translate_button.disabled = true;
  elements.translate_button.textContent = "Translating...";
  try {
    const data = await api("/translate/", { method: "POST", body: JSON.stringify({ source: elements.source.value, target: elements.target.value, text }) });
    elements.result.textContent = data.translation;
    elements.copy_button.hidden = false;
    if (state.token) loadHistory();
  } catch (error) {
    elements.result.textContent = error.message;
  } finally {
    elements.translate_button.disabled = false;
    elements.translate_button.innerHTML = "Translate <span>&rarr;</span>";
  }
}

async function loadHistory() {
  if (!state.token) return;
  try {
    const history = await api("/history/");
    elements.history_section.hidden = false;
    elements.history_list.innerHTML = history.length ? history.map((item) => `
      <article class="history-item">
        <div><div class="history-meta">${escapeHtml(item.source_language.toUpperCase())} → ${escapeHtml(item.target_language.toUpperCase())}</div><p class="history-source">${escapeHtml(item.source_text)}</p><p class="history-result">${escapeHtml(item.translated_text)}</p></div>
        <button class="text-button delete-history" type="button" data-id="${item.id}">Delete</button>
      </article>`).join("") : '<p class="lede">No saved translations yet.</p>';
  } catch (error) {
    elements.history_list.innerHTML = `<p class="message">${escapeHtml(error.message)}</p>`;
  }
}

async function deleteHistory(id) {
  try {
    await api(`/history/${id}/`, { method: "DELETE" });
    loadHistory();
  } catch (error) {
    elements.history_list.innerHTML = `<p class="message">${escapeHtml(error.message)}</p>`;
  }
}

function escapeHtml(value) {
  const node = document.createElement("div");
  node.textContent = value;
  return node.innerHTML;
}

async function requestReset() {
  elements.reset_message.textContent = "Sending reset instructions...";
  try {
    const data = await api("/password-reset/", { method: "POST", body: JSON.stringify({ email: elements.reset_email.value.trim() }) });
    elements.reset_message.textContent = data.detail;
  } catch (error) {
    elements.reset_message.textContent = error.message;
  }
}

async function confirmReset(uid, token) {
  elements.reset_message.textContent = "Updating password...";
  try {
    const data = await api("/password-reset/confirm/", { method: "POST", body: JSON.stringify({ uid, token, new_password: elements.reset_password.value }) });
    elements.reset_message.textContent = data.detail;
  } catch (error) {
    elements.reset_message.textContent = error.message;
  }
}

elements.auth_button.addEventListener("click", () => {
  if (state.token) {
    // Invalidate token on server then clear client state
    api("/logout/", { method: "POST" }).catch(() => {}).finally(() => {
      state.token = "";
      state.username = "";
      localStorage.removeItem("lingo_token");
      localStorage.removeItem("lingo_username");
      elements.username.value = "";
      elements.password.value = "";
      elements.email.value = "";
      updateAccount();
    });
  } else {
    setAuthMode("login");
    showScreen("auth");
  }
});
elements.home_button.addEventListener("click", () => showScreen("translator"));
elements.auth_mode.addEventListener("click", () => setAuthMode(state.mode === "login" ? "register" : "login"));
elements.auth_submit.addEventListener("click", authenticate);
elements.forgot_button.addEventListener("click", () => showScreen("reset"));
elements.reset_back.addEventListener("click", () => showScreen("translator"));
elements.reset_request_button.addEventListener("click", requestReset);
elements.translate_button.addEventListener("click", translate);
elements.swap_button.addEventListener("click", () => { const source = elements.source.value; elements.source.value = elements.target.value; elements.target.value = source; });
elements.source_text.addEventListener("input", () => { elements.counter.textContent = `${elements.source_text.value.length} / 5,000`; });
elements.copy_button.addEventListener("click", async () => { await navigator.clipboard.writeText(elements.result.textContent); elements.copy_button.textContent = "Copied"; });
elements.close_history.addEventListener("click", () => { elements.history_section.hidden = true; });
elements.history_list.addEventListener("click", (event) => { const button = event.target.closest(".delete-history"); if (button) deleteHistory(button.dataset.id); });

const params = new URLSearchParams(location.search);
const resetUid = params.get("uid");
const resetToken = params.get("token");
if (resetUid && resetToken) {
  elements.reset_request.hidden = true;
  elements.reset_confirm.hidden = false;
  elements.reset_confirm_button.addEventListener("click", () => confirmReset(resetUid, resetToken));
  showScreen("reset");
}

updateAccount();
loadLanguages();
if (state.token) loadHistory();
