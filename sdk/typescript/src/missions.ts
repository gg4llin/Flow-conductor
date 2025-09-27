import type { OrchestraClient } from './client';

export interface MissionPayload {
  missionId: string;
  intent: string;
  facetWeights: Record<string, number>;
  payload?: Record<string, unknown>;
}

export async function submitMission(client: OrchestraClient, mission: MissionPayload) {
  return client.submitMission(mission);
}

export async function getMissionStatus(client: OrchestraClient, missionId: string) {
  return client.getMission(missionId);
}
