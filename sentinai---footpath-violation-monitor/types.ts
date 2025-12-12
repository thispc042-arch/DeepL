export type VehicleType = 'Car' | 'Motorcycle' | 'Truck' | 'Scooter';

export interface ViolationEvent {
  id: string;
  timestamp: Date;
  vehicleType: VehicleType;
  confidence: number;
  location: string;
  imageUrl?: string;
  status: 'new' | 'reviewed' | 'archived';
}

export interface SystemStatus {
  cameraOnline: boolean;
  aiModelActive: boolean;
  fps: number;
  latencyMs: number;
  uptime: string;
}

export interface DailyStat {
  hour: string;
  violations: number;
}

export interface VehicleStat {
  name: string;
  value: number;
  color: string;
}