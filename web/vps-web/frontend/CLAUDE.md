# Web フロントエンド (`web/vps-web/frontend/`)

```sh
cp .env.example .env && npm ci
node --import ./tests/register.mjs --test tests/api.test.mjs   # 単一テストファイル
```

古い `vite.config.js` も存在するため、npm scripts は `--config vite.config.ts` を明示的に指定している。編集するのは `.ts` の方。

開発時、ブラウザは常に相対パスの `/api` を呼び、Vite の proxy がそれを `VITE_API_BASE_URL`（デフォルト `http://localhost:8000/api`）へ転送する。そのため開発時に cookie 用の CORS は不要。`localhost` で統一し、`127.0.0.1` は使わないこと（セッション cookie が共有されなくなる）。本番は同一オリジンで、Nginx の背後の `/api` を使う。`src/api/apiConfig.ts` が base URL を検証する。

重要な挙動:

- ログインは fetch ではなく、単純な `<a href="/api/login">` による遷移。
- ログアウトは `redirect: "manual"` 付きの `fetch` を使う。バックエンドの 307 に従うと再 POST されてしまうため。
- `auth_result` と `status` のクエリパラメータは表示専用。認可には絶対に使わないこと。
