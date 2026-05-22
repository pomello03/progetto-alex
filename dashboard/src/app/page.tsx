"use client";
import { useEffect, useState, useRef } from "react";
import { 
  Activity, 
  Zap, 
  Thermometer, 
  Gauge, 
  MessageSquare, 
  Wifi, 
  WifiOff,
  Wind,
  Droplets,
  Radio
} from "lucide-react";
import { 
  LineChart, 
  Line, 
  ResponsiveContainer, 
  YAxis, 
  ReferenceLine 
} from "recharts";

// Utility for conditional classes
const cn = (...classes: string[]) => classes.filter(Boolean).join(" ");

export default function Dashboard() {
  const [telemetry, setTelemetry] = useState<any>({});
  const [aiLogs, setAiLogs] = useState<any[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [isConnected, setIsConnected] = useState(false);
  const [speedHistory, setSpeedHistory] = useState<{v: number}[]>(Array(30).fill({v: 0}));
  
  const wsRef = useRef<WebSocket | null>(null);
  
  useEffect(() => {
    const connect = () => {
      const host = window.location.hostname || "localhost";
      const ws = new WebSocket(`ws://${host}:8000/ws`);
      wsRef.current = ws;

      ws.onopen = () => setIsConnected(true);
      ws.onclose = () => {
        setIsConnected(false);
        setTimeout(connect, 2000); // Auto-reconnect
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === "ai_response") {
            setAiLogs(prev => [...prev, { role: "AI", text: data.text, time: new Date().toLocaleTimeString() }].slice(-10));
          } else {
            setTelemetry(data);
            if (data.speed !== undefined) {
               setSpeedHistory(prev => [...prev.slice(1), { v: data.speed }]);
            }
          }
        } catch (e) {
          console.error("WS Error:", e);
        }
      };
    };

    connect();
    return () => wsRef.current?.close();
  }, []);

  const sendQuery = (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatInput.trim() || !wsRef.current) return;
    setAiLogs(prev => [...prev, { role: "USER", text: chatInput, time: new Date().toLocaleTimeString() }].slice(-10));
    wsRef.current.send(JSON.stringify({ type: "chat", message: chatInput }));
    setChatInput("");
  };

  const temps = telemetry.tyres_inner_temperature || [0, 0, 0, 0];
  const wear = telemetry.tyres_wear || [0, 0, 0, 0];
  const fuel = telemetry.fuel_remaining_laps || 0;
  const ers = telemetry.ers_energy_pct || 0;

  const getTireColor = (t: number) => {
    if (t === 0) return "bg-zinc-900 border-zinc-800";
    if (t < 80) return "bg-blue-600/20 border-blue-500 shadow-[0_0_15px_rgba(59,130,246,0.3)]";
    if (t <= 100) return "bg-green-600/20 border-green-500 shadow-[0_0_15px_rgba(34,197,94,0.3)]";
    return "bg-red-600/40 border-red-500 shadow-[0_0_20px_rgba(239,68,68,0.5)] animate-pulse";
  };

  return (
    <div className="min-h-screen bg-[#050505] text-zinc-100 p-4 md:p-6 font-sans selection:bg-cyan-500/30">
      {/* Header Bar */}
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8 bg-zinc-900/40 border border-zinc-800/50 p-4 rounded-2xl backdrop-blur-md">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-cyan-500/10 rounded-xl border border-cyan-500/20">
             <Activity className="w-6 h-6 text-cyan-400" />
          </div>
          <div>
            <h1 className="text-xl font-black tracking-tighter uppercase italic">
              Progetto <span className="text-cyan-400">ALEX</span>
            </h1>
            <p className="text-[10px] text-zinc-500 font-bold tracking-[0.2em] uppercase">Virtual Race Engineer v2.0</p>
          </div>
        </div>

        <div className="flex items-center gap-6">
          <div className="flex flex-col items-end">
            <span className="text-[10px] text-zinc-500 uppercase font-bold mb-1">Status</span>
            <div className={cn(
              "flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold border transition-all duration-500",
              isConnected 
                ? "bg-green-500/10 text-green-400 border-green-500/20" 
                : "bg-red-500/10 text-red-400 border-red-500/20 animate-pulse"
            )}>
              {isConnected ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
              {isConnected ? "LIVE TELEMETRY" : "CONNECTION LOST"}
            </div>
          </div>
          <div className="h-10 w-[1px] bg-zinc-800 hidden md:block"></div>
          <div className="hidden md:flex flex-col items-end">
            <span className="text-[10px] text-zinc-500 uppercase font-bold mb-1">Session Time</span>
            <span className="text-xl font-mono font-bold tracking-tight">00:14:52.<span className="text-cyan-500">234</span></span>
          </div>
        </div>
      </header>

      <main className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        
        {/* LEFT COLUMN: Main Telemetry */}
        <div className="xl:col-span-4 space-y-6">
          <div className="bg-gradient-to-br from-zinc-900 to-zinc-950 border border-zinc-800 rounded-3xl p-8 relative overflow-hidden group">
            <div className="absolute top-0 right-0 p-6 opacity-10 group-hover:opacity-20 transition-opacity">
               <Gauge className="w-32 h-32" />
            </div>
            
            <div className="relative z-10">
              <div className="flex justify-between items-start mb-4">
                 <span className="text-xs font-bold text-cyan-500 tracking-widest uppercase">Current Speed</span>
                 <Radio className={cn("w-4 h-4", isConnected ? "text-red-500 animate-pulse" : "text-zinc-700")} />
              </div>
              
              <div className="flex items-baseline gap-2">
                <span className="text-9xl font-black tracking-tighter leading-none italic">
                  {telemetry.speed || 0}
                </span>
                <span className="text-2xl font-bold text-zinc-600 italic">KM/H</span>
              </div>

              {/* Speed Graph Mini */}
              <div className="h-20 w-full mt-4 -mx-2">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={speedHistory}>
                    <Line 
                      type="monotone" 
                      dataKey="v" 
                      stroke="#22d3ee" 
                      strokeWidth={3} 
                      dot={false} 
                      isAnimationActive={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="mt-8 grid grid-cols-2 gap-4">
              <div className="bg-black/40 border border-zinc-800/50 p-4 rounded-2xl">
                 <span className="text-[10px] text-zinc-500 uppercase font-bold block mb-1">Gear</span>
                 <span className="text-4xl font-black text-yellow-400 italic">
                    {telemetry.gear === 0 ? "N" : telemetry.gear === -1 ? "R" : telemetry.gear || "-"}
                 </span>
              </div>
              <div className="bg-black/40 border border-zinc-800/50 p-4 rounded-2xl">
                 <span className="text-[10px] text-zinc-500 uppercase font-bold block mb-1">RPM</span>
                 <span className="text-xl font-bold text-zinc-200">
                    {telemetry.engine_rpm || 0}
                 </span>
                 <div className="w-full h-1 bg-zinc-800 rounded-full mt-2 overflow-hidden">
                    <div 
                      className="h-full bg-cyan-500 transition-all duration-75"
                      style={{ width: `${Math.min(100, ((telemetry.engine_rpm || 0) / 13000) * 100)}%` }}
                    />
                 </div>
              </div>
            </div>
          </div>

          <div className="bg-zinc-900/50 border border-zinc-800 rounded-3xl p-6">
             <div className="flex items-center gap-2 mb-6 text-zinc-400">
                <Zap className="w-4 h-4 text-yellow-500" />
                <span className="text-xs font-bold uppercase tracking-widest">Resources</span>
             </div>
             
             <div className="space-y-6">
                <div>
                   <div className="flex justify-between text-xs font-bold mb-2">
                      <span className="text-zinc-500">FUEL LAPS</span>
                      <span className="text-zinc-100">{fuel.toFixed(2)} L</span>
                   </div>
                   <div className="h-2 bg-zinc-800 rounded-full overflow-hidden">
                      <div className="h-full bg-green-500 rounded-full" style={{ width: `${Math.min(100, (fuel/10)*100)}%` }} />
                   </div>
                </div>
                
                <div>
                   <div className="flex justify-between text-xs font-bold mb-2">
                      <span className="text-zinc-500">ERS ENERGY</span>
                      <span className="text-cyan-400">{ers.toFixed(1)}%</span>
                   </div>
                   <div className="h-2 bg-zinc-800 rounded-full overflow-hidden">
                      <div className="h-full bg-cyan-500 rounded-full" style={{ width: `${ers}%` }} />
                   </div>
                </div>
             </div>
          </div>
        </div>

        {/* CENTER COLUMN: Heatmap */}
        <div className="xl:col-span-4 bg-zinc-900/30 border border-zinc-800 rounded-3xl p-8 relative flex flex-col items-center">
           <div className="absolute top-0 left-0 p-8">
              <div className="flex items-center gap-2 text-red-500">
                 <Thermometer className="w-5 h-5" />
                 <span className="text-xs font-black uppercase tracking-widest">Heatmap</span>
              </div>
           </div>

           {/* Car Visualization */}
           <div className="relative w-48 h-96 mt-12">
              {/* Car Body Sketch */}
              <div className="absolute inset-x-8 inset-y-4 bg-zinc-800/40 border border-zinc-700/50 rounded-full backdrop-blur-sm" />
              <div className="absolute top-0 left-1/2 -translate-x-1/2 w-24 h-4 bg-zinc-800 rounded-b-lg border border-zinc-700" />
              <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-32 h-8 bg-zinc-800 rounded-t-sm border border-zinc-700" />
              
              {/* Tires */}
              <div className="absolute top-8 -left-4 w-12 h-20 flex flex-col gap-1 items-center">
                 <div className={cn("w-full h-full rounded-lg border-2 transition-all duration-500", getTireColor(temps[2]))} />
                 <span className="text-[10px] font-bold text-zinc-500">FL</span>
                 <span className="text-xs font-black">{temps[2]}°</span>
              </div>
              <div className="absolute top-8 -right-4 w-12 h-20 flex flex-col gap-1 items-center">
                 <div className={cn("w-full h-full rounded-lg border-2 transition-all duration-500", getTireColor(temps[3]))} />
                 <span className="text-[10px] font-bold text-zinc-500">FR</span>
                 <span className="text-xs font-black">{temps[3]}°</span>
              </div>
              <div className="absolute bottom-12 -left-6 w-14 h-24 flex flex-col gap-1 items-center">
                 <div className={cn("w-full h-full rounded-lg border-2 transition-all duration-500", getTireColor(temps[0]))} />
                 <span className="text-[10px] font-bold text-zinc-500">RL</span>
                 <span className="text-xs font-black">{temps[0]}°</span>
              </div>
              <div className="absolute bottom-12 -right-6 w-14 h-24 flex flex-col gap-1 items-center">
                 <div className={cn("w-full h-full rounded-lg border-2 transition-all duration-500", getTireColor(temps[1]))} />
                 <span className="text-[10px] font-bold text-zinc-500">RR</span>
                 <span className="text-xs font-black">{temps[1]}°</span>
              </div>
           </div>

           <div className="mt-auto w-full grid grid-cols-2 gap-3">
              <div className="bg-black/20 p-3 rounded-2xl border border-zinc-800 flex justify-between items-center">
                 <span className="text-[10px] font-bold text-zinc-500 uppercase">Wear F</span>
                 <span className="text-xs font-bold text-zinc-300">{wear[2].toFixed(0)}%</span>
              </div>
              <div className="bg-black/20 p-3 rounded-2xl border border-zinc-800 flex justify-between items-center">
                 <span className="text-[10px] font-bold text-zinc-500 uppercase">Wear R</span>
                 <span className="text-xs font-bold text-zinc-300">{wear[0].toFixed(0)}%</span>
              </div>
           </div>
        </div>

        {/* RIGHT COLUMN: AI Comms */}
        <div className="xl:col-span-4 flex flex-col gap-6">
           <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-6 flex-1 flex flex-col shadow-2xl">
              <div className="flex items-center justify-between mb-6">
                 <div className="flex items-center gap-2">
                    <MessageSquare className="w-5 h-5 text-cyan-400" />
                    <span className="text-xs font-black uppercase tracking-widest text-zinc-400">Pit Wall Comms</span>
                 </div>
                 <div className="flex gap-1">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-500/50" />
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-500/50" />
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-500" />
                 </div>
              </div>

              <div className="flex-1 overflow-y-auto space-y-4 mb-6 pr-2 scrollbar-thin scrollbar-thumb-zinc-800">
                 {aiLogs.length === 0 && (
                    <div className="flex flex-col items-center justify-center h-full opacity-20 italic text-sm">
                       <Radio className="w-8 h-8 mb-2" />
                       Waiting for radio signal...
                    </div>
                 )}
                 {aiLogs.map((log, i) => (
                    <div key={i} className={cn(
                      "group relative p-4 rounded-2xl border transition-all duration-300",
                      log.role === "AI" 
                        ? "bg-cyan-500/5 border-cyan-500/20 text-cyan-50" 
                        : "bg-zinc-800/40 border-zinc-700/50 text-zinc-400 self-end ml-8"
                    )}>
                       <div className="flex justify-between items-center mb-1">
                          <span className="text-[8px] font-black uppercase tracking-widest opacity-50">
                             {log.role === "AI" ? "Race Engineer" : "Pilot"}
                          </span>
                          <span className="text-[8px] font-mono opacity-30">{log.time}</span>
                       </div>
                       <p className={cn("text-xs leading-relaxed", log.role === "AI" ? "font-bold" : "font-medium")}>
                          {log.text}
                       </p>
                    </div>
                 ))}
              </div>

              <form onSubmit={sendQuery} className="relative">
                 <input 
                    type="text" 
                    value={chatInput}
                    onChange={e => setChatInput(e.target.value)}
                    placeholder="COMMAND..."
                    className="w-full bg-black border border-zinc-800 rounded-2xl px-5 py-4 text-xs font-bold outline-none focus:border-cyan-500/50 transition-all placeholder:text-zinc-700"
                 />
                 <button className="absolute right-2 top-2 bottom-2 bg-cyan-500 hover:bg-cyan-400 text-black px-4 rounded-xl transition-colors">
                    <Wind className="w-4 h-4" />
                 </button>
              </form>
           </div>
        </div>

      </main>

      {/* Ambient decorative elements */}
      <div className="fixed bottom-0 left-0 w-full h-1/2 bg-gradient-to-t from-cyan-500/5 to-transparent pointer-events-none -z-10" />
    </div>
  );
}
