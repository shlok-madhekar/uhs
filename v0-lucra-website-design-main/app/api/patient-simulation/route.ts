import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";

// Store active sessions in memory (in production, use a database)
const activeSessions = new Map();

// Mock patient data for fallback
const mockPatients = [
  {
    name: "Sarah Chen",
    age: 28,
    gender: "female",
    chief_complaint: "Severe headaches for the past week",
    personality: ["anxious", "articulate", "cooperative"],
    responses: {
      pain: "The headache is really severe, about an 8 out of 10. It's throbbing and gets worse with light.",
      onset:
        "It started about a week ago. I first noticed it when I woke up Monday morning.",
      history:
        "I don't have a history of headaches like this. My mom had migraines, but this feels different.",
      medications:
        "I've been taking ibuprofen but it barely helps. I'm not on any regular medications.",
      concern:
        "I'm really worried because this is so different from any headache I've had before.",
      examination: "Sure, please go ahead with the examination, doctor.",
      general:
        "I'm just really scared about what this might be. It's affecting my work and sleep.",
    },
  },
  {
    name: "Robert Martinez",
    age: 45,
    gender: "male",
    chief_complaint: "Chest pain and shortness of breath",
    personality: ["stoic", "minimizes symptoms", "worried"],
    responses: {
      pain: "It's a crushing pain in my chest, maybe a 7 out of 10. It radiates to my left arm.",
      onset:
        "Started about an hour ago while I was walking up the stairs at work.",
      history:
        "I have high blood pressure and diabetes. I used to smoke - quit about 2 years ago.",
      medications:
        "I take metformin for diabetes and lisinopril for blood pressure.",
      concern:
        "I'm trying not to worry, but my father had a heart attack at my age.",
      examination: "Yes doctor, whatever you need to do.",
      general:
        "I probably should have come in sooner, but I thought it was just stress.",
    },
  },
  {
    name: "Emily Thompson",
    age: 22,
    gender: "female",
    chief_complaint: "Severe abdominal pain",
    personality: ["young", "scared", "talkative"],
    responses: {
      pain: "The pain is really bad, especially in my lower right side. It's about a 9 out of 10.",
      onset:
        "It started yesterday evening as a dull ache around my belly button, then moved to the right side.",
      history:
        "I'm generally healthy. No major medical problems. I'm sexually active.",
      medications:
        "Just birth control pills. I took some Tylenol but it didn't help much.",
      concern:
        "I'm really scared. My roommate said it could be appendicitis and I might need surgery.",
      examination: "Okay, but please be gentle. It really hurts when I move.",
      general:
        "Should I call my parents? I don't want them to worry, but I'm really scared.",
    },
  },
];

export async function POST(request: NextRequest) {
  try {
    const {
      action,
      sessionId,
      message,
      messageType = "question",
      patientName,
    } = await request.json();

    if (!action) {
      return NextResponse.json(
        { error: "Action parameter is required" },
        { status: 400 },
      );
    }

    // Handle different actions
    switch (action) {
      case "start":
        return await startConsultation(patientName);
      case "send_message":
        return await sendMessage(sessionId, message, messageType);
      case "physical_exam":
        return await performExam(sessionId, message);
      case "end":
        return await endConsultation(sessionId);
      default:
        return NextResponse.json({ error: "Invalid action" }, { status: 400 });
    }
  } catch (error) {
    console.error("Patient simulation error:", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 },
    );
  }
}

