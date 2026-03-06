const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

type EventHandler = (data: unknown) => void;

class WebSocketClient {
  private ws: WebSocket | null = null;
  private handlers: Map<string, Set<EventHandler>> = new Map();
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private pingTimer: ReturnType<typeof setInterval> | null = null;

  connect(token: string) {
    if (this.ws?.readyState === WebSocket.OPEN) return;

    this.ws = new WebSocket(`${WS_URL}/api/v1/ws?token=${token}`);

    this.ws.onopen = () => {
      // Send ping every 30s
      this.pingTimer = setInterval(() => {
        this.ws?.send("ping");
      }, 30000);
    };

    this.ws.onmessage = (event) => {
      if (event.data === "pong") return;
      try {
        const msg = JSON.parse(event.data);
        const eventHandlers = this.handlers.get(msg.event);
        if (eventHandlers) {
          eventHandlers.forEach((handler) => handler(msg.data));
        }
      } catch {
        // Ignore parse errors
      }
    };

    this.ws.onclose = () => {
      this.cleanup();
      // Reconnect after 3 seconds
      this.reconnectTimer = setTimeout(() => this.connect(token), 3000);
    };

    this.ws.onerror = () => {
      this.ws?.close();
    };
  }

  disconnect() {
    this.cleanup();
    this.ws?.close();
    this.ws = null;
  }

  on(event: string, handler: EventHandler) {
    if (!this.handlers.has(event)) {
      this.handlers.set(event, new Set());
    }
    this.handlers.get(event)!.add(handler);
  }

  off(event: string, handler: EventHandler) {
    this.handlers.get(event)?.delete(handler);
  }

  private cleanup() {
    if (this.pingTimer) clearInterval(this.pingTimer);
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.pingTimer = null;
    this.reconnectTimer = null;
  }
}

export const wsClient = new WebSocketClient();
