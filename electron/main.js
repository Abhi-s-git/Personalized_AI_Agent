const {
    app,
    BrowserWindow,
    session,
    dialog
} = require("electron");

const path = require("path");
const fs = require("fs");

const {
    startBackend,
    waitForBackend,
    stopBackend
} = require("./backend_manager");

const {
    startFrontend,
    waitForFrontend,
    stopFrontend
} = require("./frontend_manager");

const {
    createTray,
    destroyTray
} = require("./tray");


// ========================================
// E DRIVE APPLICATION STORAGE
// ========================================

const dataPath = path.join(__dirname, "app_data");

const sessionPath = path.join(dataPath, "session");

const crashPath = path.join(dataPath, "crashes");

fs.mkdirSync(dataPath, { recursive: true });

fs.mkdirSync(sessionPath, { recursive: true });

fs.mkdirSync(crashPath, { recursive: true });

app.setPath("userData", dataPath);

app.setPath("sessionData", sessionPath);

app.setPath("crashDumps", crashPath);


// ========================================
// APPLICATION STATE
// ========================================

let mainWindow = null;

let isQuitting = false;


// ========================================
// SHOW APPLICATION
// ========================================

function showWindow() {

    if (!mainWindow || mainWindow.isDestroyed()) {

        createWindow();

        return;

    }

    if (mainWindow.isMinimized()) {

        mainWindow.restore();

    }

    mainWindow.show();

    mainWindow.focus();

}


// ========================================
// EXIT APPLICATION
// ========================================

function exitApplication() {

    console.log("[Charlie] Exit requested.");

    isQuitting = true;

    app.quit();

}


// ========================================
// CREATE APPLICATION WINDOW
// ========================================

function createWindow() {

    mainWindow = new BrowserWindow({

        width: 1400,

        height: 900,

        minWidth: 900,

        minHeight: 600,

        title: "Agent Charlie",

        backgroundColor: "#0a0a0a",

        autoHideMenuBar: true,

        webPreferences: {

            preload: path.join(__dirname, "preload.js"),

            nodeIntegration: false,

            contextIsolation: true,

            sandbox: true

        }

    });

    mainWindow.webContents.on(
        "will-navigate",
        (event, url) => {

            if (
                new URL(url).origin !==
                "http://localhost:3000"
            ) {

                event.preventDefault();

            }

        }
    );

    mainWindow.webContents.setWindowOpenHandler(() => {

        return { action: "deny" };

    });

    mainWindow.loadURL("http://localhost:3000")
        .catch((error) => {

            console.error(
                "[Frontend Connection Error]",
                error
            );

        });


    // Hide Charlie instead of closing it.

    mainWindow.on("close", (event) => {

        if (!isQuitting) {

            event.preventDefault();

            mainWindow.hide();

            console.log(
                "[Charlie] Hidden to system tray."
            );

        }

    });

    mainWindow.on("closed", () => {

        mainWindow = null;

    });

    console.log(
        "[Charlie] Application window created!"
    );

}


// ========================================
// SINGLE INSTANCE PROTECTION
// ========================================

const gotTheLock = app.requestSingleInstanceLock();

if (!gotTheLock) {

    app.exit(0);

} else {

    app.on("second-instance", () => {

        if (mainWindow) {

            showWindow();

        }

    });


    // ====================================
    // APPLICATION STARTUP
    // ====================================

    app.whenReady().then(async () => {

        try {

            session.defaultSession.setPermissionRequestHandler(
                (webContents, permission, callback) => {

                    callback(false);

                }
            );

            console.log(
                "[Charlie] Initializing application..."
            );

            await startBackend();

            await waitForBackend();

            await startFrontend();

            await waitForFrontend();

            createTray(
                showWindow,
                exitApplication
            );

            createWindow();

            console.log(
                "[Charlie] All services initialized successfully!"
            );

        } catch (error) {

            console.error(
                "[Charlie Startup Error]",
                error.message
            );

            dialog.showErrorBox(
                "Agent Charlie Startup Error",
                error.message
            );

            exitApplication();

        }

    });


    // ====================================
    // APPLICATION SHUTDOWN
    // ====================================

    app.on("before-quit", () => {

        isQuitting = true;

        console.log(
            "[Charlie] Shutting down services..."
        );

        destroyTray();

        stopFrontend();

        stopBackend();

    });


    // Keep the application running.

    app.on("window-all-closed", () => {

        // Do not automatically quit.

    });

}