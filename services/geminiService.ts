
import { GoogleGenAI, Type } from "@google/genai";
import { NewsHeadline, VerificationReport, GroundingSource } from "../types";

export const REPUTABLE_SOURCES = [
  "Reuters", "Associated Press (AP)", "BBC News", "Agence France-Presse (AFP)", 
  "The New York Times", "The Guardian", "The Wall Street Journal", "Deutsche Welle", "Al Jazeera English"
];

export class GeminiService {
  private ai: GoogleGenAI;

  constructor() {
    this.ai = new GoogleGenAI({ apiKey: process.env.API_KEY || '' });
  }

  async fetchTopHeadlines(topic?: string): Promise<NewsHeadline[]> {
    const topicInstruction = topic 
      ? `Search specifically for news related to the topic: "${topic}". The query might be in Italian or English; ensure you find the best matching international reports.`
      : `Find the top 10 current global news headlines from the last 24 hours.`;

    const prompt = `${topicInstruction}
    Focus exclusively on high-value international sources: ${REPUTABLE_SOURCES.join(", ")}.
    
    CRITICAL SORTING INSTRUCTIONS:
    1. Sort the headlines primarily by recency (most recent first).
    2. Within the same timeframe, sort by global relevance and impact.
    
    For each headline, evaluate:
    - isBreaking: True if the event is happening now or is of extreme urgency.
    - isInternational: True if the event has impact across multiple countries.

    Provide the result in JSON format.`;

    const response = await this.ai.models.generateContent({
      model: "gemini-3-flash-preview",
      contents: prompt,
      config: {
        tools: [{ googleSearch: {} }],
        responseMimeType: "application/json",
        responseSchema: {
          type: Type.ARRAY,
          items: {
            type: Type.OBJECT,
            properties: {
              title: { type: Type.STRING },
              source: { type: Type.STRING },
              summary: { type: Type.STRING },
              category: { type: Type.STRING },
              timestamp: { type: Type.STRING, description: "Relative time like '10 mins ago' or '2 hours ago'" },
              isBreaking: { type: Type.BOOLEAN },
              isInternational: { type: Type.BOOLEAN }
            },
            required: ["title", "source", "summary", "category", "timestamp", "isBreaking", "isInternational"]
          }
        }
      }
    });

    try {
      const text = response.text || "[]";
      return JSON.parse(text).map((item: any, index: number) => ({
        ...item,
        id: `headline-${index}-${Date.now()}`
      }));
    } catch (e) {
      console.error("Failed to parse headlines", e);
      return [];
    }
  }

  async verifyHeadline(headline: string): Promise<VerificationReport> {
    const prompt = `Perform an objective fact-check for this news headline: "${headline}".
    
    Instructions:
    1. Cross-reference multiple high-value international sources (Reuters, AP, BBC, etc.).
    2. Extract only verified facts.
    3. Identify any conflicting information or bias.
    4. Provide an objective summary limited to confirmed facts.
    5. Assign a reliability score (0-100) based on consensus across reputable outlets.

    Output the report in clear sections.`;

    const response = await this.ai.models.generateContent({
      model: "gemini-3-flash-preview",
      contents: prompt,
      config: {
        tools: [{ googleSearch: {} }]
      }
    });

    const groundingChunks = response.candidates?.[0]?.groundingMetadata?.groundingChunks || [];
    const sources: GroundingSource[] = groundingChunks
      .filter(chunk => chunk.web)
      .map(chunk => ({
        title: chunk.web?.title || "News Source",
        uri: chunk.web?.uri || "#"
      }));

    return {
      headline,
      objectiveSummary: response.text || "No analysis generated.",
      verifiedFacts: [], 
      reliabilityScore: this.calculateReliability(response.text),
      sources
    };
  }

  async translateToItalian(text: string, isHeadline: boolean = false): Promise<string> {
    const prompt = `Traduci in italiano il seguente testo ${isHeadline ? 'giornalistico (titolo)' : 'di fact-checking'}:
    
    "${text}"
    
    REGOLE MANDATORIE:
    1. Restituisci SOLO la traduzione. Niente commenti, niente opzioni, niente introduzioni.
    2. Mantieni esattamente la stessa struttura a paragrafi del testo originale.
    3. Usa uno stile asciutto, autorevole e professionale da testata internazionale (es. Reuters o BBC).
    4. Non aggiungere simboli come ### o note a pié di pagina.`;

    const response = await this.ai.models.generateContent({
      model: "gemini-3-flash-preview",
      contents: prompt
    });

    return response.text?.trim() || text;
  }

  private calculateReliability(text: string): number {
    const low = ["unverified", "conflicting", "unconfirmed", "rumor", "speculation"];
    const high = ["widely reported", "confirmed", "verified", "documented", "official statement"];
    
    let score = 80;
    const lowerText = text.toLowerCase();
    
    if (low.some(word => lowerText.includes(word))) score -= 20;
    if (high.some(word => lowerText.includes(word))) score += 15;
    
    return Math.min(Math.max(score, 0), 100);
  }
}