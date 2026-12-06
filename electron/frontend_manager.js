const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const net = require("net");

const PROJECT_ROOT = path.resolve(__dirname, "..");

const FRONTEND_DIR = path.join(
    PROJECT_ROOT,
    "frontend"
);

const NEXT_PATH = path.join(
    FRONTEND_DIR,
    "node_modules",
    "next",
    "dist",
    "bin",
    "next"
);

const CACHE_DIR = path.join(PROJECT_ROOT, ".cache");

const TEMP_DIR = path.join(CACHE_DIR, "temp");

const NPM_CACHE = path.join(CACHE_DIR, "npm");

const FRONTEND_HOST = "localhost";

const FRONTEND_PORT = 3000;

let frontendProcess = null;


// ========================================
// PORT CHECK
// ========================================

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

        server.listen(
            FRONTEND_PORT,
            FRONTEND_HOST,
            () => {
                server.close(() => resolve(false));
            }
        );

    });

}


// ========================================
// START FRONTEND
// ========================================

async function startFrontend() {

    if (frontendProcess) {

        return;

    }

    if (!fs.existsSync(NEXT_PATH)) {

        throw new Error(
            `Next.js installation not found: ${NEXT_PATH}`
        );

    }

    if (await isPortInUse()) {

        throw new Error(
            "Port 3000 is already in use. Stop the existing frontend."
        );

    }

    fs.mkdirSync(TEMP_DIR, { recursive: true });

    fs.mkdirSync(NPM_CACHE, { recursive: true });

    console.log("[Charlie] Starting Next.js frontend...");

    frontendProcess = spawn(
        process.execPath,
        [
            NEXT_PATH,
            "dev",
            "--hostname",
            FRONTEND_HOST,
            "--port",
            String(FRONTEND_PORT)
        ],
        {
            cwd: FRONTEND_DIR,

            windowsHide: true,

            env: {
                ...process.env,

                ELECTRON_RUN_AS_NODE: "1",

                TEMP: TEMP_DIR,

                TMP: TEMP_DIR,

                npm_config_cache: NPM_CACHE,

                NEXT_TELEMETRY_DISABLED: "1"
            },

            stdio: ["ignore", "pipe", "pipe"]
        }
    );

    frontendProcess.stdout.on("data", (data) => {

        console.log(
            `[Frontend] ${data.toString().trim()}`
        );

    });

    frontendProcess.stderr.on("data", (data) => {

        console.log(
            `[Frontend] ${data.toString().trim()}`
        );

    });

    frontendProcess.on("error", (error) => {

        console.error(
            "[Frontend Error]",
            error.message
        );

        frontendProcess = null;

    });

    frontendProcess.on("exit", (code) => {

        console.log(
            `[Frontend] Process exited: ${code}`
        );

        frontendProcess = null;

    });

}


// ========================================
// WAIT FOR FRONTEND
// ========================================

async function waitForFrontend(timeout = 120000) {

    const startTime = Date.now();

    while (Date.now() - startTime < timeout) {

        if (!frontendProcess) {

            throw new Error(
                "Frontend process stopped unexpectedly."
            );

        }

        try {

            const response = await fetch(
                `http://${FRONTEND_HOST}:${FRONTEND_PORT}`,
                {
                    signal: AbortSignal.timeout(5000)
                }
            );

            if (response.ok && frontendProcess) {

                console.log("[Charlie] Frontend is ready!");

                return true;

            }

        } catch {

            // Frontend is still starting.

        }

        await new Promise(
            resolve => setTimeout(resolve, 1000)
        );

    }

    throw new Error("Frontend startup timed out.");

}


// ========================================
// STOP FRONTEND
// ========================================

function stopFrontend() {

    if (!frontendProcess || !frontendProcess.pid) {

        return;

    }

    console.log("[Charlie] Stopping Next.js frontend...");

    const pid = frontendProcess.pid;

    const killer = spawn(
        "taskkill.exe",
        [
            "/PID",
            String(pid),
            "/T",
            "/F"
        ],
        {
            windowsHide: true,
            stdio: "ignore"
        }
    );

    killer.on("error", (error) => {

        console.error(
            "[Frontend Shutdown Error]",
            error.message
        );

    });

}


module.exports = {
    startFrontend,
    waitForFrontend,
    stopFrontend
};