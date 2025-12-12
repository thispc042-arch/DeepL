import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { DailyStat, VehicleStat } from '../types';
import { COLORS } from '../constants';

interface StatsPanelProps {
  dailyStats: DailyStat[];
  vehicleStats: VehicleStat[];
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-slate-800 border border-slate-700 p-2 rounded shadow-xl text-xs">
        <p className="text-slate-300 font-bold mb-1">{label}</p>
        <p className="text-red-400">Violations: {payload[0].value}</p>
      </div>
    );
  }
  return null;
};

const StatsPanel: React.FC<StatsPanelProps> = ({ dailyStats, vehicleStats }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 h-full">
      <div className="bg-slate-800 p-4 rounded-xl border border-slate-700 flex flex-col">
        <h3 className="text-slate-400 text-sm font-semibold mb-4">Activity (Last 24h)</h3>
        <div className="flex-1 w-full min-h-[150px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dailyStats}>
              <XAxis dataKey="hour" stroke="#64748b" fontSize={10} tickLine={false} axisLine={false} />
              <YAxis stroke="#64748b" fontSize={10} tickLine={false} axisLine={false} />
              <Tooltip content={<CustomTooltip />} cursor={{fill: 'rgba(255,255,255,0.05)'}} />
              <Bar dataKey="violations" fill={COLORS.danger} radius={[4, 4, 0, 0]} barSize={20} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-slate-800 p-4 rounded-xl border border-slate-700 flex flex-col">
        <h3 className="text-slate-400 text-sm font-semibold mb-4">Violation By Type</h3>
        <div className="flex-1 w-full min-h-[150px] flex items-center justify-center">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={vehicleStats}
                cx="50%"
                cy="50%"
                innerRadius={40}
                outerRadius={70}
                paddingAngle={5}
                dataKey="value"
              >
                {vehicleStats.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                itemStyle={{ color: '#e2e8f0' }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="grid grid-cols-2 gap-2 mt-2">
            {vehicleStats.map(stat => (
                <div key={stat.name} className="flex items-center text-xs text-slate-400">
                    <span className="w-2 h-2 rounded-full mr-2" style={{ backgroundColor: stat.color }}></span>
                    {stat.name} ({stat.value})
                </div>
            ))}
        </div>
      </div>
    </div>
  );
};

export default StatsPanel;