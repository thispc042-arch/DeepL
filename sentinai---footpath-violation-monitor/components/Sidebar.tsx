import React from 'react';
import { LayoutDashboard, AlertOctagon, BarChart3, Settings, ShieldAlert, History } from 'lucide-react';

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Live Monitor', icon: LayoutDashboard },
    { id: 'violations', label: 'Violations', icon: AlertOctagon },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'archive', label: 'Archive', icon: History },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <div className="w-20 lg:w-64 bg-slate-800 border-r border-slate-700 flex flex-col h-screen transition-all duration-300">
      <div className="h-16 flex items-center justify-center lg:justify-start lg:px-6 border-b border-slate-700">
        <ShieldAlert className="w-8 h-8 text-red-500" />
        <span className="ml-3 font-bold text-xl hidden lg:block text-slate-100">SentinAI</span>
      </div>

      <nav className="flex-1 py-6 space-y-2">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            className={`w-full flex items-center px-4 lg:px-6 py-3 transition-colors ${
              activeTab === item.id
                ? 'bg-slate-700 text-blue-400 border-r-4 border-blue-400'
                : 'text-slate-400 hover:bg-slate-700/50 hover:text-slate-200'
            }`}
          >
            <item.icon className="w-6 h-6" />
            <span className="ml-3 font-medium hidden lg:block">{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-700">
        <div className="flex items-center justify-center lg:justify-start text-xs text-slate-500">
          <span className="hidden lg:block">v1.0.4 | Connected</span>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;