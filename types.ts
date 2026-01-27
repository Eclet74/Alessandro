
export interface NewsHeadline {
  id: string;
  title: string;
  source: string;
  timestamp: string;
  summary: string;
  category: string;
  isBreaking: boolean;
  isInternational: boolean;
}

export interface GroundingSource {
  title: string;
  uri: string;
}

export interface VerificationReport {
  headline: string;
  objectiveSummary: string;
  verifiedFacts: string[];
  reliabilityScore: number; // 0 to 100
  sources: GroundingSource[];
  conflictingInfo?: string;
}

export enum AppStatus {
  IDLE = 'IDLE',
  FETCHING_HEADLINES = 'FETCHING_HEADLINES',
  VERIFYING = 'VERIFYING',
  ERROR = 'ERROR'
}
