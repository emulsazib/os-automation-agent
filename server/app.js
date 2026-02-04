const express = require("express");
const http = require("http");
const socketIO = require("socket.io");
const path = require("path");
const helmet = require("helmet");
const cors = require("cors");
const session = require("express-session");
const { spawn, exec } = require("child_process");
require("dotenv").config();

const app = express();
const server = http.createServer(app);
const io = socketIO(server, {
  cors: {
    origin: process.env.CLIENT_URL || "http://localhost:3000",
    methods: ["GET", "POST"],
  },
});

app.use(
  helmet({
    contentSecurityPolicy: false,
  })
);
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, "../public")));

app.use(
  session({
    secret: process.env.SESSION_SECRET || "change-me",
    resave: false,
    saveUninitialized: true,
    cookie: { secure: process.env.NODE_ENV === "production" },
  })
);

const chatSessions = new Map();

app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "../public/index.html"));
});

app.use("/api", require("./routes/api"));

io.on("connection", (socket) => {
  chatSessions.set(socket.id, {
    history: [],
    provider: "openai",
    createdAt: new Date(),
  });

  socket.on("chat_message", async (data) => {
    try {
      const { message, provider } = data;
      const session = chatSessions.get(socket.id);
      session.history.push({
        role: "user",
        content: message,
        timestamp: new Date(),
      });

      socket.emit("message_received", {
        role: "user",
        content: message,
        timestamp: new Date(),
      });

      const response = await callPythonAgent(message, provider);
      session.history.push({
        role: "assistant",
        content: response,
        timestamp: new Date(),
      });

      socket.emit("agent_response", {
        role: "assistant",
        content: response,
        timestamp: new Date(),
      });
    } catch (error) {
      socket.emit("error", {
        message: "Failed to process your request",
        error: error.message,
      });
    }
  });

  socket.on("execute_command", async (data) => {
    try {
      const { command, requireApproval } = data;
      if (requireApproval) {
        socket.emit("approval_request", {
          command,
          message: "🛑 This command requires your approval",
        });
      } else {
        const result = await executeCommand(command);
        socket.emit("command_result", result);
      }
    } catch (error) {
      socket.emit("error", { message: error.message });
    }
  });

  socket.on("approval_response", async (data) => {
    try {
      const { approved, command } = data;
      if (approved) {
        const result = await executeCommand(command);
        socket.emit("command_result", result);
      } else {
        socket.emit("command_cancelled", {
          message: "Command execution cancelled by user",
        });
      }
    } catch (error) {
      socket.emit("error", { message: error.message });
    }
  });

  socket.on("scan_malware", async (data) => {
    try {
      const { path: scanPath } = data;
      const result = await callPythonAgent(
        `Scan ${scanPath} for malware`,
        "openai"
      );
      socket.emit("scan_result", result);
    } catch (error) {
      socket.emit("error", { message: error.message });
    }
  });

  socket.on("disconnect", () => {
    chatSessions.delete(socket.id);
  });
});

function callPythonAgent(message, provider = "openai") {
  return new Promise((resolve, reject) => {
    const pythonProcess = spawn("python", [
      "main.py",
      "--provider",
      provider,
      "--message",
      message,
      "--web-mode",
    ]);

    let output = "";
    let error = "";

    pythonProcess.stdout.on("data", (data) => {
      output += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      error += data.toString();
    });

    pythonProcess.on("close", (code) => {
      if (code === 0) {
        resolve(output.trim());
      } else {
        reject(new Error(error || "Python process failed"));
      }
    });

    setTimeout(() => {
      pythonProcess.kill();
      reject(new Error("Request timeout"));
    }, 30000);
  });
}

function executeCommand(command) {
  return new Promise((resolve) => {
    exec(command, { timeout: 10000 }, (error, stdout, stderr) => {
      if (error) {
        resolve({
          success: false,
          error: error.message,
          stderr: stderr,
        });
      } else {
        resolve({
          success: true,
          stdout: stdout,
          stderr: stderr,
        });
      }
    });
  });
}

const PORT = process.env.PORT || 3000;
server.listen(PORT, () => {
  console.log(`🚀 Server running on http://localhost:${PORT}`);
});

module.exports = { app, io };
