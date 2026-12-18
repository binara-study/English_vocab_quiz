import type { HistoryDetail, HistorySummary, HistoryWord } from "../types/history";
import { resolveApiBaseUrl } from "./apiConfig";
import { QuizApiError } from "./quizApi";

const historyUrl = resolveApiBaseUrl(import.meta.env.VITE_API_BASE_URL, import.meta.env.DEV) + "/history";
const unexpected = "予期しないレスポンスを受信しました。";

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isSummaryFields(value: Record<string, unknown>): boolean {
  return Number.isSafeInteger(value.history_id) && typeof value.score === "number" &&
    typeof value.attempt === "number" && typeof value.percentage === "number" &&
    typeof value.created_at === "string";
}

function isHistorySummary(value: unknown): value is HistorySummary {
  return isRecord(value) && isSummaryFields(value) && Number.isSafeInteger(value.nth_back);
}

function isHistoryWord(value: unknown): value is HistoryWord {
  return isRecord(value) && typeof value.word === "string" && typeof value.is_correct === "boolean" &&
    Array.isArray(value.recent) && value.recent.every((item) => typeof item === "boolean");
}

function isHistoryDetail(value: unknown): value is HistoryDetail {
  return isRecord(value) && isSummaryFields(value) &&
    Array.isArray(value.words) && value.words.every(isHistoryWord);
}

async function getJson(url: string, failureMessage: string, signal?: AbortSignal): Promise<unknown> {
  let response: Response;
  try {
    response = await fetch(url, { credentials: "include", cache: "no-store", signal });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new QuizApiError("バックエンドに接続できませんでした。時間をおいて再度お試しください。");
  }
  const data: unknown = await response.json().catch(() => undefined);
  if (!response.ok) {
    if (response.status < 500 && isRecord(data) && typeof data.detail === "string" && data.detail.trim()) {
      throw new QuizApiError(data.detail, response.status);
    }
    const message = response.status >= 500
      ? "サーバーでエラーが発生しました。時間をおいて再度お試しください。"
      : failureMessage;
    throw new QuizApiError(`${message}（HTTP ${response.status}）`, response.status);
  }
  if (data === undefined) throw new QuizApiError(unexpected);
  return data;
}

export async function fetchHistories(signal?: AbortSignal): Promise<HistorySummary[]> {
  const data = await getJson(historyUrl, "挑戦履歴の取得に失敗しました。", signal);
  if (!Array.isArray(data) || !data.every(isHistorySummary)) throw new QuizApiError(unexpected);
  return data;
}

export async function fetchHistoryDetail(historyId: number, signal?: AbortSignal): Promise<HistoryDetail> {
  if (!Number.isSafeInteger(historyId) || historyId < 1) throw new QuizApiError("履歴が存在しません", 404);
  const data = await getJson(`${historyUrl}/${historyId}`, "挑戦履歴の詳細の取得に失敗しました。", signal);
  if (!isHistoryDetail(data)) throw new QuizApiError(unexpected);
  return data;
}

export function formatDateTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("ja-JP", {
    year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit",
  });
}
