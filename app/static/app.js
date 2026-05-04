const API_URL = "/api/sessions";
let currentSessionId = null;

// --- API calls ---

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: "Unknown error" }));
        throw new Error(error.detail || `HTTP ${response.status}`);
    }
    if (response.status === 204) return null;
    return response.json();
}

async function fetchSessions() {
    const data = await apiRequest(API_URL);
    return data.sessions;
}

async function fetchSessionHistory(sessionId) {
    return apiRequest(`${API_URL}/${sessionId}`);
}

async function apiCreateSession(title, modelName) {
    return apiRequest(API_URL, {
        method: "POST",
        body: JSON.stringify({ title, model_name: modelName }),
    });
}

async function apiSendMessage(sessionId, content) {
    return apiRequest(`${API_URL}/${sessionId}/messages`, {
        method: "POST",
        body: JSON.stringify({ content }),
    });
}

async function apiDeleteSession(sessionId) {
    return apiRequest(`${API_URL}/${sessionId}`, { method: "DELETE" });
}

// --- UI rendering ---

function renderSessionList(sessions) {
    const list = document.getElementById("sessionList");
    if (sessions.length === 0) {
        list.innerHTML = '<div class="loading">No sessions yet</div>';
        return;
    }
    list.innerHTML = sessions
        .map(
            (s) => `
        <div class="session-item ${s.id === currentSessionId ? "active" : ""}"
             onclick="selectSession('${s.id}')">
            <div class="session-info">
                <div class="session-title">${escapeHtml(s.title)}</div>
                <div class="session-meta">${s.model_name} · ${s.message_count} msgs · $${s.total_cost.toFixed(6)}</div>
            </div>
            <button class="delete-btn" onclick="event.stopPropagation(); deleteSession('${s.id}')" title="Delete">×</button>
        </div>
    `
        )
        .join("");
}

function renderMessages(history) {
    const chatHeader = document.getElementById("chatHeader");
    const chatTitle = document.getElementById("chatTitle");
    const chatModel = document.getElementById("chatModel");
    const emptyState = document.getElementById("emptyState");
    const messagesArea = document.getElementById("messages");
    const inputArea = document.getElementById("inputArea");
    const costSummary = document.getElementById("costSummary");
    const totalCost = document.getElementById("totalCost");
    const totalTokens = document.getElementById("totalTokens");
    const messageList = document.getElementById("messageList");

    chatHeader.style.display = "flex";
    emptyState.style.display = "none";
    messagesArea.style.display = "block";
    inputArea.style.display = "block";

    chatTitle.textContent = history.title;
    chatModel.textContent = history.model_name;

    if (history.messages.length > 0) {
        costSummary.style.display = "flex";
        totalCost.textContent = `$${history.total_cost.toFixed(6)}`;
        totalTokens.textContent = history.total_tokens.toLocaleString();
    } else {
        costSummary.style.display = "none";
    }

    messageList.innerHTML = history.messages
        .map(
            (m) => `
        <div class="message ${m.role}">
            <div class="message-role">${m.role}</div>
            <div class="message-content">${escapeHtml(m.content)}</div>
            ${
                m.role === "assistant" && m.prompt_tokens != null
                    ? `<div class="message-meta">
                        Prompt: ${m.prompt_tokens} · Completion: ${m.completion_tokens} · Cost: $${(m.cost || 0).toFixed(6)}
                       </div>`
                    : ""
            }
        </div>
    `
        )
        .join("");

    messagesArea.scrollTop = messagesArea.scrollHeight;
}

function showEmptyState() {
    document.getElementById("chatHeader").style.display = "none";
    document.getElementById("emptyState").style.display = "flex";
    document.getElementById("messages").style.display = "none";
    document.getElementById("inputArea").style.display = "none";
}

// --- Actions ---

async function loadSessions() {
    try {
        const sessions = await fetchSessions();
        renderSessionList(sessions);
    } catch (err) {
        console.error("Failed to load sessions:", err);
    }
}

async function selectSession(sessionId) {
    currentSessionId = sessionId;
    try {
        const history = await fetchSessionHistory(sessionId);
        renderMessages(history);
        await loadSessions();
    } catch (err) {
        alert("Error loading session: " + err.message);
    }
}

async function createSession() {
    const title = document.getElementById("sessionTitle").value.trim();
    const modelName = document.getElementById("modelSelect").value;

    if (!title) {
        alert("Please enter a title");
        return;
    }

    try {
        const session = await apiCreateSession(title, modelName);
        closeModal();
        document.getElementById("sessionTitle").value = "";
        await loadSessions();
        await selectSession(session.id);
    } catch (err) {
        alert("Error creating session: " + err.message);
    }
}

async function sendMessage() {
    const input = document.getElementById("messageInput");
    const sendBtn = document.getElementById("sendBtn");
    const content = input.value.trim();

    if (!content || !currentSessionId) return;

    input.value = "";
    input.style.height = "48px";
    sendBtn.disabled = true;

    const messageList = document.getElementById("messageList");
    messageList.innerHTML += `
        <div class="message user">
            <div class="message-role">user</div>
            <div class="message-content">${escapeHtml(content)}</div>
        </div>
    `;

    const typingIndicator = document.getElementById("typingIndicator");
    typingIndicator.style.display = "block";

    const messagesArea = document.getElementById("messages");
    messagesArea.scrollTop = messagesArea.scrollHeight;

    try {
        await apiSendMessage(currentSessionId, content);
        const history = await fetchSessionHistory(currentSessionId);
        renderMessages(history);
        await loadSessions();
    } catch (err) {
        alert("Error sending message: " + err.message);
    } finally {
        typingIndicator.style.display = "none";
        sendBtn.disabled = false;
        document.getElementById("messageInput").focus();
    }
}

async function deleteSession(sessionId) {
    if (!confirm("Delete this session?")) return;

    try {
        await apiDeleteSession(sessionId);
        if (currentSessionId === sessionId) {
            currentSessionId = null;
            showEmptyState();
        }
        await loadSessions();
    } catch (err) {
        alert("Error deleting session: " + err.message);
    }
}

// --- Modal ---

function openModal() {
    document.getElementById("modal").classList.add("active");
    document.getElementById("sessionTitle").focus();
}

function closeModal() {
    document.getElementById("modal").classList.remove("active");
}

// --- Helpers ---

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Auto-resize textarea
document.addEventListener("DOMContentLoaded", () => {
    const textarea = document.getElementById("messageInput");
    textarea.addEventListener("input", () => {
        textarea.style.height = "48px";
        textarea.style.height = Math.min(textarea.scrollHeight, 150) + "px";
    });

    loadSessions();
});