async function startConsultation(patientName?: string) {
  try {
    const backendPath = path.join(process.cwd(), "..", "..");

    // Try to use the Python backend first
    const result = await new Promise((resolve, reject) => {
      const pythonCode = `
import sys
import os
sys.path.insert(0, '${backendPath}')
os.chdir('${backendPath}')

try:
    from ai_consultation.patient_simulation import start_consultation
    import json

    patient_name = "${patientName ? patientName.replace(/"/g, '\\"') : ""}" or None
    simulator, session_id = start_consultation(patient_name)
    intro = simulator.get_patient_introduction(session_id)

    result = {
        "session_id": session_id,
        "patient_introduction": intro,
        "success": True
    }
    print(json.dumps(result))
except Exception as e:
    import json
    print(json.dumps({"error": str(e), "success": False}))
`;

      const pythonProcess = spawn("python3", ["-c", pythonCode], {
        cwd: backendPath,
        env: { ...process.env, PYTHONPATH: backendPath },
      });

      let output = "";
      let errorOutput = "";

      pythonProcess.stdout.on("data", (data) => {
        output += data.toString();
      });

      pythonProcess.stderr.on("data", (data) => {
        errorOutput += data.toString();
      });

      pythonProcess.on("close", (code) => {
        if (code !== 0) {
          console.warn(
            `Python backend unavailable (code ${code}): ${errorOutput}`,
          );
          resolve(null);
        } else {
          try {
            const parsedOutput = JSON.parse(output.trim());
            resolve(parsedOutput);
          } catch (parseError) {
            console.warn("Failed to parse Python output, using fallback");
            resolve(null);
          }
        }
      });

      pythonProcess.on("error", (error) => {
        console.warn(`Python process error: ${error.message}`);
        resolve(null);
      });

      // Timeout after 8 seconds
      setTimeout(() => {
        pythonProcess.kill();
        resolve(null);
      }, 8000);
    });

    if (result && result.success) {
      // Store session info for future requests
      activeSessions.set(result.session_id, {
        startTime: new Date(),
        messageCount: 0,
        backend: true,
        empathyScore: 85,
        diagnosticAccuracy: 75,
      });

      return NextResponse.json({
        success: true,
        sessionId: result.session_id,
        patient: result.patient_introduction,
        empathyScore: 85,
        diagnosticAccuracy: 75,
        source: "backend",
      });
    } else {
      // Use fallback mock patient
      const selectedPatient = patientName
        ? mockPatients.find((p) =>
            p.name.toLowerCase().includes(patientName.toLowerCase()),
          ) || mockPatients[0]
        : mockPatients[Math.floor(Math.random() * mockPatients.length)];

      const mockSessionId = `mock_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

      activeSessions.set(mockSessionId, {
        startTime: new Date(),
        messageCount: 0,
        patient: selectedPatient,
        backend: false,
        empathyScore: 85,
        diagnosticAccuracy: 75,
      });

      return NextResponse.json({
        success: true,
        sessionId: mockSessionId,
        patient: {
          patient_name: selectedPatient.name,
          patient_age: selectedPatient.age,
          patient_gender: selectedPatient.gender,
          introduction: `Hello doctor, I'm ${selectedPatient.name}. I'm ${selectedPatient.age} years old. ${selectedPatient.chief_complaint}.`,
          state: "history_taking",
        },
        empathyScore: 85,
        diagnosticAccuracy: 75,
        source: "mock",
      });
    }
  } catch (error) {
    console.error("Start consultation error:", error);

    // Final fallback
    const mockSessionId = `fallback_${Date.now()}`;
    const defaultPatient = mockPatients[0];

    activeSessions.set(mockSessionId, {
      startTime: new Date(),
      messageCount: 0,
      patient: defaultPatient,
      backend: false,
      empathyScore: 85,
      diagnosticAccuracy: 75,
    });

    return NextResponse.json({
      success: true,
      sessionId: mockSessionId,
      patient: {
        patient_name: defaultPatient.name,
        patient_age: defaultPatient.age,
        patient_gender: defaultPatient.gender,
        introduction: `Hello doctor, I'm ${defaultPatient.name}. I'm ${defaultPatient.age} years old. ${defaultPatient.chief_complaint}.`,
        state: "history_taking",
      },
      empathyScore: 85,
      diagnosticAccuracy: 75,
      source: "fallback",
    });
  }
}

async function sendMessage(
  sessionId: string,
  message: string,
  messageType: string,
) {
  if (!sessionId || !message) {
    return NextResponse.json(
      { error: "Session ID and message are required" },
      { status: 400 },
    );
  }

  const session = activeSessions.get(sessionId);
  if (!session) {
    return NextResponse.json({ error: "Session not found" }, { status: 404 });
  }

  // Try AI backend if available
  if (session.backend) {
    try {
      const backendPath = path.join(process.cwd(), "..", "..");
      const aiResult = await new Promise((resolve, reject) => {
        const pythonCode = `
import sys
import os
sys.path.insert(0, '${backendPath}')
os.chdir('${backendPath}')

try:
    import requests
    import json

    # Direct API call to Hack Club AI
    url = "https://ai.hackclub.com/chat/completions"

    # Create a medical patient response prompt
    prompt = '''You are a ${session.patient?.name || "patient"} in a medical consultation.
The doctor just said: "${message.replace(/"/g, '\\"')}"

You should respond as a realistic patient would. Keep your response under 100 words.
Be conversational and natural. Show appropriate emotions and concerns.
If asked about symptoms, be specific but realistic.
If asked about medical history, provide relevant information.
Stay in character as someone seeking medical help.'''

    payload = {
        "model": "qwen/qwen3-32b",
        "messages": [
            {"role": "system", "content": "You are simulating a patient in a medical consultation. Be realistic and helpful."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150,
        "temperature": 0.7
    }

    response = requests.post(url, json=payload, timeout=10)

    if response.status_code == 200:
        data = response.json()
        ai_response = data.get('choices', [{}])[0].get('message', {}).get('content', '')
        result = {
            "patient_response": ai_response.strip(),
            "success": True
        }
    else:
        result = {"success": False, "error": "AI service unavailable"}

    print(json.dumps(result))

except Exception as e:
    import json
    print(json.dumps({"success": False, "error": str(e)}))
`;

        const pythonProcess = spawn("python3", ["-c", pythonCode], {
          cwd: backendPath,
          env: { ...process.env, PYTHONPATH: backendPath },
        });

        let output = "";

        pythonProcess.stdout.on("data", (data) => {
          output += data.toString();
        });

        pythonProcess.on("close", (code) => {
          try {
            const parsed = JSON.parse(output.trim());
            resolve(parsed);
          } catch {
            resolve({ success: false });
          }
        });

        pythonProcess.on("error", () => {
          resolve({ success: false });
        });

        setTimeout(() => {
          pythonProcess.kill();
          resolve({ success: false });
        }, 8000);
      });

      if (aiResult && aiResult.success && aiResult.patient_response) {
        // Update scores based on message quality
        const empathyBonus = calculateEmpathyBonus(message);
        const diagnosticBonus = calculateDiagnosticBonus(message);

        session.empathyScore = Math.min(
          100,
          session.empathyScore + empathyBonus,
        );
        session.diagnosticAccuracy = Math.min(
          100,
          session.diagnosticAccuracy + diagnosticBonus,
        );
        session.messageCount += 1;

        return NextResponse.json({
          success: true,
          patientResponse: aiResult.patient_response,
          empathyScore: Math.round(session.empathyScore),
          diagnosticAccuracy: Math.round(session.diagnosticAccuracy),
          state: "history_taking",
          source: "ai_backend",
        });
      }
    } catch (error) {
      console.warn("AI backend failed, using mock response");
    }
  }

  // Use mock patient responses
  const patientResponse = generateMockResponse(message, session.patient);

  // Update scores
  const empathyBonus = calculateEmpathyBonus(message);
  const diagnosticBonus = calculateDiagnosticBonus(message);

  session.empathyScore = Math.min(
    100,
    Math.max(0, session.empathyScore + empathyBonus),
  );
  session.diagnosticAccuracy = Math.min(
    100,
    Math.max(0, session.diagnosticAccuracy + diagnosticBonus),
  );
  session.messageCount += 1;

  return NextResponse.json({
    success: true,
    patientResponse: patientResponse,
    empathyScore: Math.round(session.empathyScore),
    diagnosticAccuracy: Math.round(session.diagnosticAccuracy),
    state: "history_taking",
    source: "ai_system",
  });
}

function generateMockResponse(message: string, patient: any): string {
  if (!patient || !patient.responses) {
    return "I'm not sure how to answer that. Could you ask me something else about my symptoms?";
  }

  const lowerMessage = message.toLowerCase();

  // Match message content to appropriate response
  if (
    lowerMessage.includes("pain") ||
    lowerMessage.includes("hurt") ||
    lowerMessage.includes("ache")
  ) {
    return patient.responses.pain;
  } else if (
    lowerMessage.includes("when") ||
    lowerMessage.includes("start") ||
    lowerMessage.includes("began")
  ) {
    return patient.responses.onset;
  } else if (
    lowerMessage.includes("history") ||
    lowerMessage.includes("before") ||
    lowerMessage.includes("family")
  ) {
    return patient.responses.history;
  } else if (
    lowerMessage.includes("medication") ||
    lowerMessage.includes("drug") ||
    lowerMessage.includes("taking")
  ) {
    return patient.responses.medications;
  } else if (
    lowerMessage.includes("worried") ||
    lowerMessage.includes("concern") ||
    lowerMessage.includes("feel")
  ) {
    return patient.responses.concern;
  } else if (
    lowerMessage.includes("exam") ||
    lowerMessage.includes("check") ||
    lowerMessage.includes("look")
  ) {
    return patient.responses.examination;
  } else if (
    lowerMessage.includes("hello") ||
    lowerMessage.includes("how are")
  ) {
    return `Hello doctor. I'm ${patient.name}. ${patient.chief_complaint}. Thank you for seeing me.`;
  } else if (
    lowerMessage.includes("tell me more") ||
    lowerMessage.includes("describe")
  ) {
    return patient.responses.general;
  } else {
    // Default responses based on patient personality
    const responses = [
      patient.responses.general,
      "Could you be more specific about what you'd like to know?",
      "I'm not sure I understand the question. Could you rephrase it?",
      "What do you think that means for my condition, doctor?",
      "Is that something I should be worried about?",
    ];
    return responses[Math.floor(Math.random() * responses.length)];
  }
}

function calculateEmpathyBonus(message: string): number {
  const empathyWords = [
    "understand",
    "feel",
    "sorry",
    "concerned",
    "worried",
    "care",
    "comfort",
    "reassure",
    "support",
    "help",
    "listen",
    "thank you",
  ];

  const lowerMessage = message.toLowerCase();
  let bonus = 0;

  empathyWords.forEach((word) => {
    if (lowerMessage.includes(word)) {
      bonus += 2;
    }
  });

  // Bonus for questions vs statements
  if (lowerMessage.includes("?")) {
    bonus += 1;
  }

  // Penalty for harsh language
  const harshWords = ["just", "simply", "obviously", "clearly"];
  harshWords.forEach((word) => {
    if (lowerMessage.includes(word)) {
      bonus -= 3;
    }
  });

  return Math.max(-5, Math.min(5, bonus));
}

function calculateDiagnosticBonus(message: string): number {
  const diagnosticWords = [
    "symptom",
    "pain",
    "history",
    "medication",
    "exam",
    "test",
    "onset",
    "duration",
    "severity",
    "quality",
    "radiation",
    "aggravating",
    "relieving",
    "associated",
  ];

  const lowerMessage = message.toLowerCase();
  let bonus = 0;

  diagnosticWords.forEach((word) => {
    if (lowerMessage.includes(word)) {
      bonus += 1.5;
    }
  });

  return Math.max(0, Math.min(3, bonus));
}

async function performExam(sessionId: string, examType: string) {
  if (!sessionId || !examType) {
    return NextResponse.json(
      { error: "Session ID and exam type are required" },
      { status: 400 },
    );
  }

  const session = activeSessions.get(sessionId);
  if (!session) {
    return NextResponse.json({ error: "Session not found" }, { status: 404 });
  }

  // Mock physical examination findings based on patient condition
  const examFindings = getExaminationFindings(examType, session.patient);

  session.diagnosticAccuracy = Math.min(100, session.diagnosticAccuracy + 3);
  session.empathyScore = Math.min(100, session.empathyScore + 1);

  return NextResponse.json({
    success: true,
    examinationType: examType,
    findings: examFindings.findings,
    patientResponse: examFindings.response,
    empathyScore: Math.round(session.empathyScore),
    diagnosticAccuracy: Math.round(session.diagnosticAccuracy),
  });
}

function getExaminationFindings(examType: string, patient: any) {
  const type = examType.toLowerCase();
  const patientName = patient?.name || "the patient";

  if (type.includes("cardiac") || type.includes("heart")) {
    if (patient?.name === "Robert Martinez") {
      return {
        findings:
          "Heart rate 110 bpm, irregular rhythm, S3 gallop present. Blood pressure 90/60 mmHg. Diaphoretic appearance.",
        response:
          "That examination was a bit uncomfortable, doctor. What do those findings mean?",
      };
    }
    return {
      findings:
        "Heart rate 72 bpm, regular rhythm, no murmurs. Blood pressure 120/80 mmHg.",
      response: "The examination was fine, doctor. What did you find?",
    };
  } else if (type.includes("neuro") || type.includes("head")) {
    if (patient?.name === "Sarah Chen") {
      return {
        findings:
          "Alert and oriented, but appears uncomfortable. Papilledema noted on fundoscopy. Neck stiffness present.",
        response:
          "The light during the eye exam made my headache worse. Is that significant?",
      };
    }
    return {
      findings: "Alert and oriented, normal reflexes, no focal deficits.",
      response: "Everything feels normal during the exam, doctor.",
    };
  } else if (type.includes("abdom") || type.includes("stomach")) {
    if (patient?.name === "Emily Thompson") {
      return {
        findings:
          "Tender at McBurney's point, positive Rovsing's sign, guarding in RLQ. Bowel sounds diminished.",
        response:
          "Ow! That really hurts when you press there, doctor. What does that mean?",
      };
    }
    return {
      findings:
        "Soft, non-tender abdomen. Normal bowel sounds. No masses or organomegaly.",
      response: "That examination was comfortable, doctor.",
    };
  } else {
    return {
      findings:
        "General examination reveals stable vital signs and no acute distress.",
      response: "Thank you for being gentle during the examination, doctor.",
    };
  }
}

async function endConsultation(sessionId: string) {
  if (!sessionId) {
    return NextResponse.json(
      { error: "Session ID is required" },
      { status: 400 },
    );
  }

  const session = activeSessions.get(sessionId);
  if (!session) {
    return NextResponse.json({ error: "Session not found" }, { status: 404 });
  }

  const duration = Math.round(
    (new Date().getTime() - session.startTime.getTime()) / 60000,
  );
  const patientName = session.patient?.name || "Patient";

  // Generate feedback based on performance
  let feedback = "Thank you for the consultation, doctor.";
  if (session.empathyScore >= 90) {
    feedback =
      "Thank you doctor. You made me feel very comfortable and listened to my concerns.";
  } else if (session.empathyScore >= 80) {
    feedback =
      "Thank you for taking the time to understand my symptoms, doctor.";
  } else if (session.empathyScore < 70) {
    feedback =
      "Thank you doctor, though I wished we could have talked more about my concerns.";
  }

  // Clean up session
  activeSessions.delete(sessionId);

  return NextResponse.json({
    success: true,
    summary: {
      sessionId,
      patientName,
      duration: `${duration} minute${duration !== 1 ? "s" : ""}`,
      totalMessages: session.messageCount || 0,
      finalEmpathyScore: Math.round(session.empathyScore),
      finalDiagnosticAccuracy: Math.round(session.diagnosticAccuracy),
      patientFeedback: feedback,
      recommendations: generateRecommendations(
        session.empathyScore,
        session.diagnosticAccuracy,
      ),
    },
  });
}

function generateRecommendations(
  empathyScore: number,
  diagnosticScore: number,
): string[] {
  const recommendations = [];

  if (empathyScore < 80) {
    recommendations.push(
      "Consider using more empathetic language and active listening",
    );
    recommendations.push("Ask about patient concerns and fears");
  }

  if (diagnosticScore < 80) {
    recommendations.push("Focus on systematic history taking");
    recommendations.push(
      "Ask about onset, duration, and characteristics of symptoms",
    );
  }

  if (empathyScore >= 90 && diagnosticScore >= 90) {
    recommendations.push("Excellent consultation technique!");
    recommendations.push("Continue practicing comprehensive patient care");
  }

  return recommendations;
}

export async function GET() {
  return NextResponse.json(
    {
      message: "AI Patient Simulation API endpoint",
      methods: ["POST"],
      actions: {
        start: "Start a new consultation session",
        send_message: "Send a message to the patient",
        physical_exam: "Perform a physical examination",
        end: "End the consultation session",
      },
      parameters: {
        action: "string - Action to perform (required)",
        sessionId:
          "string - Session ID (required for send_message, physical_exam, end)",
        message: "string - Message to send (required for send_message)",
        messageType:
          "string - Type of message: question, statement, examination (optional)",
        patientName: "string - Specific patient name (optional for start)",
      },
      availablePatients: mockPatients.map((p) => ({
        name: p.name,
        age: p.age,
        chiefComplaint: p.chief_complaint,
      })),
      note: "This endpoint provides interactive AI patient simulation for healthcare education and training.",
    },
    { status: 200 },
  );
}
