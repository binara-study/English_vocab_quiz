# Web バックエンド (`web/vps-web/backend/`)

## コマンド

```sh
uvicorn main:app --reload --port 8000        # 開発サーバー
python -m pytest tests/ -v                   # CI で実行されるもの
python -m pytest tests/test_login.py::test_login -v   # 単一テスト
```

テストには環境変数と接続可能な PostgreSQL が必要。`tests/*` は `import main` を行い、`main` の import 時に `os.environ["FRONTEND_URL"]` の読み込みと `Base.metadata.create_all(bind=engine)` が実行される。
CI 用の PostgreSQL と環境変数の値は `.github/workflows/web_pytest.yaml` を参照。


ローカル実行時は同じ変数を `.env` に設定する（テンプレート: `.env_example`）。`load_dotenv()` がこれを読み込む。

`tests/README.md` は古い。すでに存在しない構成（`conftest.py`、`requirements-test.txt`、skip されたテスト）について書かれている。`practice_tests/`はテストを書いて試す仮の場所。CIや実際のテストでは使用しない（`pytest.ini` に `testpaths = tests`）。

## テストの書き方

テストは TestClient を使わず、`main` のルート関数を直接呼び出す。`db` セッションには `MagicMock` を渡し、`mock.query.return_value.filter.return_value...all.return_value` のように戻り値をチェーンで設定する。`oauth` などのモジュールグローバルには `patch("main.<name>")` を使い、非同期の OIDC ルートには `@pytest.mark.asyncio` を付ける。`main.py` のクエリチェーンを変更した場合は、テスト側の対応する mock チェーンも合わせて変更すること。

## アーキテクチャ

ほぼすべてのルートと認証ロジックは `main.py` にある。設定は環境変数から `database_conf.py`（engine と `SessionLocal`）と `auth_conf.py`（OIDC クライアントとセッションキー）を通して読み込まれる。

認証・認可の流れ:

1. `GET /api/login` が PKCE S256 を使って Google へリダイレクトする。
2. `GET /api/auth` が code を交換し、`aud == CLIENT_ID` を確認する。
3. 続いて `sub` でユーザーを検索する。未知の `sub` は `is_allowed=False` で insert される。ユーザーは `FRONTEND_URL/?auth_result=allowed|denied|requested|data_failed|google_request_failed` にリダイレクトされる。
4. 許可されたユーザーのみ、署名付きセッション cookie（`SessionMiddleware`、`https_only`、`samesite=lax`、1時間）に `uid` が保存される。
5. 管理者は DB 上で `is_allowed` を直接設定してユーザーを承認する。管理用 API は存在しない。

すべてのデータクエリはセッションの `uid` でスコープされる。ルートは以下の FastAPI dependency を組み合わせて使う。

- `login_checker`: 未ログインまたは未登録なら 401、未許可なら 403。
- `word_exist_checker`: ユーザーの単語が1件もなければ 404。
- `origin_checker`: CSRF 対策。`Origin`（なければフォールバックとして `Referer`）が `FRONTEND_URL` と一致する必要がある。状態を変更するルート（`PUT`/`POST`/`DELETE /api/data` と `POST /api/logout`）に適用される。

## 変更のルール

- ユーザーはsubじゃなくuidで識別

- 認証機能は変更しない

- uidは他の関数と同様にセッションから取得する

- DBに変更を加える機能にはCSRF対策 origin_checkerを適用させる

- 既存テーブルの構造は変更しない（マイグレーションツールを使っておらず、本番DBも create_all で作成しているため）
