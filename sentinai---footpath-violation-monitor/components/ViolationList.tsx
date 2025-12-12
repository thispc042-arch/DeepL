import React from 'react';
import { ViolationEvent } from '../types';
import { Car, Bike, AlertTriangle, Clock, MapPin, CheckCircle2 } from 'lucide-react';

interface ViolationListProps {
  violations: ViolationEvent[];
}

const ViolationList: React.FC<ViolationListProps> = ({ violations }) => {
  if (violations.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-slate-500 p-8">
        <CheckCircle2 className="w-12 h-12 mb-2 text-emerald-500/50" />
        <p>No recent violations</p>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto pr-2 space-y-3">
      {violations.map((violation) => (
        <div 
          key={violation.id} 
          className="bg-slate-800 p-4 rounded-lg border-l-4 border-red-500 hover:bg-slate-750 transition-colors animate-[fadeIn_0.5s_ease-out]"
        >
          <div className="flex justify-between items-start mb-2">
            <div className="flex items-center space-x-2">
              <span className="p-1.5 bg-red-500/10 rounded-md text-red-400">
                {violation.vehicleType === 'Motorcycle' || violation.vehicleType === 'Scooter' ? (
                  <Bike className="w-4 h-4" />
                ) : (
                  <Car className="w-4 h-4" />
                )}
              </span>
              <span className="font-semibold text-slate-200">{violation.vehicleType} Detected</span>
            </div>
            <span className="text-xs font-mono text-slate-400">
              {violation.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
            </span>
          </div>
          
          <div className="grid grid-cols-2 gap-2 text-xs text-slate-400 mt-2">
            <div className="flex items-center">
              <MapPin className="w-3 h-3 mr-1.5 opacity-70" />
              {violation.location}
            </div>
            <div className="flex items-center">
              <AlertTriangle className="w-3 h-3 mr-1.5 text-amber-500" />
              {(violation.confidence * 100).toFixed(1)}% Confidence
            </div>
          </div>

          <div className="mt-3 flex justify-end space-x-2">
            <button className="px-2 py-1 text-xs bg-slate-700 hover:bg-slate-600 rounded text-slate-300 transition-colors">
              Review Footage
            </button>
            <button className="px-2 py-1 text-xs bg-red-600 hover:bg-red-500 rounded text-white transition-colors">
              Flag Incident
            </button>
          </div>
        </div>
      ))}
    </div>
  );
};

export default ViolationList;