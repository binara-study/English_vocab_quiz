import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { fetchHistories, fetchHistoryDetail, formatDateTime } from "../api/historyApi";
import { QuizApiError } from "../api/quizApi";
import type { HistoryDetail, HistorySummary } from "../types/history";

function mark(correct: boolean) {
  return correct ? "〇" : "✕";
}

// 取得・中断・認証エラー時のホーム遷移を共通化
function useHistoryLoader<T>(load: (signal: AbortSignal) => Promise<T>) {
  const navigate = useNavigate();
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notFound, setNotFound] = useState(false);
  const request = useRef<AbortController | null>(null);

  const refresh = useCallback(async () => {
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setLoading(true);
    setError("");
    setNotFound(false);
    try {
      const result = await load(controller.signal);
      if (!controller.signal.aborted) setData(result);
    } catch (caught) {
      if (controller.signal.aborted) return;
      if (caught instanceof QuizApiError && caught.isAuthenticationError) {
        navigate("/", { replace: true, state: { authError: caught.message } });
        return;
      }
      if (caught instanceof QuizApiError && caught.status === 404) setNotFound(true);
      setError(caught instanceof QuizApiError ? caught.message : "挑戦履歴の取得に失敗しました。");
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, [load, navigate]);

  useEffect(() => {
    void refresh();
    return () => request.current?.abort();
  }, [refresh]);

  return { data, loading, error, notFound, refresh };
}

const homeLink = <Link className="back-link" to="/"><span aria-hidden="true">⌂</span> ホームへ</Link>;

export function HistoryPage() {
  const { data: histories, loading, error, refresh } = useHistoryLoader<HistorySummary[]>(fetchHistories);

  return (
    <main className="page data-page history-page">
      <nav className="top-nav data-nav">
        {homeLink}
        <h1>挑戦履歴</h1>
      </nav>
      <section className="panel data-panel">
        {error && <div className="data-load-error">
          <p className="error" role="alert">{error}</p>
          <button className="data-button" onClick={() => void refresh()}>再試行</button>
        </div>}
        <div className="data-body">
          {loading && <p role="status">履歴を読み込んでいます…</p>}
          {!loading && !error && histories && (histories.length === 0
            ? <p className="data-empty">挑戦した履歴が存在しません</p>
            : <ul className="data-list history-list">
              {histories.map((history) => (
                <li key={history.history_id} className="data-row history-row">
                  <div className="history-summary">
                    <strong>{history.nth_back}回前</strong>
                    <span>{history.score} / {history.attempt}点</span>
                    <span>{history.percentage}%</span>
                    <time dateTime={history.created_at}>{formatDateTime(history.created_at)}</time>
                  </div>
                  <Link className="data-button button-link" to={`/history/${history.history_id}`}
                    aria-label={`${history.nth_back}回前の詳細`}>詳細</Link>
                </li>
              ))}
            </ul>)}
        </div>
      </section>
    </main>
  );
}

export function HistoryDetailPage() {
  const { historyId } = useParams();
  const load = useCallback((signal: AbortSignal) => fetchHistoryDetail(Number(historyId), signal), [historyId]);
  const { data: detail, loading, error, notFound, refresh } = useHistoryLoader<HistoryDetail>(load);

  return (
    <main className="page data-page history-page">
      <nav className="top-nav history-detail-nav">
        <Link className="back-link" to="/history"><span aria-hidden="true">←</span> 履歴画面へ</Link>
        {homeLink}
      </nav>
      <section className="panel data-panel">
        {error && <div className="data-load-error">
          <p className="error" role="alert">{error}</p>
          {!notFound && <button className="data-button" onClick={() => void refresh()}>再試行</button>}
        </div>}
        <div className="data-body">
          {loading && <p role="status">履歴を読み込んでいます…</p>}
          {!loading && !error && detail && <>
            <header className="data-header">
              <h1>挑戦の詳細</h1>
              <p className="history-detail-meta">
                <time dateTime={detail.created_at}>{formatDateTime(detail.created_at)}</time>
                <span>{detail.score} / {detail.attempt}点</span>
                <span>{detail.percentage}%</span>
              </p>
            </header>
            {detail.words.length === 0
              ? <p className="data-empty">保存された単語はありません</p>
              : <ul className="data-list history-words">
                {detail.words.map((word, index) => (
                  <li key={`${word.word}-${index}`} className={"data-row history-word " + (word.is_correct ? "correct" : "incorrect")}>
                    <span className="history-mark" aria-label={word.is_correct ? "正解" : "不正解"}>{mark(word.is_correct)}</span>
                    <strong lang="en" className="history-word-text">{word.word}</strong>
                    {word.recent.length > 0 && <span className="history-recent" aria-label="直近の正誤（古い順）">
                      {word.recent.map((correct, i) => (
                        <span key={i} className={correct ? "recent-correct" : "recent-incorrect"}>{mark(correct)}</span>
                      ))}
                    </span>}
                  </li>
                ))}
              </ul>}
          </>}
        </div>
      </section>
    </main>
  );
}
