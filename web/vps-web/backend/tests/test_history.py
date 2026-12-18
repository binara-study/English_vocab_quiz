import main
import history
import sql_dbmodels
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock, patch
from collections import namedtuple
from types import SimpleNamespace
from datetime import datetime, timezone

Row = namedtuple("Row", ["id", "meaning", "word"])
RecentRow = namedtuple("RecentRow", ["word", "is_correct", "challenge_id"])


def make_request(session):
    request_mock = MagicMock()
    request_mock.session = session
    return request_mock


def make_answer_db():
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.all.return_value = [
        Row(1, "猫", "cat"),
        Row(2, "犬", "dog"),
    ]
    return db_mock


# ---------- 出題idのセッション保存 ----------

def test_prepare_questions_saves_quiz_ids(monkeypatch):
    monkeypatch.setattr(main, "get_questions", lambda uid, attempt_count, db: [{"id": 1, "word": "cat"}, {"id": 2, "word": "dog"}])
    request_mock = make_request({"uid": 10})

    result = main.prepare_questions(2, request_mock, None)

    assert result == [{"id": 1, "word": "cat"}, {"id": 2, "word": "dog"}]
    assert request_mock.session["quiz_ids"] == [1, 2]


# ---------- 不正な回答を弾く ----------

def test_check_and_counter_rejects_zero_answers():
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    with pytest.raises(HTTPException) as e:
        main.check_and_counter(request_mock, [], make_answer_db())
    assert e.value.status_code == 400


def test_check_and_counter_rejects_100_answers():
    answers = [main.Answer(id=i, meaning="x") for i in range(1, 101)]
    request_mock = make_request({"uid": 10, "quiz_ids": list(range(1, 101))})
    with pytest.raises(HTTPException) as e:
        main.check_and_counter(request_mock, answers, make_answer_db())
    assert e.value.status_code == 400


def test_check_and_counter_rejects_without_quiz_ids():
    request_mock = make_request({"uid": 10})
    with pytest.raises(HTTPException) as e:
        main.check_and_counter(request_mock, [main.Answer(id=1, meaning="猫")], make_answer_db())
    assert e.value.status_code == 400


def test_check_and_counter_rejects_not_issued_id():
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    with patch("main.save_challenge") as save_mock:
        with pytest.raises(HTTPException) as e:
            main.check_and_counter(request_mock, [main.Answer(id=1, meaning="猫"), main.Answer(id=3, meaning="鳥")], make_answer_db())
    assert e.value.status_code == 400
    save_mock.assert_not_called()


def test_check_and_counter_rejects_duplicate_id():
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    with pytest.raises(HTTPException) as e:
        main.check_and_counter(request_mock, [main.Answer(id=1, meaning="猫"), main.Answer(id=1, meaning="猫")], make_answer_db())
    assert e.value.status_code == 400


def test_check_and_counter_quiz_ids_are_single_use():
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    answers = [main.Answer(id=1, meaning="猫"), main.Answer(id=2, meaning="犬")]
    db_mock = make_answer_db()

    with patch("main.save_challenge"):
        main.check_and_counter(request_mock, answers, db_mock)
        assert "quiz_ids" not in request_mock.session
        with pytest.raises(HTTPException) as e:
            main.check_and_counter(request_mock, answers, db_mock)
    assert e.value.status_code == 400


# ---------- 履歴保存(採点結果由来のみ) ----------

def test_check_and_counter_does_not_save_missing_id():
    # id=2 は出題後に削除された想定(solutions に存在しない)
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.all.return_value = [Row(1, "猫", "cat")]
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    answers = [main.Answer(id=1, meaning="猫"), main.Answer(id=2, meaning="犬")]

    with patch("main.save_challenge") as save_mock:
        result = main.check_and_counter(request_mock, answers, db_mock)

    save_mock.assert_called_once_with(db_mock, 10, 1, 2, 50, [("cat", True)])
    assert result["attempt"] == 2
    assert result["score"] == 1


def test_check_and_counter_returns_result_when_save_fails():
    db_mock = make_answer_db()
    request_mock = make_request({"uid": 10, "quiz_ids": [1, 2]})
    answers = [main.Answer(id=1, meaning="猫"), main.Answer(id=2, meaning="犬")]

    with patch("main.save_challenge", side_effect=Exception("db error")), patch("main.logger") as logger_mock:
        result = main.check_and_counter(request_mock, answers, db_mock)

    assert result == {
        "results": [{"result": "〇"}, {"result": "〇"}],
        "attempt": 2,
        "score": 2,
        "percentage": 100,
        "message": "天才",
    }
    db_mock.rollback.assert_called_once()
    logger_mock.error.assert_called_once()


# ---------- save_challenge ----------

def make_save_db(old_rows):
    db_mock = MagicMock()

    def set_id():
        db_mock.add.call_args_list[0].args[0].id = 77
    db_mock.flush.side_effect = set_id
    db_mock.query.return_value.filter.return_value.order_by.return_value.offset.return_value.all.return_value = old_rows
    return db_mock


