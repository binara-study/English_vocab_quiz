from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Float, DateTime, Index
from sqlalchemy.orm import declarative_base
from datetime import datetime, timezone

Base = declarative_base()


class SQLQuestion(Base):

    __tablename__ = "eng_vocabulary_words"

    uid = Column(Integer, ForeignKey("webquiz_users.uid"), primary_key=True)
    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String)
    meaning = Column(String)


class SQLUsers(Base):

    __tablename__ = "webquiz_users"

    sub = Column(String,  nullable=False, unique=True)
    uid = Column(Integer, primary_key=True, index=True)
    is_allowed = Column(Boolean, default=False, nullable=False)


# 挑戦履歴: 1回の挑戦ごとに1行
class SQLChallenge(Base):

    __tablename__ = "webquiz_challenges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uid = Column(Integer, ForeignKey("webquiz_users.uid"), nullable=False, index=True)
    score = Column(Integer, nullable=False)
    attempt = Column(Integer, nullable=False)
    percentage = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


# 挑戦履歴の単語ごとの正誤: 1単語1行
# 単語テーブル(eng_vocabulary_words)とは紐づけない(単語を削除しても履歴は残す)
class SQLChallengeWord(Base):

    __tablename__ = "webquiz_challenge_words"

    id = Column(Integer, primary_key=True, autoincrement=True)
    challenge_id = Column(Integer, ForeignKey("webquiz_challenges.id"), nullable=False, index=True)
    uid = Column(Integer, nullable=False, index=True)
    word = Column(String, nullable=False)
    is_correct = Column(Boolean, nullable=False)

    __table_args__ = (Index("ix_webquiz_challenge_words_uid_word", "uid", "word"),)
