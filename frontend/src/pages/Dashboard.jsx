import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Activity, PlusCircle, History } from 'lucide-react';
import { assessmentService } from '../services/api';
import { RiskTrendChart, EmotionPieChart } from '../components/Charts';

export default function Dashboard() {
  const [historyData, setHistoryData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await assessmentService.getHistory();
        setHistoryData(res.data.history || []);
      } catch (err) {
        console.error("Failed to fetch history", err);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  // Calculate aggregated analytics safely
  const latestAssessment = historyData.length > 0 ? historyData[0] : null;
  const avgScore = historyData.length > 0 
    ? Math.round(historyData.reduce((acc, curr) => acc + curr.final_score, 0) / historyData.length)
    : 0;

  // Map data specifically for the Chart.js instances
  const chartLabels = historyData.slice(0, 10).reverse().map(h => new Date(h.timestamp).toLocaleDateString());
  const chartScores = historyData.slice(0, 10).reverse().map(h => h.final_score);
  const trendData = { labels: chartLabels, scores: chartScores };

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-10">
        <div>
          <h1 className="text-4xl font-bold mb-2">Dashboard</h1>
          <p className="text-slate-400">Welcome back! Here is your mental wellness overview.</p>
        </div>
        <Link to="/assessment" className="flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-500 rounded-lg font-semibold transition-colors shadow-lg shadow-blue-600/20">
          <PlusCircle size={20} /> New Assessment
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
        <div className="glass-panel p-6 rounded-2xl">
          <div className="flex items-center gap-3 mb-2">
            <Activity className="text-blue-400" />
            <h3 className="text-lg font-medium text-slate-300">Average Risk Score</h3>
          </div>
          <p className="text-4xl font-bold text-white">{avgScore}<span className="text-lg text-slate-500 font-normal">/100</span></p>
        </div>
        <div className="glass-panel p-6 rounded-2xl">
          <div className="flex items-center gap-3 mb-2">
            <History className="text-purple-400" />
            <h3 className="text-lg font-medium text-slate-300">Total Assessments</h3>
          </div>
          <p className="text-4xl font-bold text-white">{historyData.length}</p>
        </div>
        <div className="glass-panel p-6 rounded-2xl">
          <div className="flex items-center gap-3 mb-2">
            <div className={`w-3 h-3 rounded-full ${latestAssessment?.risk_level === 'High' ? 'bg-red-400' : (latestAssessment?.risk_level === 'Moderate' ? 'bg-orange-400' : 'bg-emerald-400')}`}></div>
            <h3 className="text-lg font-medium text-slate-300">Current Status</h3>
          </div>
          <p className="text-2xl font-bold mt-2">
            {latestAssessment?.risk_level || 'N/A'}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-10">
        <div className="glass-panel p-6 rounded-2xl">
          <h3 className="text-xl font-bold mb-6">Risk Trend (Last 10 Assessments)</h3>
          {historyData.length > 0 ? <RiskTrendChart data={trendData} /> : <p className="text-slate-400">No chart data available.</p>}
        </div>
        <div className="glass-panel p-6 rounded-2xl">
          <h3 className="text-xl font-bold mb-6">Emotional Baseline Model</h3>
          {historyData.length > 0 ? <EmotionPieChart /> : <p className="text-slate-400">No chart data available.</p>}
        </div>
      </div>
      
      <h2 className="text-2xl font-bold mb-6">Assessment History Log</h2>
      <div className="glass-panel rounded-2xl overflow-hidden shadow-2xl">
        <table className="w-full text-left">
          <thead className="bg-white/5 border-b border-white/10">
            <tr>
              <th className="p-4 font-semibold text-slate-300">Date Logged</th>
              <th className="p-4 font-semibold text-slate-300">Voice Score</th>
              <th className="p-4 font-semibold text-slate-300">Text Score</th>
              <th className="p-4 font-semibold text-slate-300">Emotion Score</th>
              <th className="p-4 font-semibold text-slate-300">Final Risk</th>
            </tr>
          </thead>
          <tbody>
            {historyData.map((item, idx) => (
              <tr key={idx} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                <td className="p-4 text-slate-400">{new Date(item.timestamp).toLocaleDateString()}</td>
                <td className="p-4">{item.scores?.voice || 0}</td>
                <td className="p-4">{item.scores?.text || 0}</td>
                <td className="p-4">{item.scores?.emotion || 0}</td>
                <td className={`p-4 font-bold ${
                  item.risk_level === 'High' ? 'text-red-400' : (item.risk_level === 'Moderate' ? 'text-orange-400' : 'text-emerald-400')
                }`}>{item.risk_level}</td>
              </tr>
            ))}
            {historyData.length === 0 && !loading && (
              <tr>
                <td colSpan="5" className="p-8 text-center text-slate-500">No assessments found. Complete an assessment to see history.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
