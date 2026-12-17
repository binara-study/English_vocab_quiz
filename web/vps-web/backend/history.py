#挑戦履歴の保存・取得

from sqlalchemy import func
from sqlalchemy.orm import Session
import sql_dbmodels

MAX_HISTORY = 1000 #ユーザーごとの履歴の上限
MAX_RECENT = 5 #各単語の正誤を表示する回数


def save_challenge(db: Session, uid: int, score: int, attempt: int, percentage: float, word_results: list[tuple[str, bool]]):
    #1回の挑戦を保存し、上限を超えた古い履歴を削除する(1トランザクション)
    challenge = sql_dbmodels.SQLChallenge(uid=uid, score=score, attempt=attempt, percentage=percentage)
    db.add(challenge)
    db.flush() #challenge.id を確定させる

    for word, is_correct in word_results:
        db.add(sql_dbmodels.SQLChallengeWord(challenge_id=challenge.id, uid=uid, word=word, is_correct=is_correct))

    old_rows = db.query(sql_dbmodels.SQLChallenge.id).filter(sql_dbmodels.SQLChallenge.uid == uid).order_by(sql_dbmodels.SQLChallenge.id.desc()).offset(MAX_HISTORY).all()
    old_ids = [row.id for row in old_rows]
    if old_ids:
        db.query(sql_dbmodels.SQLChallengeWord).filter(sql_dbmodels.SQLChallengeWord.challenge_id.in_(old_ids)).delete(synchronize_session=False)
        db.query(sql_dbmodels.SQLChallenge).filter(sql_dbmodels.SQLChallenge.id.in_(old_ids)).delete(synchronize_session=False)

    db.commit()


def list_challenges(db: Session, uid: int):
    #新しい順に最大 MAX_HISTORY 件。nth_back は 1 が最新
    rows = db.query(sql_dbmodels.SQLChallenge).filter(sql_dbmodels.SQLChallenge.uid == uid).order_by(sql_dbmodels.SQLChallenge.id.desc()).limit(MAX_HISTORY).all()
    return [
        {
            "history_id": row.id,
            "nth_back": index + 1,
            "score": row.score,
            "attempt": row.attempt,
            "percentage": row.percentage,
            "created_at": row.created_at,
        }
        for index, row in enumerate(rows)
    ]


def build_recent(rows):
    #rows: (word, is_correct, challenge_id) の並び。単語ごとに古い→新しいの順で最大 MAX_RECENT 件にまとめる
    grouped = {}
    for row in rows:
        grouped.setdefault(row.word, []).append(row)

    recent = {}
    for word, word_rows in grouped.items():
        word_rows.sort(key=lambda r: r.challenge_id)
        recent[word] = [r.is_correct for r in word_rows[-MAX_RECENT:]]
    return recent


def get_challenge_detail(db: Session, uid: int, history_id: int):
    #自分の履歴でなければ None
    challenge = db.query(sql_dbmodels.SQLChallenge).filter(sql_dbmodels.SQLChallenge.id == history_id, sql_dbmodels.SQLChallenge.uid == uid).first()
    if challenge is None:
        return None

    words = db.query(sql_dbmodels.SQLChallengeWord).filter(sql_dbmodels.SQLChallengeWord.challenge_id == challenge.id, sql_dbmodels.SQLChallengeWord.uid == uid).order_by(sql_dbmodels.SQLChallengeWord.id).all()

    recent = {}
    word_texts = list({w.word for w in words})
    if word_texts:
        #単語ごとに新しい順で番号を振り、上位 MAX_RECENT 件を取得
        ranked = db.query(
            sql_dbmodels.SQLChallengeWord.word,
            sql_dbmodels.SQLChallengeWord.is_correct,
            sql_dbmodels.SQLChallengeWord.challenge_id,
            func.row_number().over(
                partition_by=sql_dbmodels.SQLChallengeWord.word,
                order_by=(sql_dbmodels.SQLChallengeWord.challenge_id.desc(), sql_dbmodels.SQLChallengeWord.id.desc()),
            ).label("rn"),
        ).filter(sql_dbmodels.SQLChallengeWord.uid == uid, sql_dbmodels.SQLChallengeWord.word.in_(word_texts)).subquery()
        recent_rows = db.query(ranked.c.word, ranked.c.is_correct, ranked.c.challenge_id).filter(ranked.c.rn.between(1, MAX_RECENT)).all()
        recent = build_recent(recent_rows)

    return {
        "history_id": challenge.id,
        "score": challenge.score,
        "attempt": challenge.attempt,
        "percentage": challenge.percentage,
        "created_at": challenge.created_at,
        "words": [
            {"word": w.word, "is_correct": w.is_correct, "recent": recent.get(w.word, [])}
            for w in words
        ],
    }
