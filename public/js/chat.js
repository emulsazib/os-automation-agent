class ChatManager {
  constructor() {
    this.socket = io();
    this.messagesArea = document.getElementById("messagesArea");
    this.messageInput = document.getElementById("messageInput");
    this.sendBtn = document.getElementById("sendBtn");
    this.charCount = document.getElementById("charCount");
    this.init();
  }

  init() {
    this.socket.on("connect", () => this.showStatus("Connected", "success"));
    this.socket.on("disconnect", () => this.showStatus("Disconnected", "error"));
    this.socket.on("message_received", (data) => {
      this.addMessage(data.content, "user", data.timestamp);
    });
    this.socket.on("agent_response", (data) => {
      this.addMessage(data.content, "assistant", data.timestamp);
    });
    this.socket.on("approval_request", (data) => {
      this.showApprovalModal(data.command, data.message);
    });
    this.socket.on("error", (data) => {
      this.showError(data.message);
    });

    this.sendBtn.addEventListener("click", () => this.sendMessage());
    this.messageInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });
    this.messageInput.addEventListener("input", () => {
      this.updateCharCount();
      this.autoResize();
    });

    document.querySelectorAll(".quick-action").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        const action = e.currentTarget.dataset.action;
        this.handleQuickAction(action);
      });
    });
  }

  sendMessage() {
    const message = this.messageInput.value.trim();
    if (!message) return;

    const welcome = this.messagesArea.querySelector(".welcome-message");
    if (welcome) welcome.remove();

    this.socket.emit("chat_message", {
      message: message,
      provider: this.getSelectedProvider(),
    });

    this.messageInput.value = "";
    this.updateCharCount();
    this.autoResize();
  }

  addMessage(content, role, timestamp) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${role}`;

    const avatar = document.createElement("img");
    avatar.src =
      role === "user"
        ? "https://api.dicebear.com/7.x/avataaars/svg?seed=User"
        : "https://api.dicebear.com/7.x/bottts/svg?seed=AI";
    avatar.className = "message-avatar";

    const contentDiv = document.createElement("div");
    contentDiv.className = "message-content";

    if (role === "assistant") {
      contentDiv.innerHTML = marked.parse(content);
      contentDiv.querySelectorAll("pre code").forEach((block) => {
        hljs.highlightElement(block);
      });
    } else {
      contentDiv.textContent = content;
    }

    const timeDiv = document.createElement("div");
    timeDiv.className = "message-time";
    timeDiv.textContent = this.formatTime(timestamp);

    messageDiv.appendChild(avatar);
    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper";
    wrapper.appendChild(contentDiv);
    wrapper.appendChild(timeDiv);
    messageDiv.appendChild(wrapper);

    this.messagesArea.appendChild(messageDiv);
    this.scrollToBottom();
  }

  handleQuickAction(action) {
    const actions = {
      "list-files": "List all files in the current directory",
      "scan-malware": "Scan my Documents folder for malware",
      "check-integrity": "Check file integrity in the current directory",
      "system-info": "Show me system information",
    };
    const message = actions[action];
    if (message) {
      this.messageInput.value = message;
      this.sendMessage();
    }
  }

  showApprovalModal(command, message) {
    const modal = document.getElementById("approvalModal");
    const commandPreview = document.getElementById("commandPreview");
    const approveBtn = document.getElementById("approveBtn");
    const denyBtn = document.getElementById("denyBtn");

    commandPreview.textContent = command;
    modal.classList.add("active");

    approveBtn.onclick = () => {
      this.socket.emit("approval_response", { approved: true, command });
      modal.classList.remove("active");
    };

    denyBtn.onclick = () => {
      this.socket.emit("approval_response", { approved: false, command });
      modal.classList.remove("active");
    };
  }

  showError(message) {
    this.addMessage(`❌ Error: ${message}`, "assistant", new Date());
  }

  showStatus(message, type) {
    console.log(`[${type}] ${message}`);
  }

  updateCharCount() {
    const count = this.messageInput.value.length;
    this.charCount.textContent = count;
    this.charCount.style.color =
      count > 3000 ? "var(--danger)" : "var(--text-tertiary)";
  }

  autoResize() {
    this.messageInput.style.height = "auto";
    this.messageInput.style.height = `${this.messageInput.scrollHeight}px`;
  }

  scrollToBottom() {
    this.messagesArea.scrollTop = this.messagesArea.scrollHeight;
  }

  formatTime(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  getSelectedProvider() {
    const select = document.getElementById("providerSelect");
    return select ? select.value : "openai";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.chatManager = new ChatManager();
});
