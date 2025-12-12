import React, { useState, useEffect, useRef } from 'react';
import { Scan, Target, Video, Wifi, WifiOff } from 'lucide-react';

interface LiveFeedProps {
  isProcessing: boolean;
  onViolationDetected: () => void;
}

const LiveFeed: React.FC<LiveFeedProps> = ({ isProcessing, onViolationDetected }) => {
  const [boundingBoxes, setBoundingBoxes] = useState<{ id: number; x: number; y: number; w: number; h: number; type: string }[]>([]);
  const videoRef = useRef<HTMLDivElement>(null);
  
  // Simulation of object detection
  useEffect(() => {
    if (!isProcessing) return;

    const interval = setInterval(() => {
      // Randomly decide if we detect something
      if (Math.random() > 0.7) {
        const type = Math.random() > 0.5 ? 'Car' : 'Scooter';
        const newBox = {
          id: Date.now(),
          x: 20 + Math.random() * 60, // percentage
          y: 40 + Math.random() * 40,
          w: 10 + Math.random() * 15,
          h: 10 + Math.random() * 15,
          type
        };
        
        setBoundingBoxes(prev => [...prev, newBox]);
        
        // If it's in a "restricted zone" (simulated by Y coordinate > 60), trigger violation
        if (newBox.y > 60) {
           onViolationDetected();
        }

        // Remove box after 2 seconds
        setTimeout(() => {
          setBoundingBoxes(prev => prev.filter(b => b.id !== newBox.id));
        }, 1500);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [isProcessing, onViolationDetected]);

  return (
    <div className="relative w-full aspect-video bg-black rounded-xl overflow-hidden shadow-2xl border border-slate-700 group">
      {/* Simulated Video Source */}
      <img 
        src="https://images.unsplash.com/photo-1555215696-99ac90d2d018?ixlib=rb-1.2.1&auto=format&fit=crop&w=1600&q=80" 
        alt="Live Street View" 
        className="w-full h-full object-cover opacity-80"
      />
      
      {/* Overlay UI */}
      <div className="absolute top-4 left-4 flex space-x-2">
        <div className="bg-red-600 text-white px-2 py-1 rounded text-xs font-bold animate-pulse flex items-center">
          <span className="w-2 h-2 bg-white rounded-full mr-2"></span>
          LIVE
        </div>
        <div className="bg-slate-800/80 backdrop-blur text-slate-200 px-2 py-1 rounded text-xs font-mono flex items-center border border-slate-600">
          CAM-01: BROADWAY
        </div>
      </div>

      <div className="absolute top-4 right-4 flex space-x-2">
        {isProcessing ? (
          <div className="bg-emerald-500/20 text-emerald-400 px-2 py-1 rounded text-xs font-bold border border-emerald-500/50 flex items-center">
            <Wifi className="w-3 h-3 mr-1" />
            AI ACTIVE
          </div>
        ) : (
          <div className="bg-rose-500/20 text-rose-400 px-2 py-1 rounded text-xs font-bold border border-rose-500/50 flex items-center">
            <WifiOff className="w-3 h-3 mr-1" />
            AI PAUSED
          </div>
        )}
      </div>

      {/* Segmentation Mask Simulation (Footpath) */}
      <div className="absolute bottom-0 left-0 w-full h-1/3 bg-blue-500/10 border-t-2 border-blue-500/30 flex items-end justify-center pb-2 pointer-events-none">
        <span className="text-blue-200/50 text-xs font-mono uppercase tracking-widest">Designated Footpath Zone</span>
      </div>

      {/* Bounding Boxes */}
      {boundingBoxes.map(box => (
        <div
          key={box.id}
          className={`absolute border-2 transition-all duration-300 flex flex-col items-start ${
            box.y > 60 ? 'border-red-500 bg-red-500/20' : 'border-emerald-400 bg-emerald-500/10'
          }`}
          style={{
            left: `${box.x}%`,
            top: `${box.y}%`,
            width: `${box.w}%`,
            height: `${box.h}%`,
          }}
        >
          <div className={`text-[10px] font-bold px-1 text-white ${box.y > 60 ? 'bg-red-500' : 'bg-emerald-500'}`}>
            {box.type} {Math.floor(85 + Math.random() * 14)}%
          </div>
          {box.y > 60 && (
            <div className="absolute -top-6 left-0 bg-red-600 text-white text-[10px] px-2 py-0.5 rounded font-bold whitespace-nowrap animate-bounce">
              VIOLATION DETECTED
            </div>
          )}
        </div>
      ))}

      {/* Crosshair Overlay */}
      <div className="absolute inset-0 pointer-events-none opacity-30 flex items-center justify-center">
         <Target className="w-12 h-12 text-white/50" strokeWidth={0.5} />
      </div>

      {/* Scanning Line */}
      {isProcessing && (
        <div className="absolute inset-0 pointer-events-none bg-gradient-to-b from-transparent via-blue-500/10 to-transparent w-full h-full animate-[scan_3s_ease-in-out_infinite] translate-y-[-100%]"></div>
      )}

      <style>{`
        @keyframes scan {
          0% { transform: translateY(-100%); }
          100% { transform: translateY(100%); }
        }
      `}</style>
    </div>
  );
};

export default LiveFeed;