export type HistorySummary = {
  history_id: number;
  nth_back: number;
  score: number;
  attempt: number;
  percentage: number;
  created_at: string;
};

export type HistoryWord = {
  word: string;
  is_correct: boolean;
  recent: boolean[];
};

export type HistoryDetail = {
  history_id: number;
  score: number;
  attempt: number;
  percentage: number;
  created_at: string;
  words: HistoryWord[];
};
