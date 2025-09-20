"use client";

import { useState, useRef, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import {
  Search,
  Play,
  RotateCcw,
  MessageCircle,
  Award,
  Send,
  Stethoscope,
  Heart,
  Brain,
  UserCheck,
} from "lucide-react";

export function DemoSection() {
  const [activeDemo, setActiveDemo] = useState<
    "database" | "quiz" | "simulation"
  >("database");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [isFlipped, setIsFlipped] = useState(false);
  const [currentQuiz, setCurrentQuiz] = useState<any>(null);
  const [isGeneratingQuiz, setIsGeneratingQuiz] = useState(false);

  // Patient simulation state
  const [simulationSession, setSimulationSession] = useState<any>(null);
  const [chatMessages, setChatMessages] = useState<any[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [empathyScore, setEmpathyScore] = useState(85);
  const [diagnosticAccuracy, setDiagnosticAccuracy] = useState(75);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    try {
      const response = await fetch("/api/medical-search", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ symptoms: searchQuery }),
      });

      const data = await response.json();
      setSearchResults(data);
    } catch (error) {
      console.error("Search error:", error);
      // Fallback results for demo
      setSearchResults({
        conditions: [
          {
            name: "Common Cold",
            confidence: 85,
            description: "Viral upper respiratory tract infection",
          },
          {
            name: "Influenza",
            confidence: 75,
            description: "Viral infection affecting respiratory system",
          },
        ],
        recommendations: [
          "Rest and adequate hydration",
          "Monitor symptoms and seek medical advice if worsening",
        ],
      });
    } finally {
      setIsSearching(false);
    }
  };

  const generateQuiz = async () => {
    setIsGeneratingQuiz(true);
    setIsFlipped(false);

    try {
      const response = await fetch("/api/quiz", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          topic: "general medicine",
          difficulty: "moderate",
          questionType: "mcq",
        }),
      });

      const data = await response.json();
      if (data.success) {
        setCurrentQuiz(data.quiz);
      }
    } catch (error) {
      console.error("Quiz generation error:", error);
      // Fallback quiz
      setCurrentQuiz({
        question:
          "What is the most common cause of chest pain in young adults?",
        options: [
          "Myocardial infarction",
          "Costochondritis",
          "Pulmonary embolism",
          "Aortic dissection",
        ],
        correct_answer: "Costochondritis",
        explanation:
          "Costochondritis is indeed the most common cause of chest pain in young, healthy adults.",
      });
    } finally {
      setIsGeneratingQuiz(false);
    }
  };

  const startPatientSimulation = async () => {
    setIsChatLoading(true);
    setChatMessages([]);

    try {
      const response = await fetch("/api/patient-simulation", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ action: "start" }),
      });

      const data = await response.json();
      if (data.success) {
        setSimulationSession(data);
        setEmpathyScore(data.empathyScore);
        setDiagnosticAccuracy(data.diagnosticAccuracy);

        // Add patient introduction message
        setChatMessages([
          {
            id: 1,
            sender: "patient",
            message: data.patient.introduction,
            timestamp: new Date(),
          },
        ]);
      }
    } catch (error) {
      console.error("Simulation start error:", error);
      // Fallback simulation
      setSimulationSession({
        sessionId: "demo_session",
        patient: {
          patient_name: "Sarah Chen",
          patient_age: 28,
          introduction:
            "Hello doctor, I'm Sarah. I'm 28 years old. I've been experiencing severe headaches for the past week.",
        },
      });
      setChatMessages([
        {
          id: 1,
          sender: "patient",
          message:
            "Hello doctor, I'm Sarah. I'm 28 years old. I've been experiencing severe headaches for the past week.",
          timestamp: new Date(),
        },
      ]);
    } finally {
      setIsChatLoading(false);
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim() || !simulationSession) return;

    const userMessage = {
      id: chatMessages.length + 1,
      sender: "doctor",
      message: chatInput,
      timestamp: new Date(),
    };

    setChatMessages((prev) => [...prev, userMessage]);
    const currentInput = chatInput;
    setChatInput("");
    setIsChatLoading(true);

    try {
      const response = await fetch("/api/patient-simulation", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          action: "send_message",
          sessionId: simulationSession.sessionId,
          message: currentInput,
          messageType: "question",
        }),
      });

      const data = await response.json();
      if (data.success) {
        const patientMessage = {
          id: chatMessages.length + 2,
          sender: "patient",
          message: data.patientResponse,
          timestamp: new Date(),
        };

        setChatMessages((prev) => [...prev, patientMessage]);
        setEmpathyScore(data.empathyScore);
        setDiagnosticAccuracy(data.diagnosticAccuracy);
      }
    } catch (error) {
      console.error("Chat error:", error);
      // Fallback response
      const fallbackResponse = {
        id: chatMessages.length + 2,
        sender: "patient",
        message:
          "I'm not sure how to answer that. Could you ask me something else about my symptoms?",
        timestamp: new Date(),
      };
      setChatMessages((prev) => [...prev, fallbackResponse]);
    } finally {
      setIsChatLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (activeDemo === "database") {
        handleSearch();
      } else if (activeDemo === "simulation") {
        sendChatMessage();
      }
    }
  };

  const demoContent = {
    database: {
      title: "AI Medical Database",
      description: "Search symptoms and get intelligent medical insights",
      component: (
        <div className="space-y-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-muted-foreground" />
            <Input
              placeholder="Enter symptoms (e.g., chest pain, shortness of breath)"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              className="pl-10"
              disabled={isSearching}
            />
            <Button
              onClick={handleSearch}
              disabled={isSearching || !searchQuery.trim()}
              className="absolute right-2 top-1/2 transform -translate-y-1/2 h-8"
              size="sm"
            >
              {isSearching ? "Searching..." : "Search"}
            </Button>
          </div>

          {searchResults && (
            <div className="space-y-3 animate-slide-up">
              <div className="p-4 bg-accent/10 rounded-lg border border-accent/20">
                <h4 className="font-semibold text-accent mb-2 flex items-center">
                  <Heart className="w-4 h-4 mr-2" />
                  Possible Conditions
                </h4>
                <div className="space-y-2">
                  {searchResults.conditions?.map(
                    (condition: any, index: number) => (
                      <div
                        key={index}
                        className="flex items-center justify-between"
                      >
                        <Badge variant="secondary">{condition.name}</Badge>
                        <span className="text-sm text-muted-foreground">
                          {condition.confidence}%
                        </span>
                      </div>
                    ),
                  )}
                </div>
              </div>

              {searchResults.recommendations && (
                <div className="p-4 bg-secondary/10 rounded-lg border border-secondary/20">
                  <h4 className="font-semibold text-secondary mb-2 flex items-center">
                    <UserCheck className="w-4 h-4 mr-2" />
                    Recommendations
                  </h4>
                  <ul className="text-sm space-y-1">
                    {searchResults.recommendations.map(
                      (rec: string, index: number) => (
                        <li key={index}>• {rec}</li>
                      ),
                    )}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      ),
    },
    quiz: {
      title: "Interactive Quiz Generator",
      description: "AI-generated medical quizzes with instant feedback",
      component: (
        <div className="space-y-4">
          <div className="flex justify-center mb-4">
            <Button
              onClick={generateQuiz}
              disabled={isGeneratingQuiz}
              className="flex items-center gap-2"
            >
              <RotateCcw className="w-4 h-4" />
              {isGeneratingQuiz ? "Generating..." : "Generate New Question"}
            </Button>
          </div>

          {currentQuiz && (
            <Card
              className={`cursor-pointer transition-all duration-500 ${isFlipped ? "animate-card-flip" : ""}`}
            >
              <CardHeader>
                <CardTitle className="text-lg">Medical Quiz Question</CardTitle>
              </CardHeader>
              <CardContent>
                {!isFlipped ? (
                  <div>
                    <p className="mb-4 font-medium">{currentQuiz.question}</p>
                    {currentQuiz.options && (
                      <div className="space-y-2">
                        {currentQuiz.options.map(
                          (option: string, index: number) => (
                            <Button
                              key={index}
                              variant="outline"
                              className="w-full justify-start bg-transparent"
                              onClick={() => setIsFlipped(true)}
                            >
                              {String.fromCharCode(65 + index)}) {option}
                            </Button>
                          ),
                        )}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="text-center animate-slide-up">
                    <div className="w-16 h-16 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-4">
                      <Award className="w-8 h-8 text-white" />
                    </div>
                    <h3 className="text-lg font-semibold text-green-600 mb-2">
                      Correct Answer!
                    </h3>
                    <p className="text-sm font-medium mb-2">
                      {currentQuiz.correct_answer}
                    </p>
                    <p className="text-sm text-muted-foreground mb-4">
                      {currentQuiz.explanation}
                    </p>
                    <Button onClick={() => setIsFlipped(false)} size="sm">
                      <RotateCcw className="w-4 h-4 mr-2" />
                      Try Again
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>
      ),
    },
    simulation: {
      title: "AI Patient Simulation",
      description: "Interactive virtual patients for clinical training",
      component: (
        <div className="space-y-4">
          {!simulationSession ? (
            <div className="bg-gradient-to-br from-muted to-accent/10 rounded-lg p-6 text-center">
              <div className="w-20 h-20 bg-gradient-to-br from-accent to-secondary rounded-full mx-auto mb-4 flex items-center justify-center animate-float">
                <MessageCircle className="w-10 h-10 text-white" />
              </div>
              <h4 className="font-semibold mb-2">
                Start AI Patient Consultation
              </h4>
              <p className="text-sm text-muted-foreground mb-4">
                Begin an interactive consultation with a virtual patient powered
                by AI
              </p>
              <Button
                onClick={startPatientSimulation}
                disabled={isChatLoading}
                className="flex items-center gap-2"
              >
                <Play className="w-4 h-4" />
                {isChatLoading ? "Starting..." : "Start Consultation"}
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Patient Info Header */}
              <div className="bg-accent/10 rounded-lg p-4 border border-accent/20">
                <h4 className="font-semibold text-accent mb-1">
                  Patient: {simulationSession.patient.patient_name}
                </h4>
                <p className="text-sm text-muted-foreground">
                  Age: {simulationSession.patient.patient_age} | Session:{" "}
                  {simulationSession.sessionId}
                </p>
              </div>

              {/* Chat Interface */}
              <Card className="h-64">
                <CardHeader className="pb-2">
                  <CardTitle className="text-lg flex items-center">
                    <MessageCircle className="w-5 h-5 mr-2" />
                    Consultation Chat
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <ScrollArea className="h-32 px-4">
                    <div className="space-y-3">
                      {chatMessages.map((message) => (
                        <div
                          key={message.id}
                          className={`flex ${message.sender === "doctor" ? "justify-end" : "justify-start"}`}
                        >
                          <div
                            className={`max-w-[80%] p-3 rounded-lg text-sm ${
                              message.sender === "doctor"
                                ? "bg-primary text-primary-foreground"
                                : "bg-muted"
                            }`}
                          >
                            <div className="font-medium text-xs opacity-70 mb-1">
                              {message.sender === "doctor"
                                ? "You"
                                : simulationSession.patient.patient_name}
                            </div>
                            {message.message}
                          </div>
                        </div>
                      ))}
                      {isChatLoading && (
                        <div className="flex justify-start">
                          <div className="bg-muted p-3 rounded-lg text-sm">
                            <div className="flex items-center gap-1">
                              <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"></div>
                              <div
                                className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                                style={{ animationDelay: "0.1s" }}
                              ></div>
                              <div
                                className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                                style={{ animationDelay: "0.2s" }}
                              ></div>
                            </div>
                          </div>
                        </div>
                      )}
                      <div ref={messagesEndRef} />
                    </div>
                  </ScrollArea>

                  <Separator />

                  <div className="p-4">
                    <div className="flex gap-2">
                      <Input
                        placeholder="Ask the patient a question..."
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        onKeyPress={handleKeyPress}
                        disabled={isChatLoading}
                        className="flex-1"
                      />
                      <Button
                        onClick={sendChatMessage}
                        disabled={isChatLoading || !chatInput.trim()}
                        size="sm"
                      >
                        <Send className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Scores */}
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center p-3 bg-accent/10 rounded-lg">
                  <div className="text-2xl font-bold text-accent">
                    {empathyScore}%
                  </div>
                  <div className="text-xs text-muted-foreground">
                    Empathy Score
                  </div>
                </div>
                <div className="text-center p-3 bg-secondary/10 rounded-lg">
                  <div className="text-2xl font-bold text-secondary">
                    {diagnosticAccuracy}%
                  </div>
                  <div className="text-xs text-muted-foreground">
                    Diagnostic Accuracy
                  </div>
                </div>
              </div>

              {/* Quick Actions */}
              <div className="flex gap-2 justify-center">
                <Button
                  size="sm"
                  variant="outline"
                  className="flex items-center gap-1"
                >
                  <Stethoscope className="w-4 h-4" />
                  Physical Exam
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  className="flex items-center gap-1"
                >
                  <Brain className="w-4 h-4" />
                  Order Tests
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => {
                    setSimulationSession(null);
                    setChatMessages([]);
                    setChatInput("");
                  }}
                >
                  End Session
                </Button>
              </div>
            </div>
          )}
        </div>
      ),
    },
  };

  return (
    <section id="demo" className="py-24 bg-muted/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4 text-balance">
            Experience Lucra in Action
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
            Explore our interactive demos to see how AI transforms medical
            education.
          </p>
        </div>

        {/* Demo Selector */}
        <div className="flex justify-center mb-8">
          <div className="flex bg-card border border-border rounded-lg p-1">
            {Object.entries(demoContent).map(([key, content]) => (
              <Button
                key={key}
                variant={activeDemo === key ? "default" : "ghost"}
                size="sm"
                onClick={() => setActiveDemo(key as any)}
                className={activeDemo === key ? "animate-pulse-glow" : ""}
              >
                {content.title}
              </Button>
            ))}
          </div>
        </div>

        {/* Demo Content */}
        <div className="max-w-2xl mx-auto">
          <Card className="animate-slide-up">
            <CardHeader className="text-center">
              <CardTitle className="text-2xl">
                {demoContent[activeDemo].title}
              </CardTitle>
              <p className="text-muted-foreground">
                {demoContent[activeDemo].description}
              </p>
            </CardHeader>
            <CardContent>{demoContent[activeDemo].component}</CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
}
