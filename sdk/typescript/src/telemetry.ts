export type TelemetryMessage = {
  missionId: string;
  event: string;
  payload: Record<string, unknown>;
};

export interface TelemetryListener {
  onMessage(message: TelemetryMessage): void;
}

export function connectTelemetryStream(url: string, listener: TelemetryListener) {
  const source = new EventSource(url);
  source.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data) as TelemetryMessage;
      listener.onMessage(data);
    } catch (error) {
      console.error('Telemetry parse error', error);
    }
  };
  return () => source.close();
}
