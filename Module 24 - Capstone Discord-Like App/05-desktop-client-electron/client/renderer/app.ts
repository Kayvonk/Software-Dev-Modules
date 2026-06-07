declare const window: Window & {
  api: { getApiBase: () => string; getWsBase: () => string };
};

const API = window.api.getApiBase();
const WS_BASE = window.api.getWsBase();

let token: string | null = null;
let currentUser: { id: number; username: string } | null = null;
let currentChannelId: number | null = null;
let ws: WebSocket | null = null;

// ── DOM References ────────────────────────────────────────────────────────────
const loginScreen = document.getElementById("login-screen")!;
const appScreen = document.getElementById("app-screen")!;
const authError = document.getElementById("auth-error")!;
const emailInput = document.getElementById("email") as HTMLInputElement;
const passwordInput = document.getElementById("password") as HTMLInputElement;
const usernameInput = document.getElementById("username") as HTMLInputElement;
const loginBtn = document.getElementById("login-btn")!;
const registerBtn = document.getElementById("register-btn")!;
const showRegisterBtn = document.getElementById("show-register-btn")!;
const logoutBtn = document.getElementById("logout-btn")!;
const loggedInUser = document.getElementById("logged-in-user")!;
const channelList = document.getElementById("channel-list")!;
const currentChannelName = document.getElementById("current-channel-name")!;
const messagesDiv = document.getElementById("messages")!;
const messageInput = document.getElementById("message-input") as HTMLInputElement;
const sendBtn = document.getElementById("send-btn") as HTMLButtonElement;

// ── Auth ──────────────────────────────────────────────────────────────────────
showRegisterBtn.addEventListener("click", () => {
  document.getElementById("register-fields")!.classList.toggle("hidden");
});

loginBtn.addEventListener("click", async () => {
  const res = await fetch(`${API}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: emailInput.value, password: passwordInput.value }),
  });
  if (!res.ok) {
    showError((await res.json()).detail || "Login failed");
    return;
  }
  const data = await res.json();
  handleLoginSuccess(data);
});

registerBtn.addEventListener("click", async () => {
  const res = await fetch(`${API}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: usernameInput.value,
      email: emailInput.value,
      password: passwordInput.value,
    }),
  });
  if (!res.ok) {
    showError((await res.json()).detail || "Registration failed");
    return;
  }
  const data = await res.json();
  handleLoginSuccess(data);
});

function handleLoginSuccess(data: { access_token: string; user_id: number; username: string }) {
  token = data.access_token;
  currentUser = { id: data.user_id, username: data.username };
  loginScreen.classList.add("hidden");
  appScreen.classList.remove("hidden");
  loggedInUser.textContent = currentUser.username;
  connectWebSocket();
  loadChannels();
}

logoutBtn.addEventListener("click", () => {
  token = null;
  currentUser = null;
  if (ws) ws.close();
  appScreen.classList.add("hidden");
  loginScreen.classList.remove("hidden");
  channelList.innerHTML = "";
  messagesDiv.innerHTML = "";
});

function showError(msg: string) {
  authError.textContent = msg;
  authError.classList.remove("hidden");
  setTimeout(() => authError.classList.add("hidden"), 4000);
}

// ── WebSocket ─────────────────────────────────────────────────────────────────
function connectWebSocket() {
  ws = new WebSocket(`${WS_BASE}/ws?token=${token}`);

  ws.onopen = () => console.log("WebSocket connected");
  ws.onclose = () => console.log("WebSocket disconnected");
  ws.onerror = (e) => console.error("WebSocket error", e);

  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === "new_message" && msg.channel_id === currentChannelId) {
      appendMessage(msg.username, msg.content, msg.created_at);
    }
  };
}

// ── Channels ──────────────────────────────────────────────────────────────────
async function loadChannels() {
  const res = await fetch(`${API}/channels`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) return;
  const channels: { id: number; name: string }[] = await res.json();

  channelList.innerHTML = "";
  channels.forEach((ch) => {
    const li = document.createElement("li");
    li.textContent = `# ${ch.name}`;
    li.dataset.id = String(ch.id);
    li.addEventListener("click", () => selectChannel(ch.id, ch.name, li));
    channelList.appendChild(li);
  });
}

async function selectChannel(id: number, name: string, li: HTMLElement) {
  currentChannelId = id;
  currentChannelName.textContent = `# ${name}`;
  messageInput.disabled = false;
  sendBtn.disabled = false;
  messageInput.placeholder = `Message #${name}...`;

  channelList.querySelectorAll("li").forEach((el) => el.classList.remove("active"));
  li.classList.add("active");

  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: "join", channel_id: id }));
  }

  await loadMessages(id);
}

// ── Messages ──────────────────────────────────────────────────────────────────
async function loadMessages(channelId: number) {
  const res = await fetch(`${API}/channels/${channelId}/messages?limit=50`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) return;
  const messages: { username: string; content: string; created_at: string }[] = await res.json();

  messagesDiv.innerHTML = "";
  messages.forEach((m) => appendMessage(m.username, m.content, m.created_at));
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function appendMessage(username: string, content: string, createdAt: string) {
  const div = document.createElement("div");
  div.className = "message";

  const time = new Date(createdAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  div.innerHTML = `
    <span class="author">${username}</span>
    <span class="content">${escapeHtml(content)}</span>
    <span class="time">${time}</span>
  `;
  messagesDiv.appendChild(div);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function sendMessage() {
  const content = messageInput.value.trim();
  if (!content || currentChannelId === null) return;
  messageInput.value = "";

  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: "message", channel_id: currentChannelId, content }));
  } else {
    await fetch(`${API}/channels/${currentChannelId}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ content }),
    });
    await loadMessages(currentChannelId);
  }
}

sendBtn.addEventListener("click", sendMessage);
messageInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});
