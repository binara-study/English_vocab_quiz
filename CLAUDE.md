# CLAUDE.md

このファイルは、このリポジトリで作業する Claude Code (claude.ai/code) 向けのガイドです。

## 概要

英単語クイズを3回作り直したリポジトリ。各バージョンは独立しており、コードは共有していない。

- `local/`: WSL 上のローカル CLI。`wordqz.py` と `phraseqz.py` が Windows 側の Excel ファイル（パスは `config.py` で設定）を読み、`data.d/` に CSV を書き出す。Bash スクリプト（`complete.ENquiz.sh` → `quiz.part.sh` → `percentage.sh`）がその CSV を使ってクイズを実行する。
- `vps-cli/`: VPS 上の CLI。挑戦者は公開鍵で SSH ログインし、OpenSSH の `ForceCommand` で `VPS.quiz.sh` が起動する。このスクリプトは数値 ID を尋ね、ユーザーごとの結果を `$HOME/<ID>_score` に保存し、`data.d/word.csv` / `phrase.csv` を読む。CSV の各行は `word,meaning` 形式。
- `web/vps-web/`: メインで、現在も開発中のバージョン。FastAPI バックエンド、PostgreSQL データベース、React + Vite + TypeScript フロントエンド、Google OIDC ログインで構成される。

ドキュメントと devlog は日本語で書かれている（`docs/cli/`、`docs/web/`、`web/vps-web/backend/*.md`）。編集時も日本語に合わせること。

CLI 版は `*.example` ファイルからコピーした `config.sh` / `config.py` が必要。

## Web バックエンド / フロントエンド

詳細は `web/vps-web/backend/CLAUDE.md` と `web/vps-web/frontend/CLAUDE.md` にある（その配下で作業するときに読み込まれる）。

## デプロイ

`deploy.yml` は `main` で `Run-Web-Pytest` が成功した後に実行され、rsync で VPS にデプロイする。

1. バックエンド → `~/deploy-staging/backend/` → `/opt/webquiz/`。`.env` と `.venv` は除外。
2. フロントエンド: Actions 上で Node 26 でビルドし、`dist/` → `/var/www/webquiz/`。
3. `/opt/webquiz/.venv` に `pip install` する。
4. `systemctl restart webquiz.service`。


## 作業のルール
- 新たに機能を追加するときは、その機能に関連するもの以外のコードは変更しない。必要なら聞く
- 変更は最小限にし、既存のコードに変更を加えた場合はその箇所を報告する
- 変更後は関連するテストを実行し、結果を報告する(コマンドは各サブフォルダの CLAUDE.md を参照)
- 現状のライブラリ(requirements.txt、package.json)をアップグレード・ダウングレードしない。必要なら説明する
- sudo や apt が必要な場合は、実行前に理由とシステムへの影響を説明する
- テストファイルは、新たに追加した関数のテスト、変更した関数に対応するテスト、その依存先以外は変更しない
