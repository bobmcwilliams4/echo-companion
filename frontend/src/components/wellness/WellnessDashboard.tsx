"use client";

import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { WellnessChat } from "./WellnessChat";

interface WellnessInsights {
  sessions_completed: number;
  total_minutes: number;
  streak_days: number;
  top_distortions: [string, number][];
  common_triggers: [string, number][];
  recommendations: string[];
}

interface WellnessDashboardProps {
  userId: string;
}

const SESSION_TYPES = [
  {
    id: "general",
    name: "General Support",
    description: "Open conversation with emotional support",
    icon: "💬",
    color: "from-blue-500 to-blue-600",
  },
  {
    id: "cbt",
    name: "CBT Session",
    description: "Identify and reframe unhelpful thoughts",
    icon: "🧠",
    color: "from-purple-500 to-purple-600",
  },
  {
    id: "dbt",
    name: "DBT Skills",
    description: "Practice distress tolerance and regulation",
    icon: "🎯",
    color: "from-green-500 to-green-600",
  },
  {
    id: "mindfulness",
    name: "Mindfulness",
    description: "Grounding and present-moment awareness",
    icon: "🧘",
    color: "from-teal-500 to-teal-600",
  },
  {
    id: "crisis",
    name: "Crisis Support",
    description: "Immediate support for difficult moments",
    icon: "🆘",
    color: "from-red-500 to-red-600",
  },
];

export function WellnessDashboard({ userId }: WellnessDashboardProps) {
  const [activeSession, setActiveSession] = useState<string | null>(null);
  const [insights, setInsights] = useState<WellnessInsights | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchInsights();
  }, [userId]);

  const fetchInsights = async () => {
    try {
      const res = await fetch(`/api/v1/wellness/insights/${userId}`);
      if (res.ok) {
        const data = await res.json();
        setInsights(data);
      }
    } catch (error) {
      console.error("Failed to fetch insights:", error);
    } finally {
      setIsLoading(false);
    }
  };

  if (activeSession) {
    return (
      <div className="h-screen flex flex-col">
        <div className="p-4 bg-slate-900 border-b border-slate-700">
          <button
            onClick={() => setActiveSession(null)}
            className="text-slate-400 hover:text-white transition"
          >
            ← Back to Dashboard
          </button>
        </div>
        <div className="flex-1">
          <WellnessChat
            userId={userId}
            sessionType={activeSession as any}
            onSessionEnd={() => {
              setActiveSession(null);
              fetchInsights();
            }}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold text-white mb-2">
            ECHO <span className="text-blue-400">Wellness</span>
          </h1>
          <p className="text-slate-400">
            Your AI companion for mental health and emotional wellbeing
          </p>
        </motion.div>

        {/* Stats Cards */}
        {insights && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8"
          >
            <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
              <div className="text-3xl font-bold text-white">
                {insights.sessions_completed}
              </div>
              <div className="text-slate-400">Sessions Completed</div>
            </div>
            <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
              <div className="text-3xl font-bold text-white">
                {insights.total_minutes}
              </div>
              <div className="text-slate-400">Minutes of Practice</div>
            </div>
            <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
              <div className="text-3xl font-bold text-orange-400">
                🔥 {insights.streak_days}
              </div>
              <div className="text-slate-400">Day Streak</div>
            </div>
          </motion.div>
        )}


        {/* Session Types */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-8"
        >
          <h2 className="text-xl font-semibold text-white mb-4">
            Start a Session
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {SESSION_TYPES.map((session, index) => (
              <motion.button
                key={session.id}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.1 * index }}
                onClick={() => setActiveSession(session.id)}
                className={`relative overflow-hidden rounded-xl p-6 text-left transition-transform hover:scale-105 bg-gradient-to-br ${session.color}`}
              >
                <div className="text-4xl mb-3">{session.icon}</div>
                <h3 className="text-lg font-semibold text-white mb-1">
                  {session.name}
                </h3>
                <p className="text-sm text-white/80">{session.description}</p>
                <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/2" />
              </motion.button>
            ))}
          </div>
        </motion.div>

        {/* Insights & Recommendations */}
        {insights && insights.recommendations.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="grid grid-cols-1 lg:grid-cols-2 gap-6"
          >
            {/* Top Patterns */}
            {insights.top_distortions.length > 0 && (
              <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
                <h3 className="text-lg font-semibold text-white mb-4">
                  🧠 Patterns to Work On
                </h3>
                <div className="space-y-3">
                  {insights.top_distortions.slice(0, 3).map(([pattern, count]) => (
                    <div
                      key={pattern}
                      className="flex items-center justify-between"
                    >
                      <span className="text-slate-300 capitalize">
                        {pattern.replace(/_/g, " ")}
                      </span>
                      <span className="text-slate-500 text-sm">
                        {count} occurrences
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Recommendations */}
            <div className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
              <h3 className="text-lg font-semibold text-white mb-4">
                💡 Personalized Tips
              </h3>
              <ul className="space-y-2">
                {insights.recommendations.map((rec, i) => (
                  <li key={i} className="flex items-start gap-2 text-slate-300">
                    <span className="text-green-400">✓</span>
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          </motion.div>
        )}

        {/* Quick Actions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="mt-8 flex flex-wrap gap-3"
        >
          <QuickActionButton
            icon="🫁"
            label="Breathing Exercise"
            onClick={() => window.open("/api/v1/wellness/breathing/box")}
          />
          <QuickActionButton
            icon="✨"
            label="Daily Affirmation"
            onClick={() => setActiveSession("general")}
          />
          <QuickActionButton
            icon="📓"
            label="Journal Prompt"
            onClick={() => setActiveSession("general")}
          />
          <QuickActionButton
            icon="🎯"
            label="5-4-3-2-1 Grounding"
            onClick={() => setActiveSession("mindfulness")}
          />
        </motion.div>
      </div>
    </div>
  );
}

function QuickActionButton({
  icon,
  label,
  onClick,
}: {
  icon: string;
  label: string;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className="flex items-center gap-2 px-4 py-2 bg-slate-700/50 hover:bg-slate-600/50 text-white rounded-lg transition"
    >
      <span>{icon}</span>
      <span>{label}</span>
    </button>
  );
}

export default WellnessDashboard;
