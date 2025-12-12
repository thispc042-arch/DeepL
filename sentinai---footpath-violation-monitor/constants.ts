import { VehicleType } from './types';

export const MOCK_LOCATIONS = ['Main St & 5th', 'Broadway Walkway', 'Central Park West', 'Market St Crossing'];
export const VEHICLE_TYPES: VehicleType[] = ['Car', 'Motorcycle', 'Scooter', 'Truck'];

export const generateMockId = () => Math.random().toString(36).substr(2, 9);

export const COLORS = {
  primary: '#3b82f6', // Blue 500
  danger: '#ef4444', // Red 500
  success: '#10b981', // Emerald 500
  warning: '#f59e0b', // Amber 500
  background: '#0f172a', // Slate 900
  surface: '#1e293b', // Slate 800
};