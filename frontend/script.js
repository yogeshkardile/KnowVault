const API_URL = "http://127.0.0.1:8000";

// DOM Elements
const backendIndicator = document.getElementById("backend-indicator");
const backendStatusText = document.getElementById("backend-status-text");

const fileInput = document.getElementById("file-input");
const uploadBtn = document.getElementById("upload-btn");
const uploadStatus = document.getElementById("upload-status");
const documentList = document.getElementById("document-list");

const chatForm = document.getElementById("chat-form");
const queryInput = document.getElementById("query-input");
const sendBtn = document.getElementById("send-btn");
const chatMessages = document.getElementById("chat-messages");

let backendConnected = false;
let isUploading = false;
let isChatting = false;


// --------------------------------
// Backend Connection Management
// --------------------------------

function markBackendConnected() {
    backendConnected = true;

    backendIndicator.className = "status-dot connected";
    backendStatusText.textContent = "Backend connected";

    updateButtonStates();
}

function markBackendDisconnected() {
    backendConnected = false;

    backendIndicator.className = "status-dot disconnected";
    backendStatusText.textContent = "Backend disconnected";

    updateButtonStates();
}

async function checkBackendConnection() {
    backendIndicator.className = "status-dot checking";
    backendStatusText.textContent = "Checking backend...";

    try {
        const response = await fetch(`${API_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend health check failed");
        }

        const data = await response.json();

        if (data.status !== "healthy") {
            throw new Error("Backend is unhealthy");
        }

        markBackendConnected();

    } catch (error) {
        markBackendDisconnected();
    }
}


// Check once when frontend loads
checkBackendConnection();

// Check when user returns to the browser tab
document.addEventListener("visibilitychange", () => {
    if (!document.hidden) {
        checkBackendConnection();
    }
});

// Check when browser reconnects
window.addEventListener("online", checkBackendConnection);

// Update status when browser goes offline
window.addEventListener("offline", markBackendDisconnected);


// --------------------------------
// API Request Helper
// --------------------------------

async function apiFetch(url, options = {}) {
    try {
        const response = await fetch(url, options);

        // A server response means the backend is reachable,
        // even if the response contains an HTTP error.
        markBackendConnected();

        return response;

    } catch (error) {
        // Network failure or unreachable backend
        markBackendDisconnected();

        throw error;
    }
}


// --------------------------------
// Button State Management
// --------------------------------

function updateButtonStates() {
    uploadBtn.disabled =
        !backendConnected ||
        isUploading ||
        fileInput.files.length === 0;

    sendBtn.disabled =
        !backendConnected ||
        isChatting ||
        !queryInput.value.trim();
}


// --------------------------------
// File Selection
// --------------------------------

fileInput.addEventListener("change", () => {
    if (fileInput.files.length > 0) {
        uploadStatus.textContent =
            `${fileInput.files.length} file(s) selected`;

        uploadStatus.className = "status-message";
    } else {
        uploadStatus.textContent = "";
    }

    updateButtonStates();
});


// --------------------------------
// Upload Documents
// --------------------------------

uploadBtn.addEventListener("click", async () => {

    if (!backendConnected || isUploading) {
        return;
    }

    const files = fileInput.files;

    if (!files.length) {
        return;
    }

    const formData = new FormData();

    for (const file of files) {
        formData.append("files", file);
    }

    isUploading = true;
    updateButtonStates();

    uploadStatus.textContent = "Uploading and processing PDFs...";
    uploadStatus.className = "status-message loading";

    try {
        const response = await apiFetch(`${API_URL}/api/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        uploadStatus.textContent =
            `Successfully processed ${data.total_documents} document(s).`;

        uploadStatus.className = "status-message success";

        // Display uploaded documents
        data.documents.forEach(uploadedDocument => {
            addDocumentToList(uploadedDocument);
        });

        fileInput.value = "";

    } catch (error) {
        uploadStatus.textContent = error.message;
        uploadStatus.className = "status-message error";

    } finally {
        isUploading = false;
        updateButtonStates();
    }
});


// --------------------------------
// Display Uploaded Documents
// --------------------------------

function addDocumentToList(uploadedDocument) {

    const emptyText = documentList.querySelector(".empty-text");

    if (emptyText) {
        emptyText.remove();
    }

    const item = document.createElement("div");
    item.className = "document-item";

    const name = document.createElement("strong");
    name.textContent = uploadedDocument.filename;

    const details = document.createElement("small");
    details.textContent =
        `${uploadedDocument.pages} pages · ${uploadedDocument.chunks} chunks`;

    item.appendChild(name);
    item.appendChild(details);

    documentList.appendChild(item);
}


// --------------------------------
// Add Chat Message
// --------------------------------

function addMessage(text, sender, sources = []) {

    const message = document.createElement("div");
    message.className = `message ${sender}`;

    const label = document.createElement("span");
    label.className = "message-label";
    label.textContent = sender === "user" ? "You" : "KnowVault";

    const answer = document.createElement("div");
    answer.className = "answer-text";
    answer.textContent = text;

    message.appendChild(label);
    message.appendChild(answer);

    // Display source references
    if (sources.length > 0) {

        const sourcesContainer = document.createElement("div");
        sourcesContainer.className = "sources";

        const heading = document.createElement("h4");
        heading.textContent = "Sources";

        sourcesContainer.appendChild(heading);

        sources.forEach(source => {

            const sourceItem = document.createElement("div");
            sourceItem.className = "source-item";

            sourceItem.textContent =
                `${source.reference}: ${source.source} ` +
                `(Page ${source.page}, Chunk ${source.chunk_id})`;

            sourcesContainer.appendChild(sourceItem);
        });

        message.appendChild(sourcesContainer);
    }

    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// --------------------------------
// Chat with Documents
// --------------------------------

chatForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    if (!backendConnected || isChatting) {
        return;
    }

    const query = queryInput.value.trim();

    if (!query) {
        return;
    }

    addMessage(query, "user");

    queryInput.value = "";

    isChatting = true;
    updateButtonStates();

    try {
        const response = await apiFetch(`${API_URL}/api/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                query: query,
                top_k: 5
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Failed to generate answer");
        }

        addMessage(
            data.answer,
            "assistant",
            data.sources || []
        );

    } catch (error) {

        const errorMessage = document.createElement("div");
        errorMessage.className = "message error";

        const label = document.createElement("span");
        label.className = "message-label";
        label.textContent = "Error";

        const messageText = document.createElement("div");
        messageText.textContent = error.message;

        errorMessage.appendChild(label);
        errorMessage.appendChild(messageText);

        chatMessages.appendChild(errorMessage);
        chatMessages.scrollTop = chatMessages.scrollHeight;

    } finally {
        isChatting = false;
        updateButtonStates();
    }
});


// --------------------------------
// Update Send Button While Typing
// --------------------------------

queryInput.addEventListener("input", updateButtonStates);
