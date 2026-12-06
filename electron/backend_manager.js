const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const net = require("net");

const PROJECT_ROOT = path.resolve(__dirname, "..");

const BACKEND_DIR = path.join(PROJECT_ROOT, "backend");

const PYTHON_PATH = path.join(
    BACKEND_DIR,
    ".venv",
    "Scripts",
    "python.exe"
);

const CACHE_DIR = path.join(PROJECT_ROOT, ".cache");
const TEMP_DIR = path.join(CACHE_DIR, "temp");
const PIP_CACHE = path.join(CACHE_DIR, "pip");

const BACKEND_HOST = "127.0.0.1";
const BACKEND_PORT = 8000;

let backendProcess = null;

function isPortInUse() {
    return new Promise((resolve, reject) => {
        const server = net.createServer();

        server.once("error", (error) => {
            if (error.code === "EADDRINUSE") {
                resolve(true);
            } else {
                reject(error);
            }
        });

        server.listen(BACKEND_PORT, BACKEND_HOST, () => {
            server.close(() => resolve(false));
        });
    });
}

async function startBackend() {

    if (backendProcess) {
        return;
    }

    if (!fs.existsSync(PYTHON_PATH)) {
        throw new Error(
            `Python environment not found: ${PYTHON_PATH}`
        );
    }

    if (await isPortInUse()) {
        throw new Error(
            "Port 8000 is already in use. Stop the existing backend."
        );
    }

    fs.mkdirSync(TEMP_DIR, { recursive: true });
    fs.mkdirSync(PIP_CACHE, { recursive: true });

    console.log("[Charlie] Starting Python backend...");

    backendProcess = spawn(
        PYTHON_PATH,
        [
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            BACKEND_HOST,
            "--port",
            String(BACKEND_PORT)
        ],
        {
            cwd: BACKEND_DIR,

            windowsHide: true,

            env: {
                ...process.env,
                TEMP: TEMP_DIR,
                TMP: TEMP_DIR,
                PIP_CACHE_DIR: PIP_CACHE,
                PYTHONUNBUFFERED: "1"
            },

            stdio: ["ignore", "pipe", "pipe"]
        }
    );

    backendProcess.stdout.on("data", (data) => {
        console.log(`[Backend] ${data.toString().trim()}`);
    });

    backendProcess.stderr.on("data", (data) => {
        console.log(`[Backend] ${data.toString().trim()}`);
    });

    backendProcess.on("error", (error) => {
        console.error("[Backend Error]", error.message);
        backendProcess = null;
    });

    backendProcess.on("exit", (code) => {
        console.log(`[Backend] Process exited: ${code}`);
        backendProcess = null;
    });
}

async function waitForBackend(timeout = 30000) {

    const startTime = Date.now();

    while (Date.now() - startTime < timeout) {

        if (!backendProcess) {
            throw new Error("Backend process stopped.");
        }

        try {

            const response = await fetch(
                `http://${BACKEND_HOST}:${BACKEND_PORT}/openapi.json`,
                {
                    signal: AbortSignal.timeout(1000)
                }
            );

            if (response.ok && backendProcess) {
                console.log("[Charlie] Backend is ready!");
                return true;
            }

        } catch {
            // Backend is still starting.
        }

        await new Promise(resolve => setTimeout(resolve, 1000));
    }

    throw new Error("Backend startup timed out.");
}

function stopBackend() {

    if (backendProcess) {

        console.log("[Charlie] Stopping Python backend...");

        backendProcess.kill();

    }
}

module.exports = {
    startBackend,
    waitForBackend,
    stopBackend
};