import { contextBridge } from "electron";

// Expose a safe API to the renderer — the renderer cannot access Node.js directly
contextBridge.exposeInMainWorld("api", {
  // Renderer can call window.api.getApiBase() to get the server URL
  getApiBase: () => "http://localhost:8000",
  getWsBase: () => "ws://localhost:8000",
});