def test_save_challenge_adds_challenge_and_words():
    db_mock = make_save_db([])

    history.save_challenge(db_mock, 10, 1, 2, 50.0, [("cat", True), ("dog", False)])

    added = [c.args[0] for c in db_mock.add.call_args_list]
    assert isinstance(added[0], sql_dbmodels.SQLChallenge)
    assert (added[0].uid, added[0].score, added[0].attempt, added[0].percentage) == (10, 1, 2, 50.0)
    assert [(w.challenge_id, w.uid, w.word, w.is_correct) for w in added[1:]] == [(77, 10, "cat", True), (77, 10, "dog", False)]
    assert all(isinstance(w, sql_dbmodels.SQLChallengeWord) for w in added[1:])
    db_mock.query.return_value.filter.return_value.delete.assert_not_called()
    db_mock.commit.assert_called_once()


def test_save_challenge_keeps_up_to_1000():
    db_mock = make_save_db([])

    history.save_challenge(db_mock, 10, 1, 1, 100.0, [("cat", True)])

    db_mock.query.return_value.filter.return_value.order_by.return_value.offset.assert_called_once_with(1000)


def test_save_challenge_deletes_oldest_over_1000():
    db_mock = make_save_db([SimpleNamespace(id=1)])

    history.save_challenge(db_mock, 10, 1, 1, 100.0, [("cat", True)])

    assert db_mock.query.return_value.filter.return_value.delete.call_count == 2
    queried = [c.args[0] for c in db_mock.query.call_args_list]
    assert any(q is sql_dbmodels.SQLChallengeWord for q in queried)
    assert any(q is sql_dbmodels.SQLChallenge for q in queried)
    db_mock.commit.assert_called_once()


# ---------- 一覧 ----------

def test_get_histories_empty():
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = []

    result = main.get_histories(make_request({"uid": 10}), db_mock)

    assert result == []


def test_get_histories_order_and_nth_back():
    t1 = datetime(2026, 12, 17, 10, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc)
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = [
        SimpleNamespace(id=5, score=3, attempt=4, percentage=75.0, created_at=t1),
        SimpleNamespace(id=2, score=1, attempt=2, percentage=50.0, created_at=t2),
    ]

    result = main.get_histories(make_request({"uid": 10}), db_mock)

    assert result == [
        {"history_id": 5, "nth_back": 1, "score": 3, "attempt": 4, "percentage": 75.0, "created_at": t1},
        {"history_id": 2, "nth_back": 2, "score": 1, "attempt": 2, "percentage": 50.0, "created_at": t2},
    ]
    db_mock.query.return_value.filter.return_value.order_by.return_value.limit.assert_called_once_with(1000)


# ---------- 詳細 ----------

def test_get_history_detail_not_found():
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as e:
        main.get_history_detail(999, make_request({"uid": 10}), db_mock)
    assert e.value.status_code == 404


def test_get_history_detail():
    t1 = datetime(2026, 12, 17, 10, 0, tzinfo=timezone.utc)
    challenge_query = MagicMock()
    challenge_query.filter.return_value.first.return_value = SimpleNamespace(id=5, score=1, attempt=2, percentage=50.0, created_at=t1)
    words_query = MagicMock()
    words_query.filter.return_value.order_by.return_value.all.return_value = [
        SimpleNamespace(word="cat", is_correct=True),
        SimpleNamespace(word="dog", is_correct=False),
    ]
    ranked_query = MagicMock()
    recent_query = MagicMock()
    recent_query.filter.return_value.all.return_value = [
        RecentRow("cat", False, 3),
        RecentRow("cat", True, 5),
        RecentRow("dog", False, 5),
    ]
    db_mock = MagicMock()
    db_mock.query.side_effect = [challenge_query, words_query, ranked_query, recent_query]

    result = main.get_history_detail(5, make_request({"uid": 10}), db_mock)

    assert result == {
        "history_id": 5,
        "score": 1,
        "attempt": 2,
        "percentage": 50.0,
        "created_at": t1,
        "words": [
            {"word": "cat", "is_correct": True, "recent": [False, True]},
            {"word": "dog", "is_correct": False, "recent": [False]},
        ],
    }
    recent_query.filter.return_value.all.assert_called_once()


def test_build_recent_max_5_oldest_first():
    rows = [RecentRow("cat", i % 2 == 0, i) for i in [7, 3, 6, 1, 5, 2, 4]]

    assert history.build_recent(rows) == {"cat": [False, True, False, True, False]}


def test_build_recent_fewer_than_5():
    rows = [RecentRow("cat", True, 2), RecentRow("cat", False, 1)]

    assert history.build_recent(rows) == {"cat": [False, True]}


def test_build_recent_empty():
    assert history.build_recent([]) == {}


# ---------- 単語を削除しても履歴は残る ----------

def test_challenge_word_not_linked_to_word_table():
    columns = sql_dbmodels.SQLChallengeWord.__table__.columns.keys()
    targets = [fk.target_fullname for fk in sql_dbmodels.SQLChallengeWord.__table__.foreign_keys]

    assert "word_id" not in columns
    assert all(not t.startswith("eng_vocabulary_words") for t in targets)


def test_delete_question_does_not_touch_history():
    db_mock = MagicMock()
    db_mock.query.return_value.filter.return_value.all.return_value = [SimpleNamespace(id=1, word="cat", meaning="猫", uid=10)]

    result = main.delete_question(make_request({"uid": 10}), [1], db_mock)

    assert result == ("以下の問題が削除されました", ["cat"])
    queried = [c.args[0] for c in db_mock.query.call_args_list]
    assert len(queried) == 1 and queried[0] is sql_dbmodels.SQLQuestion
