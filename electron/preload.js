const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld("charlie", {
    applicationName: "Agent Charlie",
    platform: process.platform,
    isDesktop: true
});



