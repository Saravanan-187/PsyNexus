import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line, Doughnut } from 'react-chartjs-2';

// Register Chart.js core components globally
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

export function RiskTrendChart({ data }) {
  const chartData = {
    labels: data?.labels || ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
    datasets: [
      {
        label: 'Overall Risk Score',
        data: data?.scores || [25, 42, 35, 55],
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        tension: 0.4,
        fill: true,
        pointBackgroundColor: 'rgb(59, 130, 246)',
        pointBorderWidth: 2,
        pointRadius: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: 'rgba(15, 23, 42, 0.9)',
        titleColor: '#fff',
        bodyColor: '#cbd5e1',
        borderColor: 'rgba(255,255,255,0.1)',
        borderWidth: 1,
      }
    },
    scales: {
      y: { 
        min: 0, 
        max: 100, 
        grid: { color: 'rgba(255, 255, 255, 0.05)' }, 
        ticks: { color: '#94a3b8' } 
      },
      x: { 
        grid: { display: false }, 
        ticks: { color: '#94a3b8' } 
      }
    }
  };

  return <div className="h-64"><Line data={chartData} options={options} /></div>;
}

export function EmotionPieChart({ data }) {
  const chartData = {
    labels: ['Happy', 'Sad', 'Angry', 'Fear', 'Neutral'],
    datasets: [
      {
        data: data || [20, 15, 5, 10, 50],
        backgroundColor: [
          'rgba(16, 185, 129, 0.8)', // Emerald
          'rgba(59, 130, 246, 0.8)', // Blue
          'rgba(239, 68, 68, 0.8)',  // Red
          'rgba(168, 85, 247, 0.8)', // Purple
          'rgba(148, 163, 184, 0.8)' // Slate
        ],
        borderWidth: 0,
        hoverOffset: 4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { 
        position: 'right', 
        labels: { color: '#f8fafc', padding: 20, font: { family: 'Inter' } } 
      },
      tooltip: {
        backgroundColor: 'rgba(15, 23, 42, 0.9)',
      }
    }
  };

  return <div className="h-64"><Doughnut data={chartData} options={options} /></div>;
}
