const {
    Tray,
    Menu,
    nativeImage
} = require("electron");

let tray = null;

function createTray(showWindow, exitApplication) {

    if (tray) {
        return tray;
    }

    // Temporary Charlie icon.
    const icon = nativeImage.createFromDataURL(
        "data:image/png;base64," +
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII="
    );

    tray = new Tray(
        icon.resize({
            width: 16,
            height: 16
        })
    );

    tray.setToolTip("Agent Charlie - Running");

    const contextMenu = Menu.buildFromTemplate([

        {
            label: "Open Agent Charlie",
            click: showWindow
        },

        {
            label: "Status: Running",
            enabled: false
        },

        {
            type: "separator"
        },

        {
            label: "Exit Charlie",
            click: exitApplication
        }

    ]);

    tray.setContextMenu(contextMenu);

    tray.on("double-click", showWindow);

    console.log("[Charlie] System tray initialized!");

    return tray;
}

function destroyTray() {

    if (tray) {

        tray.destroy();

        tray = null;

    }
}

module.exports = {
    createTray,
    destroyTray
};