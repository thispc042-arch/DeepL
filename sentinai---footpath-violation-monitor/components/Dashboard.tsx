import React, { useState, useEffect } from 'react';
import LiveFeed from './LiveFeed';
import ViolationList from './ViolationList';
import StatsPanel from './StatsPanel';
import { ViolationEvent, DailyStat, VehicleStat, SystemStatus } from '../types';
import { generateMockId, MOCK_LOCATIONS, VEHICLE_TYPES, COLORS } from '../constants';
import { Activity, Server, Zap, Clock } from 'lucide-react';

const Dashboard: React.FC = () => {
  const [violations, setViolations] = useState<ViolationEvent[]>([]);
  const [systemStatus, setSystemStatus] = useState<SystemStatus>({
    cameraOnline: true,
    aiModelActive: true,
    fps: 24,
    latencyMs: 45,
    uptime: '14d 2h'
  });

  // Mock initial stats
  const dailyStats: DailyStat[] = [
    { hour: '08:00', violations: 2 },
    { hour: '10:00', violations: 5 },
    { hour: '12:00', violations: 8 },
    { hour: '14:00', violations: 3 },
    { hour: '16:00', violations: 6 },
    { hour: '18:00', violations: 4 },
  ];

  const vehicleStats: VehicleStat[] = [
    { name: 'Motorcycle', value: 12, color: COLORS.warning },
    { name: 'Car', value: 5, color: COLORS.danger },
    { name: 'Scooter', value: 8, color: COLORS.primary },
  ];

  const handleNewViolation = () => {
    const newViolation: ViolationEvent = {
      id: generateMockId(),
      timestamp: new Date(),
      vehicleType: VEHICLE_TYPES[Math.floor(Math.random() * VEHICLE_TYPES.length)],
      confidence: 0.85 + Math.random() * 0.14,
      location: MOCK_LOCATIONS[Math.floor(Math.random() * MOCK_LOCATIONS.length)],
      status: 'new'
    };
    
    setViolations(prev => [newViolation, ...prev].slice(0, 50));
  };

  return (
    <div className="flex flex-col h-full overflow-hidden p-4 lg:p-8 space-y-6">
      
      {/* Top Header Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatusCard 
          title="System Status" 
          value={systemStatus.cameraOnline ? "ONLINE" : "OFFLINE"} 
          subValue="All systems nominal"
          icon={Server} 
          color="text-emerald-400"
          borderColor="border-emerald-500/20"
        />
        <StatusCard 
          title="Active Model" 
          value="YOLOv8 + SegFormer" 
          subValue="Confidence Threshold: 0.85"
          icon={Zap} 
          color="text-blue-400"
          borderColor="border-blue-500/20"
        />
         <StatusCard 
          title="Performance" 
          value={`${systemStatus.fps} FPS`} 
          subValue={`${systemStatus.latencyMs}ms Latency`}
          icon={Activity} 
          color="text-amber-400"
          borderColor="border-amber-500/20"
        />
         <StatusCard 
          title="System Uptime" 
          value={systemStatus.uptime} 
          subValue="Last reboot: 2 weeks ago"
          icon={Clock} 
          color="text-slate-400"
          borderColor="border-slate-700"
        />
      </div>

      {/* Main Content Grid */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 min-h-0">
        
        {/* Left Col: Video Feed & Stats */}
        <div className="lg:col-span-8 flex flex-col space-y-6 h-full">
          {/* Live Feed */}
          <div className="flex-1 min-h-[300px] flex flex-col">
            <h2 className="text-slate-300 font-medium mb-3 flex items-center">
              <span className="w-2 h-2 rounded-full bg-red-500 mr-2 animate-pulse"></span>
              Live Inference Feed
            </h2>
            <LiveFeed isProcessing={systemStatus.aiModelActive} onViolationDetected={handleNewViolation} />
          </div>
          
          {/* Stats Panel */}
          <div className="h-64">
             <StatsPanel dailyStats={dailyStats} vehicleStats={vehicleStats} />
          </div>
        </div>

        {/* Right Col: Live Logs */}
        <div className="lg:col-span-4 flex flex-col h-full bg-slate-800/50 rounded-xl border border-slate-700/50 backdrop-blur-sm overflow-hidden">
          <div className="p-4 border-b border-slate-700 flex justify-between items-center bg-slate-800">
            <h3 className="font-semibold text-slate-200">Live Alert Log</h3>
            <span className="text-xs bg-slate-700 px-2 py-1 rounded-full text-slate-400">{violations.length} Events</span>
          </div>
          <div className="flex-1 overflow-y-auto p-4 custom-scrollbar">
            <ViolationList violations={violations} />
          </div>
        </div>
      </div>
    </div>
  );
};

// Helper Subcomponent for cards
const StatusCard: React.FC<{title: string, value: string, subValue: string, icon: any, color: string, borderColor: string}> = ({
  title, value, subValue, icon: Icon, color, borderColor
}) => (
  <div className={`bg-slate-800 p-4 rounded-xl border ${borderColor} flex items-start justify-between shadow-lg`}>
    <div>
      <p className="text-slate-500 text-xs font-medium uppercase tracking-wider mb-1">{title}</p>
      <h3 className={`text-xl font-bold ${color}`}>{value}</h3>
      <p className="text-slate-500 text-[10px] mt-1">{subValue}</p>
    </div>
    <div className={`p-2 rounded-lg bg-slate-700/50 ${color}`}>
      <Icon className="w-5 h-5" />
    </div>
  </div>
);

export default Dashboard;