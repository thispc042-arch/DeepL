import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';

const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <div className="flex h-screen bg-slate-900 text-slate-200 overflow-hidden font-sans">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      
      <main className="flex-1 flex flex-col h-screen overflow-hidden relative">
        {/* Background Gradients */}
        <div className="absolute top-0 left-0 w-full h-full pointer-events-none z-0">
          <div className="absolute top-[-10%] right-[-10%] w-96 h-96 bg-blue-500/10 rounded-full blur-3xl"></div>
          <div className="absolute bottom-[-10%] left-[-10%] w-96 h-96 bg-emerald-500/5 rounded-full blur-3xl"></div>
        </div>

        <div className="relative z-10 flex-1 h-full">
            {activeTab === 'dashboard' ? (
                <Dashboard />
            ) : (
                <div className="flex items-center justify-center h-full text-slate-500">
                    <div className="text-center">
                        <h2 className="text-2xl font-bold mb-2">Work in Progress</h2>
                        <p>The {activeTab} module is currently under development.</p>
                    </div>
                </div>
            )}
        </div>
      </main>
    </div>
  );
};

export default App;