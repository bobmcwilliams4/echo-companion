"use client";

import React, { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface Message {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: Date;
  patterns?: CognitivePattern[];
  emotion?: EmotionalState;
}

interface CognitivePattern {
  type: string;
  confidence: number;
  reframe: string;
}

interface EmotionalState {
  emotion: string;
  intensity: number;
}

interface WellnessChatProps {
  userId: string;
  sessionType?: "general" | "cbt" | "dbt" | "mindfulness" | "crisis";
  onSessionEnd?: (summary: string) => void;
}

const EMOTION_EMOJIS: Record<string, string> = {
  happy: "😊",
  sad: "😢",
  anxious: "😰",
  angry: "😤",
  calm: "😌",
  confused: "😕",
  hopeful: "🌟",
  tired: "😴",
  grateful: "🙏",
  overwhelmed: "😵",
};

const QUICK_EMOTIONS = [
  { emotion: "anxious", label: "Anxious" },
  { emotion: "sad", label: "Sad" },
  { emotion: "angry", label: "Angry" },
  { emotion: "overwhelmed", label: "Overwhelmed" },
  { emotion: "calm", label: "Calm" },
  { emotion: "hopeful", label: "Hopeful" },
];

export function WellnessChat({ 
  userId, 
  sessionType = "general",
  onSessionEnd 
}: WellnessChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [showEmotionPicker, setShowEmotionPicker] = useState(false);
  const [selectedIntensity, setSelectedIntensity] = useState(5);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Start session on mount
  useEffect(() => {
    startSession();
    return () => {
      if (sessionId) endSession();
    };
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const startSession = async () => {
    try {
      const res = await fetch("/api/v1/wellness/session/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: userId, session_type: sessionType }),
      });
      const data = await res.json();
      setSessionId(data.session_id);
      
      // Welcome message
      addMessage({
        role: "assistant",
        content: getWelcomeMessage(sessionType),
      });
    } catch (error) {
      console.error("Failed to start session:", error);
    }
  };

  const endSession = async () => {
    if (!sessionId) return;
    try {
      const res = await fetch(`/api/v1/wellness/session/${sessionId}/end`, {
        method: "POST",
      });
      const data = await res.json();
      onSessionEnd?.(data.summary);
    } catch (error) {
      console.error("Failed to end session:", error);
    }
  };

  const getWelcomeMessage = (type: string): string => {
    const messages: Record<string, string> = {
      general: "Hello! I'm here to support you. How are you feeling today?",
      cbt: "Welcome to our CBT session. We'll work together to identify and reframe unhelpful thought patterns. What's on your mind?",
      dbt: "Let's practice some DBT skills together. Would you like to start with mindfulness, distress tolerance, emotion regulation, or interpersonal effectiveness?",
      mindfulness: "Let's take a moment to ground ourselves in the present. Take a deep breath... How are you feeling right now?",
      crisis: "I'm here for you. You're not alone. Let's take this one moment at a time. Can you tell me what's happening?",
    };
    return messages[type] || messages.general;
  };


  const addMessage = (msg: Partial<Message>) => {
    const newMessage: Message = {
      id: crypto.randomUUID(),
      timestamp: new Date(),
      role: msg.role || "user",
      content: msg.content || "",
      patterns: msg.patterns,
      emotion: msg.emotion,
    };
    setMessages((prev) => [...prev, newMessage]);
  };

  const analyzeAndRespond = async (text: string) => {
    setIsLoading(true);
    try {
      // Analyze for cognitive patterns
      const analysisRes = await fetch("/api/v1/wellness/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const analysis = await analysisRes.json();

      // Build response
      let response = "";
      if (analysis.patterns_detected > 0) {
        const topPattern = analysis.patterns[0];
        response = `I notice some ${topPattern.type.replace(/_/g, " ")} in your thinking. ${analysis.suggested_reframe}`;
      } else {
        response = generateSupportiveResponse(text);
      }

      addMessage({
        role: "assistant",
        content: response,
        patterns: analysis.patterns,
      });
    } catch (error) {
      addMessage({
        role: "assistant",
        content: "I'm here with you. Please continue sharing what's on your mind.",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const generateSupportiveResponse = (text: string): string => {
    const responses = [
      "Thank you for sharing that with me. How does it feel to express this?",
      "I hear you. What would be most helpful for you right now?",
      "That sounds challenging. What emotions are coming up for you?",
      "I appreciate you opening up. Let's explore this together.",
      "Your feelings are valid. What do you need in this moment?",
    ];
    return responses[Math.floor(Math.random() * responses.length)];
  };

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput("");
    addMessage({ role: "user", content: userMessage });
    await analyzeAndRespond(userMessage);
  };

  const handleEmotionLog = async (emotion: string) => {
    if (!sessionId) return;
    
    try {
      await fetch("/api/v1/wellness/emotion/log", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          primary_emotion: emotion,
          intensity: selectedIntensity,
        }),
      });

      addMessage({
        role: "system",
        content: `Logged: ${EMOTION_EMOJIS[emotion] || "💭"} ${emotion} (${selectedIntensity}/10)`,
        emotion: { emotion, intensity: selectedIntensity },
      });

      // Get coping suggestion if intensity is high
      if (selectedIntensity >= 6) {
        const copingRes = await fetch("/api/v1/wellness/coping/suggest", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ emotion, intensity: selectedIntensity }),
        });
        const coping = await copingRes.json();
        
        addMessage({
          role: "assistant",
          content: `Given what you're feeling, here's a technique that might help:\n\n**${coping.technique}** (${coping.category})\n\n${coping.steps?.join("\n") || coping.description}`,
        });
      }

      setShowEmotionPicker(false);
    } catch (error) {
      console.error("Failed to log emotion:", error);
    }
  };

  const requestBreathingExercise = async () => {
    try {
      const res = await fetch("/api/v1/wellness/breathing/box");
      const exercise = await res.json();
      
      addMessage({
        role: "assistant",
        content: `Let's try **${exercise.name}**\n\n${exercise.description}\n\n` +
          `• Inhale for ${exercise.inhale} seconds\n` +
          `• Hold for ${exercise.hold} seconds\n` +
          `• Exhale for ${exercise.exhale} seconds\n` +
          `• Hold for ${exercise.hold_out} seconds\n\n` +
          `Repeat ${exercise.cycles} times. I'll be here when you're done.`,
      });
    } catch (error) {
      console.error("Failed to get breathing exercise:", error);
    }
  };

  const requestAffirmation = async () => {
    try {
      const res = await fetch("/api/v1/wellness/affirmation?category=general");
      const data = await res.json();
      
      addMessage({
        role: "assistant",
        content: `✨ ${data.affirmation}`,
      });
    } catch (error) {
      console.error("Failed to get affirmation:", error);
    }
  };


  return (
    <div className="flex flex-col h-full bg-gradient-to-b from-slate-900 to-slate-800 rounded-2xl overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 bg-slate-800/50 border-b border-slate-700">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-white">ECHO Wellness</h2>
            <p className="text-sm text-slate-400">
              {sessionType.charAt(0).toUpperCase() + sessionType.slice(1)} Session
            </p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={requestBreathingExercise}
              className="px-3 py-1.5 text-sm bg-blue-600/20 text-blue-400 rounded-lg hover:bg-blue-600/30 transition"
            >
              🫁 Breathe
            </button>
            <button
              onClick={requestAffirmation}
              className="px-3 py-1.5 text-sm bg-purple-600/20 text-purple-400 rounded-lg hover:bg-purple-600/30 transition"
            >
              ✨ Affirm
            </button>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        <AnimatePresence>
          {messages.map((msg) => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  msg.role === "user"
                    ? "bg-blue-600 text-white"
                    : msg.role === "system"
                    ? "bg-slate-700/50 text-slate-300 text-sm"
                    : "bg-slate-700 text-white"
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {msg.patterns && msg.patterns.length > 0 && (
                  <div className="mt-2 pt-2 border-t border-slate-600/50">
                    <p className="text-xs text-slate-400">
                      Patterns: {msg.patterns.map((p) => p.type.replace(/_/g, " ")).join(", ")}
                    </p>
                  </div>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        
        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex justify-start"
          >
            <div className="bg-slate-700 rounded-2xl px-4 py-3">
              <div className="flex gap-1">
                <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" />
                <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce delay-100" />
                <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce delay-200" />
              </div>
            </div>
          </motion.div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Emotion Picker */}
      <AnimatePresence>
        {showEmotionPicker && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="bg-slate-800/80 border-t border-slate-700 px-4 py-3"
          >
            <div className="mb-3">
              <label className="text-sm text-slate-400 mb-1 block">
                Intensity: {selectedIntensity}/10
              </label>
              <input
                type="range"
                min="1"
                max="10"
                value={selectedIntensity}
                onChange={(e) => setSelectedIntensity(Number(e.target.value))}
                className="w-full accent-blue-500"
              />
            </div>
            <div className="flex flex-wrap gap-2">
              {QUICK_EMOTIONS.map(({ emotion, label }) => (
                <button
                  key={emotion}
                  onClick={() => handleEmotionLog(emotion)}
                  className="px-3 py-1.5 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-sm transition"
                >
                  {EMOTION_EMOJIS[emotion]} {label}
                </button>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Input */}
      <div className="p-4 bg-slate-800/50 border-t border-slate-700">
        <div className="flex gap-2">
          <button
            onClick={() => setShowEmotionPicker(!showEmotionPicker)}
            className={`p-3 rounded-xl transition ${
              showEmotionPicker
                ? "bg-blue-600 text-white"
                : "bg-slate-700 text-slate-300 hover:bg-slate-600"
            }`}
          >
            💭
          </button>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Share what's on your mind..."
            className="flex-1 bg-slate-700 text-white rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 placeholder-slate-400"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed transition"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}

export default WellnessChat;
