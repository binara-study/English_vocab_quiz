# 日ごとの開発記録
## 日時
### 作業内容
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-08-18

### 作業内容
#### 環境構築
- Python仮想環境導入
```
  python3 -m venv .venv
  source .venv/bin/activate
```
‐ Python仮想環境内に`fastapi,uvicorn`をインストール、コード記述後Webサーバーを起動
```
   python -m pip install fastapi uvicorn
　 python -m uvicorn main:app --reload
```
#### main.pyコーディング 
- FastAPIによるWebアプリ起動と簡単な`GET`記述
- fastapiライブラリから FastAPIを取得
```
from fastapi import FastAPI 

app = FastAPI()

@app.get("/greet")
def greet():
    return"Welcome to English quiz!"

```

### 設計・判断

### 学んだこと

### エラー・解決

### 次回やること

## 2026-08-19

### 作業内容
#### データベースモデル(pydantic)の作成
```
from pydantic import BaseModel

class Phrase(BaseModel):
    id: int
    word: str
    meaning: str
```
#### 全体の流れの整理
- GETとPOSTの流れを決定
- データの流れを整理

### 設計・判断
#### アプリの形式
- FastAPI+PostgreSQLのVPS運用版WebアプリとS3フロントエンド+APIゲートウェイ+AWS Lambda+PostgreSQLのAWS運用版Webアプリの２形式で行う
#### クイズ形式
- １問ずつ解答、採点を繰り返す予定から、挑戦数の問題を一気に表示して解答に変更
- 理由：GET、POSTを繰り替えさなければならないから。
### 学んだこと
- GETとPOSTは同じfor内に入れられない

### エラー・解決
- GET（問題、解答取得）とPOST（解答入力）の繋げ方
### 次回やること
- GET,POSTの記述

## 2026-08-20
### 作業内容
- 解答受付と採点機能のコーディング
- 上のテスト
- 解答用のデータモデル追加
- POST（解答受付と採点機能）の制作とテスト
### 設計・判断
#### 解答受付と採点機能
- 解答とidの組み合わせのリストを受け取り、それをfor上から採点する形式に（FastAPIがJSONでリストのように送るから）
- for１回ごとに戻り値を出すようにして、その合計をスコアにした
#### 出題機能
- 上の解答機能の影響で、DBから取ったデータを一度リストに挿入する形式に（各回使ったリストを掃除する必要が出てくるかも）
### 学んだこと
- POSTはリストの形式で送る
### エラー・解決
#### データモデルと引数データ形式の不一致
‐ 原因:
関数を定義したファイルではモデルから形式を指定していた
`def ask_question(answer: Answer, questions):`
しかし、コードの方ではリストの各値ごとにデータを与えていた。
`ask_question(answer.id, answer.meaning, questions)`
- 解決策: 前者にそろえた

#### 422 Unprocessable Entity (URLのエラー)
- 原因：
当初は1問ごとに1回の解答をPOSTする設計で、idをURLの`/{id}` から受け取る形にしていた。
その後、まとめて出題し、解答もまとめてPOSTする設計に変更したが、URL側の /{id} を残したままにしていたので、FastAPIが id: int として解釈できずエラーが起きた。
- 解決策:  `｛id｝`を消して、idも解答もまとめてリストで送る形式にした。

#### Pythonコードエラー
- 原因：
ask.py(採点機能)の返り値を合計して正答数を割り出していたが、その中に指定した`id`がリストになければ`return　"not found"`と返す設計になっていたため、数値＋文字になりエラーが起きた。
- 解決策： 一時的に見つからなかったときは0を返すようにした。このidチェックはask.pyに入る前に行う必要がある。
### 次回やること
- DB設計、DB接続、データ取得

## 2026-08-23
### 作業内容
#### 採点機能に〇、✕と正解の表示機能追加
- check_and_counter関数のfor文の中にifで各問題の正誤から〇、✕、正解をリストに追記、最後にリストを返す機能を追加した
#### データベース設計（詳細はdb_devlog.md）
- 使用環境、ツールのインストール
- クラス設計
- DB設定ファイルの作成(database_conf.py, sql_dbmodels.py, .env)
#### 環境構築
### 設計・判断
### 学んだこと
- 各問題の〇✕を返したいときfor文中に'yield'を入れて毎回返すのではなく、リスト追記で同時に返した方が良い。理由：１つずつ送る場合、フロントエンドが複雑になるから。この場合だと処理が小さくリストによる一斉送信で十分。
### エラー・解決
### 次回やること
- DB接続機能追加


## 2026-08-24
### 作業内容
#### DB作成
- PGAdminで先にデータベースを作成
- 先に指定したCLASSとinitdb関数でテーブルを作成、PGAdminで確認
- `.env`の設定
#### CRUDのDB接続
- init_db　テーブルを数えて0ならリストから追加する関数　
### 設計・判断
### 学んだこと
- 環境変数ファイル`.env`の作り方
- `.env`をファイルに適用させる方法
### エラー・解決
### 次回やること
- CRUDとDBの接続

## 2026-08-26
### 作業内容
#### DBセッションのライフサイクル管理と依存関係用関数の設定
- DBにセッションする際に、アクセスを確立させてエラー時もDBとの接続を停止させるための関数`get_db`を用意した。
- `get_db`をDBと関連する関数の依存関係に置いて、↑を各関数に適用させた
```
def init_db():
    db = SessionLocal()

    count = db.query(sql_dbmodels.SQLQuestion).count()

    if count == 0:

        for question in questions:
           db.add(sql_dbmodels.SQLQuestion(**question.model_dump()))
        db.commit()
    db.close()
```
#### DBからランダムデータの抽出(GETの完成)
- SELECT * FROM テーブル名　ORDER BY RAMDOM() LIMIT 指定数;を使う
- ORDER BY RAMDOM()をsqlalchemy上で使うために調べた
- ↑funcのrandomを使う
```
from  sqlalchemy import func
from sqlalchemy.orm import Session
import sql_dbmodels

def get_questions(attempt_count: int, db: Session):
    questions = db.query(sql_dbmodels.SQLQuestion).order_by(func.random()).limit(attempt_count).all()
    return questions
```
- ↑の関数をgetに入れてテストし、完成
```
@app.get("/quiz")
def prepare_questions(attempt_count: int, db: Session = Depends(get_db)):
    
    questions = get_questions(attempt_count, db)#DBから単語取得
    
    return questions
```
  
#### 設計の練り直し

### 設計・判断
- クイズアプリのURLの流れ　ルートでトップ画面と挑戦するかを聞く→挑戦するを押すと`post("/attempt")`を開いて挑戦数を受け取る→DBから問題を受け取る→クイズ→採点→結果通知
- "/attempt"はフロントエンドで挑戦を選択するとurlが開かれるようにする
- `get("/quiz")`でクイズを表示し、そのままフロントエンドに残す→`post("/quiz")`で解答とidを送信→idからDBを検索し、そのリストと解答を比較という形にする
### 学んだこと
- 各HTTPmethodはそれぞれの変数を引き継がないので分けて考えなければならない。
### エラー・解決
#### import忘れ
- Session関数、get_questions関数などをimportするのを忘れていた。
### 次回やること
- CRUDとDB接続

## 2026-08-27
### 作業内容
#### get_questionsの修正
- これまではmeaningも含めてテーブルのランダム指定行すべての値を取ってくるようにしていたが、idとwordだけ取るようにした
- １列ずつで取るとrowとしてデータが返されるので、それを辞書にまとめるように変更した
### 設計・判断
### 学んだこと
### エラー・解決
#### rowのJSON変換エラー
-  原因：db.queryで１列ずつ取るとリストではなくなりJSONに変換できなかった
-  解決：rowをfor文で辞書に挿入していく形式に変更した
```
 question_rows = db.query(sql_dbmodels.SQLQuestion.id, sql_dbmodels.SQLQuestion.word).order_by(func.random()).limit(attempt_count).all()
    questions =[
    {"id": row.id, "word": row.word}
    for row in question_rows
]
```
### 次回やること
- URLの連携


## 2026-08-31
### 作業内容
#### Password認証の仕組みづくりとURL連携
- POSTの本文と.envから持ってきたパスワード変数をifで比較し、同じなら次のURLの"GET"に繋がるようにした（ifテスト済み）
```
@app.post("/pass") #パスワード認証
def password_auth(entered_password :str):
    password = os.getenv("PASSWORD")
    if password == entered_password:
        return RedirectResponse(
        url="/attempt",
        status_code=303
        )
    else:
        return "Password is not correct"
    
```
### 設計・判断
- `post("/attempt")`を開いて挑戦数を受け取る→DBから問題を受け取る→クイズ の流れから `post("/attempt")`を消して　`get("/quiz")`で挑戦数を受け取り、それに応じてDBから問題を受け取って出題→`post("/quiz")`で解答を送信　という形に変更
理由：URLのリダイレクトを学ぶ中で、POSTからPOSTへの場合は同じ本文を保持してできるが、GETへの時はできないことが分かったから
### 学んだこと
### エラー・解決

#### `str` と `int` の型違いによるパスワード比較エラー

-原因： `.env` から `os.getenv()` で取得した値は文字として取得されるが、入力パスワードのpudanticモデルを`int`にしていた

```
@app.post("/pass") #パスワード認証
def password_auth(password, entered_password :"int"): #ここのint
    password = os.getenv("PASSWORD")
    if password == entered_password:
        return RedirectResponse(
        url="/attempt",
        status_code=303
    )
```

### 次回やること
- URL連携続き
- フロントエンド

## 2026-09-01
### 作業内容
#### URL連携（/attemptと/quizの統合）
- attempt内で挑戦数を聞いて、画面切り替え後にquizで挑戦をやめて同画面で行う
#### 結果送信
- scoreとattemptから％を計算する関数`result()`とその結果を基にメッセージを送る関数`message()`を作った
- 小数を`round(2)`で小数第二位までにした

- check_and_counter
```
@app.post("/quiz")
def check_and_counter(answers: list[Answer], db: Session = Depends(get_db)):
    score = 0
    attempt = 0
    results = []
    for answer in answers:
        is_correct = ask_question(answer,questions)
        if is_correct == 1:  
            results.append({
                "result": "〇"
            })
        else:
            id = answer.id
            for question in questions:
                if question.id == id:
                    correct_answer = question.meaning
                    results.append({
                "result": "✕",
                "answer": correct_answer
            })

    
            

        score = score + is_correct
        attempt = attempt + 1

        percentage = result(score, attempt)
        percentage = round(percentage, 2)
        
        result_message = message(percentage)
```
- result
```
def result(score: int, attempt: int):
    percentage = score/attempt*100
    return percentage
```
- message
```
def message(percentage: float):
    if percentage == 100:
        return "天才"
    elif percentage == 50:
        return "一番おもんない"
    elif percentage >= 90:
        return "や、やるやん"
    elif percentage >= 75:
        return "そこそこ頑張ったな"
    elif percentage >= 60:
        return "まあまあやな"
    elif percentage >= 40:
        return "しょうもない点数"
    elif percentage >= 30:
        return "弱い"
    elif percentage >= 20:
        return "雑魚"
    elif percentage >= 10:
        return "フッw 何個かは当たってるやん"
    elif percentage >= 0:
        return "..."
```
#### 採点形式の変更
- questionリストからid検索をして照合していたが、このリストは共有されないのでqueryでdbを再検索するように変更した
- 変更前　check_and_counter
```
@app.post("/quiz")
def check_and_counter(answers: list[Answer], db: Session = Depends(get_db)):
    score = 0
    attempt = 0
    results = []
    for answer in answers:
        is_correct = ask_question(answer,questions)
        if is_correct == 1:  
            results.append({
                "result": "〇"
            })
        else:
            id = answer.id
            for question in questions:
                if question.id == id:
                    correct_answer = question.meaning
                    results.append({
                "result": "✕",
                "answer": correct_answer
            })
```
- 変更前　　ask_question
```
from models import Answer

def ask_question(answer: Answer,questions):
    for question in questions:
            if question.id == answer.id:
                if question.meaning == answer.meaning:
                    return 1
                else:
                    return 0



    return 0
```

- 解決策A　ask側で毎回idからDB検索（自分だけで出来た）＋不正解時もcheck側で正答を再検索
- check_and_counter
- まず　正答検索用のid `sol_id`を指定
- `sol_id`を使ってDBをフィルター検索し、意味を取りだす
```
@app.post("/quiz")
def check_and_counter(answers: list[Answer], db: Session = Depends(get_db)):
    score = 0
    attempt = 0
    results = []
    for answer in answers:
        is_correct = ask_question(answer, db)
        if is_correct == 1:  
            results.append({
                "result": "〇"
            })
        else:
            sol_id = answer.id
            solution = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id == sol_id).first()
            correct_answer = solution.meaning
            results.append({
                "result": "✕",
                "answer": correct_answer
            })
```

- ask_question
- まずDB検索用の`sol_id`を指定
- ↑でフィルター検索
- 同idのmeaning同士を比較させる
```
from models import Answer
from sqlalchemy.orm import Session
import sql_dbmodels

def ask_question(answer: Answer, db: Session):
    
    sol_id = answer.id

    solution = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id == sol_id).first()

    if solution.meaning == answer.meaning:
        return 1
    else:
        return 0



    return 0
```
- 解決策B　idをリストに入れて一挙検索して新リスト作成　（リストによる検索方法分からない）　　*イベント駆動のlambda版番はこの一挙検索が必須かも？
- ＊解決策A適用前に戻し済
- check_and_counter
- まず`answers`リストのidだけを抜き出して、`answer_ids`リストに`append`
- そのリストでDB検索
`検索方法：　
Attach files by dragging & dropping, selecting or pasting them.
db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id.in_(answer_ids)).all()　　と、== + first ではなく　in_(リスト) + all の形`
- questionsリストを全てsolutionsに変換
```
@app.post("/quiz")
def check_and_counter(answers: list[Answer], db: Session = Depends(get_db)):
    score = 0
    attempt = 0
    results = []
    
    answer_ids = []
    for answer in answers:
        answer_id = answer.id
        answer_ids.append(answer_id)

    solutions = db.query(sql_dbmodels.SQLQuestion.id, sql_dbmodels.SQLQuestion.meaning).filter(sql_dbmodels.SQLQuestion.id.in_(answer_ids)).all()


    for answer in answers:
        is_correct = ask_question(answer,solutions)
        if is_correct == 1:  
            results.append({
                "result": "〇"
            })
        else:
            id = answer.id
            for solution in solutions:
                if solution.id == id:
                    correct_answer = solution.meaning
                    results.append({
                "result": "✕",
                "answer": correct_answer
            })

```
- ask_questions
- solutionsに変換
```
from models import Answer

def ask_question(answer: Answer,solutions):
    for solution in solutions:
            if solution.id == answer.id:
                if solution.meaning == answer.meaning:
                    return 1
                else:
                    return 0



    return 0
```

#### 認証設定
- ("/pass")を廃止し、("/quiz")下の各Methodにパスワード認証を追加する
- 各Methodの依存関係にパス認証の関数を入れ、その返り値をif比較することで認証する
- パスワードの送信方法はHTTPのヘッダーで行う
- `pass_auth.py`に`password_auth`関数を入れる
- ↑の結果を変数に入れてmainに返す関数`check_password`を作る
- `check_password`を各Methodの依存関係に入れる
- pass_auth.py
```
from dotenv import load_dotenv
import os

def password_auth(entered_password :str):
    password = os.getenv("PASSWORD")
    if password == entered_password:
        return 1
    else: 
        return 0
```
- check_password
```
def check_password(enterd_password: str = Header()):
    result_auth = password_auth(enterd_password)
    return result_auth
```
- 依存関係
```
result_auth: int = Depends(check_password)
＋
if result_auth == 1:
.
.
.
else:
        return "パスワードが正しくありません"
```
- フロントエンド制作の簡単な計画

### 設計・判断
- 採点形式をfor文中に都度都度DB検索を行う方法で書いたが、いずれlambda版に変更することとDB検索数が多くなる問題からidリストで検索してその結果をリストに入れる方法に変更した
- ↑の結果　元のリストを利用したcheck_and_counterとask_questionに戻した

- ("/pass")の廃止
- 理由：/passだとその認証状態の維持に苦戦することに気づいた。
- 解決策：("/quiz")の各Methodにパス認証を追加する

- フロントエンド制作計画
- codexメイン
- HTML/CSSはほぼ書かない
- API仕様を先に渡す
- fetch() 部分は自分でも理解する
### 学んだこと
### エラー・解決
### 次回やること
- フロントエンド制作


## 2026-09-02
### 作業内容
#### フロントエンド制作
- UIの選択　`dribbble.com`でクイズのデザインを探す
- VSCodeにCodexを導入する
- 構成を考えてCodexに渡す
- 完成しフロントエンドをチェック

#### バックエンドとフロントエンドの接続
##### CORSの設定
- CORSのチェックをするミドルウェアを追加
`app.add_middleware(
    CORSMiddleware,`
- フロントエンドからのリクエストを受け取れるように許可する
`allow_origins=[
    "http://localhost...",
    "http://...",
],`
- 許可するmethodを設定する
`allow_methods=["GET", "POST", "OPTIONS"]`
- 許可するHTTPヘッダーを設定する
`allow_headers=["Content-Type", "enterd-password"]`
### 設計・判断
- URL設計の変更　　バックエンド側のURLを("api/quiz")のようにapiをつけることでフロントエンドとのurlの衝突を防ぐ
### 学んだこと
### エラー・解決
### 次回やること
- バックエンドの整理
- VPSデプロイ


##   2026-09-03
### 作業内容
#### バックエンドの整理
##### 挑戦数の有効範囲設定
- attempt_countをifで　1以上100未満でないと動かないようにした。
```
@app.get("/api/quiz")
def prepare_questions(attempt_count: int, db: Session = Depends(get_db), result_auth: int = Depends(check_password)):
if attempt_count >= 100: 
        return "問題数が多すぎます"
    elif attempt_count <= 0:
        return "１つ以上を選択してください"
    else: ....

```
- AIによるフロントエンドの調整　上下限を超えるリクエストに対するエラーメッセージの追加
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- VPSデプロイ

## 2026-09-06
### 作業内容
#### VPSデプロイ
- VPSの`/English_vocab_quiz`内で`git pull`
- Python仮想環境内にライブラリをインストール
```
pip freeze > requirements.txt　#ローカルで今使っているライブラリ表示

pip install -r requirements.txt #導入側にrequirements.txtをPULLして、それを基にインストール
```

- PostgreSQLをVPS内に導入
```
sudo apt update
sudo apt install postgresql postgresql-contrib -y

sudo -u postgres psql

CREATE USER ユーザー名 WITH PASSWORD 'パスワード';

CREATE DATABASE DB名 OWNER ユーザー名;
```

- .envのURL設定  .env_example

- `init_db()`実行でテーブル作成

### 設計・判断
- テーブル作成(init_db)はpythonリストから全て１度に送信していたが、今後データ追加のために データ追加用のPOST、修正用のPUT、DELETEを導入することに
### 学んだこと
### エラー・解決
### 次回やること
- データ追加用のPOST、修正用のPUT、DELETの作成
- VPSデプロイ続き


## 2026-09-07
### 作業内容
#### PUTの追加
- `id``meaning``word`の組み合わせを与えて、その`id`からDBを検索し、置き換える仕組みに
```
@app.put("/api/quiz")
def replace_questions(new_data: Question ,db: Session = Depends(get_db)):
 
    old_data = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id == new_data.id).first()
    if old_data:
        old_data.word = new_data.word
        old_data.meaning = new_data.meaning
        db.commit()
        return "テーブルがアップデートされました"

    else:
        return "データに異常があります"
```

#### データ追記用POSTの追加
- 現状の最大のID + 1でidを指定する設計から変更し、以下にした
- `primary_key=True`を指定しているため自動でidを追記してくれることを利用した追記方法
- idを含まないモデル `NewQuestion`を追加、import
```
class NewQuestion(BaseModel):
    word: str
    meaning: str
```
- init_dbの要領でデータ追加

```
@app.post("/api/data")
def add_question(questions: list[NewQuestion], db: Session = Depends(get_db)):
    
    for question in questions:
       db.add(sql_dbmodels.SQLQuestion(**question.model_dump()))
    db.commit()
```
- ＊id認識のずれによるエラー発生

### 設計・判断
### 学んだこと
### エラー・解決
- PostgreSQLの自動採番エラー
- エラー文`sqlalchemy.exc.IntegrityError: (psycopg2.errors.UniqueViolation) duplicate key value violates unique constraint "eng_vocabulary_words_pkey"
DETAIL:  Key (id)=(1) already exists.`
- idを指定しないことで自動で`id = 1`として挿入しようとしたがすでに存在していたことでエラーが起きた
- 原因:手動でidを入力したリストを`model_dump`したため、PostgreSQL内の自動採番ではまだidが無いものと認識していた
### 次回やること
- PostgreSQLの自動採番エラーの解決


## 2026-09-08
### 作業内容
#### PostgreSQLの自動採番エラーの解決
- `SELECT MAX(id) FROM eng_vocabulary_words;`で表示される最大IDが正しいか確認
- 正しければ↓で`PostgreSQL`に最大IDを認識させる
```
SELECT setval(
    pg_get_serial_sequence('eng_vocabulary_words', 'id'),
    (SELECT MAX(id) FROM eng_vocabulary_words)
);
```
- データ追加をテスト

#### データ追記用POSTの改善
- 同一単語の追加を防ぐために一度英単語で条件検索をかける仕組みを追加
```
for new_question in new_questions:

        same_word = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.word == new_question.word).first()

        if same_word:
        else: #データ追加実行
  ```
- エラーメッセージの追加
```
 error_message = []
.
.
.
 if same_word:
            error_message.append({same_word.word, "同一単語が存在します"})
```
- 同様に成功メッセージの追加
```
succes_message = []
.
.
.
else:
            db.add(sql_dbmodels.SQLQuestion(**new_question.model_dump()))
            db.commit()
            succes_message.append({new_question.word, "単語が追加されました"})
```
- メッセージのset送信によって英単語と結果文の順番がずれるエラーの発生
- メッセージと単語の組み合わせを辞書に変更
```
error_message.append({
                "word": same_word.word,
                "message": "同一単語が存在します"
            })
```

#### DELETEの追加
- IDで検索し１つづつ削除する形式
```
@app.delete("/api/data")
def delete_question(delete_id: int, db: Session = Depends(get_db)):
    delete_item = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id == delete_id).first()
    if delete_id:
        db.delete(delete_item)
        db.commit()
        return "該当問題が削除されました"
    else:
        return "IDが見つかりませんでした"
```

- check_and_counterの要領を使い、まとめてリストで検索、forで削除に変更
```
@app.delete("/api/data")
def delete_question(delete_ids: list[int], db: Session = Depends(get_db)):
    delete_items = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.id.in_(delete_ids)).all()
    deleted_words = []
    for delete_item in delete_items:
        db.delete(delete_item)
        db.commit()
        deleted_words.append(delete_item.word)

    if deleted_words:
        return "以下の問題が削除されました",deleted_words
    else:
        return "データが削除されませんでした"
``` 
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- VPS内のPostgreSQLへのデータ導入

## 2026-09-09
### 作業内容
#### VPS内のPostgreSQLへのデータ導入
##### VPSをLocalHostとするWEBサーバー起動、接続
- VPS上のローカルホストでWEBサーバーを起動し、SSHポートフォワーディングを利用してFastAPI実行環境を用意する
- Powershell内でsshキーペアを用意し、VPSに登録
- `ssh -i 秘密鍵 -L 8000:127.0.0.1:8000 ユーザー名@IPアドレス`　でVPCのローカルホストにSSHトンネルを開く
- http://localhost:8000/docsで  FastAPIのテスト環境を開きDBを操作する

##### DBの操作
###### init_db()による自動採番エラーの予測と対策
- Webサーバー起動時に`init_db()`が動き、リストからテーブルを用意するが、そのリストはidが振られているため、そのidと新規追加用の自動採番idのずれが起きる
- 今回は`DELETE`で消した後に`add_question`でidなしのデータをもう一度追加した
- 次回以降の対策として`init_db()`が扱うリストをid無しにして最初から自動採番を利用する形式に変更した　（テスト済み）
###### テーブルへのデータ追加
- 新たな`init_db`でテーブルを作り、残りのデータを`add_question`で挿入したが、スペルミスによる`add_question`のエラーが起きた
- もう一度DELETEで削除し、修正後追加したがすでに自動採番で5まで割り振りされており、テーブルを削除した
- すべての修正を終え、テーブルにデータを挿入した
### 設計・判断
### 学んだこと
### エラー・解決
#### 自動採番後のDELETEによってidが利用済になったエラー
- 詳細：新たな`init_db`でテーブルを作り、残りのデータを`add_question`で挿入したが、スペルミスによる`add_question`のエラーが起きた。もう一度DELETEで削除し、修正後追加したがすでに自動採番で5まで割り振りされていた
- 解決：テーブルを削除した
- `sudo -u postgres psql -d DB名` でpostgreユーザーとしてアクセス
- `TRUNCATE TABLE eng_vocabulary_words RESTART IDENTITY;`でテーブルデータの削除


### 次回やること
- ポート開放

## 2026-09-13
### 作業内容
#### Nginxの導入
##### Nginxとは
`１.ロードバランサー`
- WebサーバーでWebサイトのリクエストを受け取ってそれをサーバーに渡して、その応答をWebサイトに返す中継をするriverse proxy
- 中継する理由：サーバー数が増えたときにWebサイトがリクエストを送る先を統一させるため　Load Balancer
- ELBとの違い：ELBはオートスケーリングなどを備えたマネージドサービス、NginxはソフトウェアのLBで、自分好みにカスタムしやすい一方、構成やスケール、ヘルスチェックなどを自身で設定しなければならない
`２.SSL暗号化、複合`
- HTTPSをHTTPにして、それしか受け取れないUvicornに渡したり
- HTTPをHTTPSに暗号化したりする
##### nginx.conf
- VSCodeの設定ファイルを見る
- それぞれのDirective(設定項目？)のキーとその値のペアで各種の設定する *HTTP ならコンテキスト内にそれを定義するDirectiveとその値のセットがいくつか置かれている



### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-10-19
### 作業内容
#### Nginx導入
##### Nginxとは（続き）
- キャッシュもできる
- Nginxを複数サーバーに関連付けて入口を制限することで、攻撃の糸口を減らすことができる
- 暗号化されていない通信を拒否できることで暗号化を強制できる
- 画像やビデオファイルを圧縮して帯域幅を節約するような構成にもできる
- チャンク単位でのデータの送信もできる
- Nginx Ingress ControllerはKubanetesのProxy,Lbとして活用できる　トラフィックを受信後 クラスター定義に従った適切なサービスへのLBを実現出来る　ELB(主にNLB)をエントリーポイントとしてNginx Ingress Controllerにつなげる事でセキュリティレベルを向上できる(ALBだけで実現できる)
###### Apacheとの違い
- Apache:レガシーシステムによる動的コンテンツ配信に強い　カスタムしやすい
- Nginx:早く軽量、大量の静的コンテンツ配信に強み、設定が簡単
##### nginx.confとは
- 上記のSSL通信やキャッシュ、圧縮などのサービスを実行させるための設定ファイル
- ディレクティブ（指示や命令）で定義できる
- Web,Proxyサーバーとして機能させるにはトラフィックを他のサーバーに転送するか、自身で処理をするかを決める
- リッスンするポートを決めて、通信の形態を制御できる　HTTP(80)をHTTPS(443)にリダイレクトさせるなど
- ↑の際にSSL/TLS証明書や公開鍵、秘密鍵も指定する
- 負荷分散アルゴリズムを決めることが出来る
- 構成ブロックと全てのディレクティブをまとめたサイトがある
##### 設計
- Nginxを静的コンテンツ配信＋reverse proxyとして,動的コンテンツは現状のuvicornを使う
###### すべきこと
- Nginxの設定
- Nginxとuvicornを繋ぐ
- ドメイン取得、DNS設定(URL)

### 学んだこと
### エラー・解決
### 次回やること
- Nginx導入続き

## 2026-10-20
### 作業内容
#### ローカルReactとVPSバックエンド接続による動作確認
- SSHポートフォワーディングでVPSのバックエンドをローカルと接続
- ローカルの18000番ポートをVPSの8000番ポートに転送
- ローカルで18000番ポートにアクセス、動作確認
- ローカルReactのAPI接続先を http://localhost:18000/api に変更（VScodeの.env書き換え）
- Reactとの接続
- 動作確認後　API接続先URLを戻す

#### systemd設定とnginx導入
##### systemd
- systemd設定の意味：アプリのクラッシュ時の再起動など アプリが常時稼働できるようにする
- FastAPI（Uvicorn）、PostgreSQL、Nginxの各サービスの起動や監視をSSH接続をして手動で行わなくてもよい状態にする
- ディレクティブで状況に応じた行動を決める　異常終了時の再起動など
- 詳しくは`Linux-Learning-Notes/Process-Management/systemd/service-files.md`
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- systemd設計

## 2026-10-22
### 作業内容
#### systemd設計
##### Unit
- Description: Description=FastAPI English Quiz Application
- Before/After: After=network.target postgresql.service　ネットワーク、postgre起動後に起動
- Reqires/Wants: Wants=postgresql.service
##### Service
- User=webquiz
- Group=webquiz
- WorkingDirectory=（CLI版と同じように`/opt`配下などで書きこみ出来ないようにする）
- ExecStart=(同じく`/opt`配下に.venvを置き、python3コマンドでuvicorn) 
- Restart=on-failure　異常時に再起動
- RestartSec=5
- NoNewPrivileges=yes　プロセスの権限取得を制限
##### Install
- WantedBy=multi-user.target　マルチユーザーターゲットでのLinux起動時に同時に起動（復旧の時には起動しない）

#### アプリファイル環境構築
- アプリ用ユーザーの追加　` sudo useradd --system -M -s /usr/sbin/nologin -U webquiz`
- dirの作成 ` sudo mkdir /opt/dirname` ＊先に入れ物を作る
- アプリの移動 ＊sudo + no-group no-permsで所有者が引き継がれず、rootになる。excludeで不要ファイルを除外
```
sudo rsync -av \
  --no-owner --no-group --no-perms \
  --exclude='venv/' \
  --exclude='.venv/' \
  --exclude='.env' \
  --exclude='__pycache__/' \
  ~/project/backend/ \
  /opt/app-name/
```
- アプリ権限の変更　グループを専用ユーザーのグループにして権限の設定
- ディレクトリの設定　
`sudo chown root:<app-group> /opt/webquiz
sudo chmod 750 /opt/webquiz`
```
ファイルの設定：（失敗）
sudo chown root:<app-group> /opt/webquiz/*.py
sudo chmod 640 /opt/webquiz/*.py'

理由：権限を750にしたことで、メインユーザーが`/opt/webquiz`から`*.py`を展開できなくなったから
対処：
sudo bash -c 'chown root:<app-group> /opt/webquiz/*.py && chmod 640 /opt/webquiz/*.py'
```
#### 実行環境内にPython仮想環境構築
- `sudo python3 -m venv /opt/webquiz/.venv` で`.venv`を作成
- アプリのVPS移行時の`requirements.txt`を流用して`.venv`にpythonライブラリをインストール
`sudo /opt/webquiz/.venv/bin/python3 -m pip install -r /opt/webquiz/requirements.txt`
- 依存関係のcheck
`sudo -u webquiz /opt/webquiz/.venv/bin/python3 -m pip check`

#### .envファイルの移行
- `.env`を`/opt/webquiz`にコピー
`sudo cp .env /opt/webquiz/.env`
- 所有者、権限がスライドされるので所有者、権限の変更
```
sudo chown root:<app-group> /opt/webquiz/.env
sudo chmod 640 /opt/webquiz/.env
```

#### servicefile完成
- pathが決まったので残りを完成させる
```
WorkingDirectory=/opt/webquiz
ExecStart=/opt/webquiz/.venv/bin/python3 -m uvicorn main:app --host 127.0.0.1 --port 8000 --workers 1
```

- ファイルの構文をチェックする
`sudo systemd-analyze verify /etc/systemd/system/webquiz.service`

- systemdに設定を読み込ませる
`sudo systemctl daemon-reload`

- サービスを起動、確認する
```bash
sudo systemctl start webquiz
sudo systemctl status webquiz
```

- enableにする
`sudo systemctl enable webquiz`

- activeかenableか確認する
```
sudo systemctl is-active webquiz
sudo systemctl is-enabled webquiz
```

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- systemdによるAPIの動作確認、Nginxの導入・設定

## 2026-10-23
### 作業内容
#### APIの確認
- SSHポートフォワーディングで確認
#### Nginx導入
- インストール　`sudo apt install nginx`
- statusチェック`sudo systemctl status nginx --no-pager`
- 応答確認　`curl -I http://127.0.0.1`
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- nginxファイル設定

## 2026-10-24
### 作業内容
#### nginxファイル設定
##### サブドメインの取得
- Duck DNSにログイン
- sub domain欄にドメインを入力、追加
- VPSのIPアドレスを登録（固定グローバルIPアドレス）
- ドメインとIPアドレスが紐づけされる
- `getent ahostsv4 サブドメイン.duckdns.org`でチェック
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- nginxファイル設定続き

## 2026-10-25
### 作業内容
#### nginx導入法決定
- HTTPで外部公開せずにリバースプロキシの設定、テスト
- SSL/TLS証明書を取得、設定してHTTPSにして公開の計画
#### nginxファイル設定
##### サーバーブロックの設計
- 80番ポートでipv4/v6を待ち受ける
```
server {
        listen 80;
        listen [::]:80;
        sever_name  domain名.duckdns.org;
}
```

##### location設定
- locationは`/api/`以下にFastAPIのエンドポイントを定義してあるので、`/api/`の時にはリバースプロキシでVPSのFastAPIに転送し、それ以外は静的コンテンツを見せるように設定
- 静的コンテンツの置き場の指定は、`root``alias`があるが、送るコンテンツは１種類で置き場を分ける必要が無いので`root`を使用する 
- timeoutはデフォルトの60sで十分
- 静的コンテンツの設定で最初のホーム画面から `/quiz`画面に移行する操作に対応できるうように設定する必要がある。
```
location /api {
        proxy_pass http://127.0.0.1:8000;
}

location / {
        root /var/www/webquiz;
}
```

##### その他設定
- client_max_body_sizeはデフォルトの1MBにする
#### Nginx導入
- - 設定ファイルの有効化 `sudo ln -s /etc/nginx/sites-available/webquiz /etc/nginx/sites-enabled/webquiz`
- 構文チェック　`sudo nginx -t`
- 成功まで修正
- 起動`sudo systemctl start nginx`
- チェック `sudo systemctl status nginx --no-pager`
- active,enabled確認
- curlによる起動確認
```
read -rsp "Password: " $QUIZ_PASSWORD　#見えないようにパスワードを変数に
curl -i \
  -H "Host: my-webquiz.duckdns.org" \
  -H "enterd-password: QUIZ_PASSWORD" \
  "http://127.0.0.1/api/quiz?attempt_count=2"
```
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- フロントエンド移行

## 2026-10-26
### 作業内容
#### フロントエンド移行
##### 移行方針
- ローカルで`build`した静的コンテンツをVPS上にコピーする
- VPS上での変更や開発を行わないため
##### 移行作業
- 本番用の環境変数を用意する
- Viteが読み込む、ReactのAPI接続先のURLを変更する
- 本番環境用`.env.production`を作る
`VITE_API_BASE_URL=/api` ＊Nginxでフロントエンドとバックエンド両方を扱っているから、ドメインを含めたURLではなく、そのドメインに続くパスだけを指定すればいい
- 変更後の本番環境で`npm run build`で静的コンテンツを作る
- 作ったファイルがある`dist/`をVPSに移行する` scp -i 鍵 -r dist ユーザー@VPSのIP:保存先`
- `dist`の中身をNginx設定ファイルで指定した`/var/www/webquiz`以下にコピーする
`sudo cp -r dist/* /var/www/webquiz/`
#### nginxファイル設定変更
- フロントエンドのReactが正しく動くように設定を変更
- Reactの画面遷移は、`dist/index.html`を共通の入り口として`dist/assets/`内のJavaScriptを読み込み、React RouterがURLのパスに応じた画面を表示するという仕組み
- この画面遷移を利用して、「挑戦する」を選択したら`/quiz`にURLが移動、画面の切り替えという仕組みを使っていた
- 普通、この`/quiz`への移行時にはNginxにリクエストが送られないが、直接アクセスしたりページの更新をするとリクエストが送られる
- そうなるとNginxは`/quiz`に対応するもの探して、見つけられずにエラーが起きる
- だから、設定ファイルに存在しないリクエストが来た時に絶対に`index.html`を返すようにすることでフロントエンドが表示されるようにする
```
    location / {
            root /var/www/webquiz;
            try_files $uri $uri/ /index.html; #追加
    }
```
- rootの位置の変更　rootとindexをサーバーブロックに記入　
```
  root /var/www/webquiz;
  index index.html;　#追加　rootのディレクトリにアクセスしたときのデフォルトのファイルを指定
```
- 構文確認と設定反映
```
sudo nginx -t
sudo systemctl  start nginx ＊停止していた
```
#### フロントエンドのチェック
- curlでレスポンスチェック
`curl -I -H "Host: my-webquiz.duckdns.org" http://127.0.0.1/`
`curl -I -H "Host: my-webquiz.duckdns.org" http://127.0.0.1/quiz`
- SSHポートフォワーディングで接続し、Webサイトで確認
`ssh -i key -N -L 127.0.0.1:8000:127.0.0.1:80 user@ip`
- 「Welcome to nginx!」が表示される　デフォルト状態
- Nginxの`server_name`が外部Web用のドメイン名だけだったので、localhostをホスト名とするリクエストがserverブロックに一致せず、Nginxのデフォルトサイトが選択された
- Nginxの`server_name`にlocalhostを追加
`server_name  my-webquiz.duckdns.org localhost;`
- 構文チェック後、サービスをリロード
- 再度127.0.0.1:8000を開きチェック
- 接続成功
- 「挑戦する」を選択したときの画面遷移、`/quiz`への移行　成功
- `/``/quiz``/その他`でURLを入力し、  `/quiz`の時以外は挑戦画面が表示　URLによる直接アクセス、SPA成功
- アプリ実行　成功
#### パッケージの刷新、脆弱性対策
- Node.jsの脆弱性の記事をきっかけに、開発環境全体のパッケージの脆弱性やバージョンを確認することにした
- Node.jsの脆弱性の記事をきっかけに、開発環境全体のパッケージの脆弱性やバージョンを確認することにした
```
node -vでバージョンを確認 → v18.19.1でサポート終了済みと判明
nvm（Node Version Manager）を導入し、Node.jsを管理できるようにした
nvm install nodeで最新版のNode.js v26.12.1をインストール
nvm alias default 26.12.1でデフォルトのバージョンに設定
npm run buildでReactアプリが正常にビルドできることを確認
npm auditで依存パッケージの脆弱性を調査
npm audit fixでViteなどの脆弱性を修正
残ったReact Routerの脆弱性はCodexを使用して7.18.4に更新
最終的にnpm auditで脆弱性0件、npm run buildの成功を確認
```
- 他の脆弱性についてはcodexから調査をし、以下の脆弱性が見つかった
- FastAPIの管理APIに認証・認可が無い
- pip 24.0に複数の脆弱性
- APIの入力制限がない

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- 脆弱性対処

## 2026-10-27
### 作業内容
#### 脆弱性対応
##### API認証
- 実際に攻撃してみる
` curl -X PUT -d {"id":53,"word":"tangerine","meaning":"タンジェリン"} -H "Host: my-webquiz.duck
dns.org" http://127.0.0.1/api/data` JSON形式指定間違いにより失敗
`murabito@ik1-429-46835:~$ curl -X PUT -H "Content-Type: application/json" -d '{"id":53,"word":"tangerine","meaning":"タンジェリン"}' -H "Host: my-webquiz.duckdns.org" http://127.0.0.1/api/data` Content-Typeの指定し、データ部を''で囲っていないことによって{}を展開し、URLと勘違いした問題を解消した。
- フロントエンドに入口が無くても`curl`などでAPIを直接送れば操作できることが分かった
- APIキー認証の導入
- fastapi.securityのAPIKeyHeaderと挑戦者用と同様のAPI認証を組合わせた形式
```
from fastapi.security import APIKeyHeader

header_scheme = APIKeyHeader(
    name="data-change-key",
    description="API key required to add, update, or delete data",
    auto_error=True
)
```
- key: str = Depends(header_scheme)の依存関係でHTTPヘッダーからAPIキーを取得し、正しいキーと照合する関数`def authorize_data_change`、.envにデータ変更用の環境変数、データ変更用のヘッダーと環境変数の認証関数が入ったファイル`from data_change_auth import dcpassword_auth`を用意する
- 各関数に適用する
- FastAPIのdocsで確認する→Authorizeの項目が追加される
- .env_exampleに`API_PASSWORD =`を追加

##### pipの脆弱性検証
- Ubuntuの`apt policy`によってpipのver.24.0が標準とされていた。それを利用していたから仮想環境のpipも24.0だった
- 古いバージョンでも、Ubuntu側でセキュリティ修正を適用する（バックポート）場合がある。
- Pythonの仮想環境（`.venv`）は、作成時にUbuntuが提供するpipを利用することがある。
- 既存の仮想環境内のpipは、OS側のパッケージ更新によって自動更新されるわけではない上に、仮想環境内のpipはOS側と独立して更新できるため、最新版にする

`.venv/bin/python -m pip install --upgrade pip`

- 依存関係を確認
`.venv/bin/python -m pip check`
- pip-auditをインストール
`.venv/bin/python -m pip install pip-audit`
- pip-auditで脆弱性を検出
`.venv/bin/python -m pip_audit`
- 見つからなかった
- /docsで動くかチェック

##### 脆弱性対応のVPS適用
- `/dist`の再移行 scp→diff→cp
- gitを経由したバックエンド変更の適用
```
pull→　　”main.py、data_change_auth.py”を/opt配下にコピー
.envの変更
systendサービスの再起動
```
- pipのアップデート　/opt配下
- SSHポートフォワーディングでチェック　

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- SSL/TLS証明書取得

## 2026-10-28
### 作業内容
#### 昨日の残り
- FastAPIの認証をＶＰＳ上でチェックするのを忘れていた
- ＳＳＨポートフォワーディングを8000番に繋げて  /docsで確認

#### HTTPS化
-  CertbotでLet's Encryptから継続的に証明書を取得できるようにする
##### Certbot導入
- snapのインストール（パッケージ管理システム）　`sudo apt install snapd -y`
- snapアプリの実行用の環境`core`をインストール`sudo snap install core`
- coreを最新版に更新`sudo snap refresh core`
- certbotのインストール`sudo snap install --classic certbot`
- シンボリックリンクを`/usr/bin`に対応付けて環境変数PATHから使いやすくする`sudo ln -s /snap/bin/certbot /usr/bin/certbot`
##### SSL/TLS証明書の発行
- DNSが作動しているか確認 `dig my-webquiz.duckdns.org +short`　自分のIPアドレスが出たらOK
- 80番ポートの解放`sudo ufw allow 80/tcp`
- さくらVPS側のマネジメントコンソールからパケットフィルターで80,443番の解放
- SSL/TLS証明書の発行`sudo certbot --nginx -d my-webquiz.duckdns.org`
`/etc/letsencrypt/live/my-webquiz.duckdns.org/`に秘密鍵と証明書が保存
##### HTTPS化チェック
- 更新できるかチェック`sudo certbot renew --dry-run`
- 自動更新タイマーが稼動しているかチェック`systemctl list-timers |grep certbot`
- Webサイトにhttpsでアクセス
- Webサイトの`/や/quiz,/その他`にhttpでアクセスし、全てhttpsにリダイレクトされているかチェック

#### 最後の修正
- HTTPSへのリダイレクト設定の置き場`# Redirect HTTP to HTTPS`をあらかじめ作っていたがCertbotが自動で作ってくれたので、そこに合うように位置を変更した

#### Webサイト動作確認
- `https://my-webquiz.duckdns.org/`にアクセスし、画面遷移確認
- `https://my-webquiz.duckdns.org/quiz`に直接アクセスして確認
- 

### 設計・判断
### 学んだこと
### エラー・解決
- SSHポートフォワーディング停止後もクイズ画面が表示される
原因：ブラウザに読み込み済みのReact画面が残っていた
解決：Ctrl + Shift + Rで強制再読み込みし、接続状態を確認
### 次回やること

## 2026-10-29
### 作業内容
#### OAuth2.0,OIDC導入
- OAuth,OIDCのイメージ：OAuthは竿・針・アクセストークン用の餌を提供、OIDCは追加のIDトークン用の針と餌を提供する。さらに、IDトークンの餌で釣れる魚の種類が多いから、どの種が誰のものなのかを確認するための図鑑も追加する。実際に竿や餌を使って釣るのはGoogleで、FastAPIがOIDCのやり方でGoogleに依頼してトークンを受け取り、図鑑を使ってIDトークンの正しさや「誰か」を確認する。
- 詳しい学習記録：[OAuth-OIDC-Study-Log](https://github.com/binara-study/OAuth-OIDC-Study-Log)
### 設計・判断
- AWSへの移行前に、Google OAuth 2.0 + OIDCによるログイン認証を導入する。
- PostgreSQLで利用者ごとのデータを管理し、各利用者が独自の単語データを登録して、オリジナルクイズを作成・実施できるようにする。
### 学んだこと
### エラー・解決
### 次回やること
- OAuth導入

## 2026-10-30
### 作業内容 
#### OIDC導入計画
- 動画を参考に既存のFastAPIアプリに、Authlibを使用してGoogleログインを導入する。
- 認証ライブラリとしてAuthlibを採用
- 環境が最も近い動画 [FastAPI Tutorial • Implement GOOGLE SIGNIN LIKE A PRO](https://www.youtube.com/watch?v=5h63AfcVerM) を参考にする。
- セキュリティなど別途必要な技術も追加で導入する
- `/`の「挑戦する」を押した後のReactの画面遷移でログイン`/login`に繋がるようにする
- ログインの流れのためにシークレットモードで"X"や"Youtube"などを確認　"X"はいきなりログイン画面、"Youtube"はメニュー内にログインボタン　今後、説明・挑戦・記録・単語追加ボタンをそれぞれ追加する予定なので"Youtube"形式に決定
#### OIDC導入
##### Authlibの導入

- AuthlibのOAuthクライアント機能を読み込む
`from authlib.integrations.starlette_client import OAuth`
- OAuthクライアントの管理オブジェクトを作成
`oauth = OAuth()`
- Googleを認証先として登録する
**Authlibに対して、認可リクエストを作成する際に必要な情報などを事前に登録する**
- `oauth.register(キーと値)`


###### Google OIDCの設定

```python
oauth = OAuth()

oauth.register(
    name="google", #Authlib内部での登録名
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration", #OIDC DiscoveryのURL　Googleが提供するOIDC設定情報の自動取得用URL
    client_id=CLIENT_ID, #クライアントID
    client_secret=CLIENT_SECRET, #コンフィデンシャルクライアントの認証用秘密情報　認可コードをトークンに交換するときのクライアント認証で使用　
    client_kwargs={
        'scope': 'email openid profile', #権限
        'redirect_url': 'http://localhost:8000/auth', #ユーザーが認証を了承した後、認可コードを認可サーバー→クライアントに送るときの宛先　開発用localhost
    }
)
```


### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- 続き

## 2026-10-31
### 作業内容
#### OIDC導入
##### ログインエンドポイントの設定
- ログインボタンを押した直後"/login"の設定
```
@app.get("/login")  # Googleログインを開始するエンドポイントを登録
async def login(request: Request):  # /loginアクセス時に実行される非同期関数
    url = request.url_for("auth")  # 認可コードの受け取り先（redirect_url）を取得
    return await oauth.google.authorize_redirect(request, url)  # ブラウザをGoogleの認可サーバーへリダイレクト
```
##### 環境見直し
###### authlibインストール
- 上をwebサーバーで確認しようとしたとき、authlibライブラリのインストールを忘れていたため、動画の`requirements.txt`から`fastapi-authlib`のインストールを決定
- 動画内では`fastapi-authlib`をインストールし、`authlib`はその依存関係でインストールしていたが、`fastapi-authlib`が要求するライブラリの環境が古く、以下のライブラリがダウングレードされた
```
  Attempting uninstall: sqlalchemy
    Found existing installation: SQLAlchemy 2.0.52
    Uninstalling SQLAlchemy-2.0.52:
      Successfully uninstalled SQLAlchemy-2.0.52
  Attempting uninstall: pydantic
    Found existing installation: pydantic 2.13.4
    Uninstalling pydantic-2.13.4:
      Successfully uninstalled pydantic-2.13.4
  Attempting uninstall: h11
    Found existing installation: h11 0.16.0
    Uninstalling h11-0.16.0:
      Successfully uninstalled h11-0.16.0
  Attempting uninstall: uvicorn
    Found existing installation: uvicorn 0.52.4
    Uninstalling uvicorn-0.52.4:
      Successfully uninstalled uvicorn-0.52.4
  Attempting uninstall: starlette
    Found existing installation: starlette 1.6.0
    Uninstalling starlette-1.6.0:
      Successfully uninstalled starlette-1.6.0
  Attempting uninstall: fastapi
    Found existing installation: fastapi 0.141.1
    Uninstalling fastapi-0.141.1:
      Successfully uninstalled fastapi-0.141.1

Successfully installed Mako-1.4.3 MarkupSafe-3.0.4 PyMySQL-1.2.3 aiomysql-0.1.1 alembic-1.19.2 authlib-1.9.1 cffi-2.1.1 cryptography-50.0.2 dynaconf-3.3.5 fastapi-0.95.2 fastapi-authlib-0.0.4 fastapi-sa-0.1.0 h11-0.14.0 httpcore-0.17.3 httpx-0.24.1 inflection-0.5.1 itsdangerous-2.2.0 joserfc-1.7.7 pycparser-3.12 pydantic-1.10.27 pyjwt-2.15.1 sniffio-1.3.1 sqlalchemy-1.4.46 starlette-0.27.0 uvicorn-0.21.1
```
- そのため、`fastapi-authlib`と依存先の`fastapi-sa`をアンインストールし、`authlib`本体の利用に変更した

###### client_id,secret用のconfigファイル追加
- 同じくwebサーバーを開く際に、`CLIENT_ID, CLIENT_SECRET`のconfigファイルを作っていないことに気づいた
- 新たにconfファイルを追加し
```
from dotenv import load_dotenv
import os

load_dotenv()

CLIENT_ID = os.getenv("AUTH_CLIENT_ID")
CLIENT_SECRET = os.getenv("AUTH_CLIENT_SECRET")
```
- .env,.env_exampleに↓を追加した
```
AUTH_CLIENT_ID=

AUTH_CLIENT_SECRET=
```
##### ログインエンドポイントの設定続き
- webサーバー起動成功後　`/docs`でlogin追加を確認
- URLパスに`/login`を追加して、存在することを確認 `Internal Server Error`
### 設計・判断
### 学んだこと
### エラー・解決

### 次回やること
- `/auth`導入

## 2026-11-01
### 作業内容
#### OIDC導入
##### /auth導入
- `/login`後認可コードを受け取る場所`/auth`を用意
```
@app.get('/auth') #認可コード受け取り場所 /auth
async def auth(request: Request): #認可コードを受け取り、送信してトークンを取得する関数
    try:
        token = await oauth.google.authorize_access_token(request) #非同期で認可コードを送りアクセストークンのリクエストを送る
    except OAuthError as e: #エラー時の処理　as e:エラー内容を変数eに保存
    
        raise HTTPException(
              status_code=400,
              detail="認証に失敗しました"
        ) #HTTPステータス（400エラー）とエラーメッセージ
    user = token.get('userinfo') #トークンの取得結果からuserinfoを取り出し、変数userに保存
    if user: #userあれば
        request.session['user'] = dict(user) #user情報を辞書にして、セッションに保存
        return "認証に成功しました"
    raise HTTPException(
                status_code=401,
                detail="ユーザー情報が見つかりませんでした"
    ) #HTTPステータス（401エラー）とエラーメッセージ
```
- SessionMiddleware導入
- ↑保存後`SessionMiddleware must be installed to access request.session`と出た
- Cookieを使用したセッション管理を導入する
```
from starlette.middleware.sessions import SessionMiddleware
app.add_middleware(SessionMiddleware,secret_key="COOKIE管理用秘密鍵")
```
- 完了後、`/docs`でチェック　関数が動いていることを確認
`"GET /auth HTTP/1.1" 400 Bad Request`
`"detail": "認証に失敗しました"`
##### ユーザー情報照合の導入
###### 設計
- ↑の関数では、Googleからユーザー情報が届きさえすれば完了する設計ということに気づいた
- `userinfo`から何らかのキーを取りだして、ユーザー情報を保存したDBに検索を掛ける仕組みの導入が必要
- userinfo(dict)に保存されるIDトークンのフォーマットが以下のJWT形式と学んだ 
```
ヘッダーには署名用の鍵kidとアルゴリズムalg,ペイロードにはユーザーのメールemail,トークンの発行者URLiss,認可サーバーからのユーザー識別子sub,クライアント識別子aud,有効期間終了日時exp,発行日時iat
```
- `sub`と`UID`を結びつけるDBの設置、今後個別データ追加時にUIDを単語のDBに追加が必要
- subでDBに検索をかける関数`identify_user()`を`identify_user.py`に追加　引数にsub登録
```
sub = user.get('sub')
uid = identify_user(user.sub)
```
###### テーブルの追加
- テーブル構造：モデルが`sub,uid,is_allowed`でis_allowedの○×を手動で決める
- モデル設計
- pydantic
```
class Users(BaseModel):
    sub: str
    uid: int
    is_allowed: bool 
```
- SQL
```
class SQLclassUsers(Base):

    __tablename__ = "webquiz_users"

    sub = Column(String)
    uid = int Column(Integer, primary_key=True, index=True)
    is_allowed = Column(Boolean)
```
- is_allowedを手動にする方法を考える
- 追加時は自動でfalseになる`default=False`
- Nullの状態での保存を禁止する`nullable=False`
- を追加することでFalse以外で保存されないようにする
`is_allowed = Column(Boolean, default=False, nullable=False)`
- subの設定
- `nullable=False`をsubにも追加する必要があると思い、subの設定を考え直した
- `nullable=False`と二重登録を防ぐ`unique=True`を追加
`sub = Column(String,  nullable=False, unique=True)`
- テーブルの確認
`sql_dbmodels.Base.metadata.create_all(bind=engine)`でモデルの保存後自動でテーブルが追加されるので追加後、pgadminで各種設定を確認
###### 関数の作成
- identify_user.py
```
from sqlalchemy.orm import Session
import sql_dbmodels

def identify_user(sub: str,db: Session):
    user_data = db.query(sql_dbmodels.SQLUsers).filter(sql_dbmodels.SQLUsers.sub == sub).first()
    return user_data
```
- main.py　@app.get('/auth')を変更
```
@app.get('/auth') #認可コード受け取り場所 /auth
async def auth(request: Request, db: Session = Depends(get_db)): #認可コードを受け取り、送信してトークンを取得する関数
    try:
        token = await oauth.google.authorize_access_token(request) #非同期で認可コードを送りアクセストークンのリクエストを送る
    except OAuthError as e: #エラー時の処理　as e:エラー内容を変数eに保存
    
        raise HTTPException(
              status_code=400,
              detail="認証に失敗しました"
        ) #HTTPステータス（400エラー）とエラーメッセージ
    user = token.get('userinfo') #トークンの取得結果からuserinfoを取り出し、変数userに保存
    if user: #userあれば
        sub = user.get('sub')
        if sub:
            user_data = identify_user(sub, db)
            if user_data:
                if user_data.is_allowed == True:
                    request.session['uid'] = user_data.uid #user情報からuidを見つけて、セッションに保存
                    return "認証に成功しました"
                else:
                    raise HTTPException(
                        status_code=403,
                        detail="認証が許可されていません"
                        )
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                raise HTTPException(
                        status_code=403,
                        detail="ユーザー情報を送信しました。管理者の許可をお待ちください。"
                        )
        else:
            raise HTTPException(
                status_code=401,
                detail="正確なユーザー情報の取得に失敗しました"
                )
    raise HTTPException(
                status_code=401,
                detail="Googleからユーザー情報を取得できませんでした"
    ) #HTTPステータス（401エラー）とエラーメッセージ
```
- 変更箇所
```
#DBセッションを引数に追加
async def auth(request: Request, db: Session = Depends(get_db)):

#Googleのsubを取得してDBと照合
sub = user.get('sub')
if sub:
    user_data = identify_user(sub, db)
    if user_data:
        if user_data.is_allowed == True:
            request.session['uid'] = user_data.uid
            return "認証に成功しました" #ユーザー認証に条件追加、cookieセッションに保存する情報の変更 全データuser→uidのみ
        else:
            raise HTTPException(
                status_code=403,
                detail="認証が許可されていません"
            )
    else:
        db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
        db.commit()
        raise HTTPException(
            status_code=403,
            detail="ユーザー情報を送信しました。管理者の許可をお待ちください。"
        ) #subがDBにない時、subとuid（自動割り振り）を仮登録するようにした
else:
    raise HTTPException(
        status_code=401,
        detail="正確なユーザー情報の取得に失敗しました"
    )

#トークン取得失敗時のエラーメッセージの変更　他との区別
 raise HTTPException(
                status_code=401,
                detail="Googleからユーザー情報を取得できませんでした"
    )

```
### 設計・判断
- 新テーブルの追加をDBで分けるかテーブルで分けるか
- 結論：テーブルで分ける
- 理由：
- SQLAlchemyのORMを使用しており、SQLインジェクションを受けにくい構造
- DBの接続情報が流出する経路を考えたときに、.envの漏洩、通信の盗聴、ログへの誤出力、GitHubへの誤公開、サーバーへの不正侵入があるが、これらの事態になった時に、DBを分けていてもセキュリティ面の効果があまり発揮されない
- バックアップの漏洩だけDB分離の効果があるが、テーブルごとのバックアップのような設計で対処可能
- DB分離によるセキュリティ上の効果を高めるには、認証情報・アクセス権限・ネットワーク・実行環境などの分離も必要になる
- 同じDB内でもテーブル単位でアクセス権限を制限できる
### 学んだこと
### エラー・解決
### 次回やること
- トークンなしで引数を送ってテスト
- Google側設定

## 2026-11-02
### 作業内容
#### 新テーブルと関数のテスト
- 一時的にテスト用関数の用意
```
@app.post('/auth') #認可コード受け取り場所 /auth
async def authtest(request: Request, user: Users, db: Session = Depends(get_db)): #認可コードを受け取り、送信してトークンを取得する関数
    
    if user: #userあれば
        sub = user.sub
        if sub:
            user_data = identify_user(sub, db)
            if user_data:
                if user_data.is_allowed == True:
                    request.session['uid'] = user_data.uid #user情報からuidを見つけて、セッションに保存
                    return "認証に成功しました"
                else:
                    raise HTTPException(
                        status_code=403,
                        detail="認証が許可されていません"
                        )
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                raise HTTPException(
                        status_code=403,
                        detail="ユーザー情報を送信しました。管理者の許可をお待ちください。"
                        )
        else:
            raise HTTPException(
                status_code=401,
                detail="正確なユーザー情報の取得に失敗しました"
                )
    raise HTTPException(
                status_code=401,
                detail="Googleからユーザー情報を取得できませんでした"
    ) #HTTPステータス（401エラー）とエラーメッセージ
```
- 正常に`sub`が入ったデータ`user`を送信→`status_code=403,"ユーザー情報を送信しました。管理者の許可をお待ちください。"`と出て、pgadminで追加されていること、uidの自動採番、デフォルトのfalseを確認
- subを変更して送信→↑と同様の結果で、自動採番を確認
- 同データを再度送信→`403,detail="認証が許可されていません"`でfalseの確認
- pgadminで許可後、登録済み`sub`の入ったデータを送信→`200 "認証に成功しました"`
- `sub`を`""`で空にして送信→` 401,detail="正確なユーザー情報の取得に失敗しました"`
- 引数を`user:　Users | None = None`に変更して、データを`null`にして送信→
  `401,detail="Googleからユーザー情報を取得できませんでした"`

#### Google設定
- googlecloudconsoleにログインし、新しいプロジェクトを選択して、作成する
`URL:https://console.cloud.google.com`
- 各種設定
- Google Auth Platform
```
１．検索でGoogle Auth Platformを調べて開く
２．開始を選択して、設定項目を入力　アプリ情報→対象（外部）→作成
３．テストユーザーの追加
４．クライアントの作成
種類：WEBアプリ
　　　承認済みの JavaScript 生成元　なし　
　　　承認済みのリダイレクト URI　http://localhost:8000/auth
↑　構造上、Javascriptで直接ログイン手順を引き出すよりも、apiを介して行った方が、後のuid識別機能と組み合わせやすい
５．作成後、client_idとclient_secretを.envに保存
```
- 認証テスト
- `Missing "authorize_url" value`でurlに問題あり
- `server_metadata_url=''`にURIを追加が必要
`server_metadata_url='https://accounts.google.com/.well-known/openid-configuration'`#OIDCサービスを使用するためのディスカバリドキュメントのURI
- 再度テスト`アクセスをブロック: このアプリのリクエストは無効です　エラー 400: redirect_uri_mismatch`　←詳細↓エラー・解決
- エラーを解決し再度テスト
- ログイン画面表示→ログイン→`{"detail":"ユーザー情報を送信しました。管理者の許可をお待ちください。"}`
- DBの確認　追加されて、`uid,is_allowed`設定も成功
- trueにして再度ログイン成功

#### 関数にログイン依存の追加
- ログインと`is_allowed`を確認する関数の追加
- パス認証の数字だけ返す方法→ステータスコード、メッセージを返す方法に変更
- 理由：エラーの種類が多く、各々にifをしたらコードが長くなる
```
def login_checker(request: Request, db: Session = Depends(get_db)):
    uid = request.session.get('uid')
    if uid:
        permission = db.query(sql_dbmodels.SQLUsers.is_allowed).filter(sql_dbmodels.SQLUsers.uid == uid).scalar()
        if permission == True:
            check_result = 1
            return check_result 
        elif permission == False:
            raise HTTPException(
                        status_code=403,
                        detail="認証が許可されていません"
                        )
        else:
            raise HTTPException(
                status_code=401,
                detail="ユーザー情報が登録されていません"
                )
    else: 
        raise HTTPException(
                status_code=401,
                detail="ログインしてください"
                )
```
- Dependsにして追加
`login_check_result: int = Depends(login_checker)`
`if login_check_result == 1:`
- 全関数のチェック
```
ログイン済みcookie(True):全関数OK
ログイン済みcookie(False):全関数OK
非ログインcookie:全関数OK
＊ログイン済み（Null）チェックできなかった
→ログイン済み（Null）チェック方法：ログイン後テーブルからユーザー情報削除
結果：全関数OK
```
#### パスの変更
- `/login``/auth`を`/api/login``/api/auth`に変更しテストした
- コードのパス、google cloud consoleのクライアントのリダイレクトURLを変更

#### codexによるフロントエンド開発
‐ 命令の方針　バックエンドには触らせない、
- 命令文
```

【命令】

あなたの仕事は、~/English_vocab_quiz/web/vps-web/frontendを書き換えて、Googleログインのボタンを追加することです。

【実現すべきこと】

・/にログインボタン追加、ログインボタンを押すと/api/loginに移動するようにしてください

・/の内容を説明文（オリジナル英単語クイズです。挑戦するにはGoogleログインと管理者による利用許可が必要です。）の下にメニュー、挑戦する、（前回結果、問題追加）←Coming Soon、ログインのボタンを作って選択する形にしてください

・def login_checkerにおいて、HTTPエラー発生時のReactによる「/」へのリダイレクト


【条件】

・変更箇所は最後に説明してください

・認証情報やパスワードの置き場所は最後に説明してください

・バックエンドには基本手を加えず、必要になった場合は全ての処理を中断、終了したのち聞いてください

・既存の画面遷移、問題数指定、クイズ取得・採点機能を維持すること

・「前回結果」「問題追加」はComing Soonとして表示し、機能は実装しないこと

・Client Secret、パスワード、セッション秘密鍵などをフロントエンドに記述しないこと

・バックエンドのコードは変更しないこと。変更が必要になった場合は、その理由を説明し、ユーザーの許可を待つこと

・作業後は変更したファイルと内容、実施したテスト、未完了の作業を報告すること


【今回のバックエンド変更点】

・OIDCの追加

・OIDCのIDトークンを利用して個人を認証し、uidを発行、識別する機能

・認証の流れ
/api/loginでGoogleに認可コードの送り場所を示し、認可サーバーにリダイレクトした後、/api/authで認可コードを受け取り、トークンのリクエストの送信、subによる個人識別を行う

・また、クイズで扱うAPIはdef login_checkerに依存しており、ここでユーザーがログインしているか、許可設定されているかを監査する。ログインされていない、許可されていないなどの時はHTTPエラーとエラーメッセージが送信される。このエラーメッセージを表示するとともに、HTTPエラー時には「/」にリダイレクトされるようにReact側で設定を行う必要がある


【完了条件】

・実現事項の達成

・脆弱性のチェック
機密情報の漏洩、ログイン先URLの安全性、既存APIへの影響、依存パッケージの既知の脆弱性を可能な範囲

・追加、変更箇所をまとめて説明できるようにする

```
- chatgptの追加案
```
【ChatGPTによる追加指示・改善案】

１．ログインボタンの実装

・ReactからFastAPIの/api/loginへは、通常のブラウザ画面遷移でアクセスすること

・開発環境ではhttp://localhost:8000/api/login、本番環境では/api/loginへ遷移させること

・既存のVite設定やAPI接続方式を確認し、可能な限り再利用すること

・ログインボタンの追加に伴い、既存の「挑戦する」から/quizへの遷移を変更しないこと


２．HTTPエラー処理と画面遷移

・GET /api/quizとPOST /api/quizでHTTP 401・403が返された場合、React側でエラーを処理すること

・401・403の場合はトップページ「/」へ戻し、FastAPIから返されたエラーメッセージを表示すること

・「/」へ遷移した後もエラーメッセージが失われないようにすること

・HTTP 500や通信障害などは認証・認可エラーと区別し、適切なエラーメッセージを表示すること

・/quizに直接アクセスされた場合も、認証されていないユーザーにクイズデータを表示しないこと


３．セッションCookieの取り扱い

・既存のAPI通信方式を調査し、セッションCookieが必要な通信で正しく送信されるようにすること

・ReactとFastAPIが異なるオリジンで動作する開発環境では、必要に応じてcredentials: "include"などを設定すること

・CORS設定の変更が必要な場合は、バックエンドを変更せず、理由を報告して許可を待つこと

・フロントエンドの表示状態だけで認証済みと判断せず、既存のFastAPI側の認証・認可処理を維持すること


４．Google認証成功後の画面遷移

・現在、FastAPIの/api/authは認証成功時に成功メッセージを返す構成である

・Google認証成功後にReactへ自動的に戻る処理は、今回の実装対象外とすること

・自動リダイレクトの実装にバックエンドの変更が必要な場合は、変更せずに理由を報告すること


５．既存機能の保護

・既存のクイズ取得・採点処理を勝手に削除・変更しないこと

・既存のパスワード認証機能を勝手に削除・変更しないこと

・新しいバックエンドAPIを必要とする機能を勝手に追加しないこと

・既存の画面構成・API通信処理を調査したうえで、最小限の変更で実装すること


６．セキュリティの確認

・Client Secret、セッション秘密鍵、パスワードなどをReactのソースコードやViteの環境変数に記述しないこと

・ログイン先URLが開発環境・本番環境で適切に設定されているか確認すること

・既存APIへの影響や、機密情報がブラウザに公開される可能性を確認すること

・依存パッケージの既知の脆弱性を、可能な範囲で確認すること

・確認できなかった項目は、安全と断定せず、その旨を報告すること


７．テスト・完了条件

・npm run buildなどで、フロントエンドのビルドが成功することを確認すること

・ログインボタンからGoogle認証を開始できるか確認すること

・既存のクイズ取得・採点機能が維持されているか確認すること

・HTTP 401・403を受け取った際の画面遷移とエラーメッセージ表示を確認すること

・HTTP 500や通信障害などの処理を確認すること

・/quizへの直接アクセス時に、未認証ユーザーへクイズデータを表示しないことを確認すること

・テストを実施できなかった場合は、成功扱いにせず、理由と必要な確認方法を報告すること

・作業終了後は、変更したファイル、実装内容、テスト結果、未完了事項をまとめて報告すること

・開発環境（React：localhost:5173、FastAPI：localhost:8000）と本番環境の両方でログイン先が正しくなるようにすること
```

#### SessionMiddlewareの署名鍵の修正

・Codexによるフロントエンドの実装後、SessionMiddlewareの署名鍵に以下のセキュリティ上の問題があると指摘された。

・secret_keyに環境変数ではなく、固定文字列を渡していた。
修正前：`secret_key="SECRET_COOKEY"`これでは環境変数ではなく文字列と認識する
修正後：`secret_key=SECRET_COOKEY`



### 設計・判断
### 学んだこと
### エラー・解決
- リクエスト無効エラー
- 詳細文：認可リクエストで渡された redirect_uri が、OAuth クライアント ID の承認済みリダイレクト URI と一致しません。
- 原因予想：localhost と　http://127.0.0.1:8000/の不一致
→`http://localhost:8000/auth`コードと登録先共に同じ
- 原因予想２：検索時のURLの指定が`127.0.0.1:8000`
→localhostに変更でログイン可能に
- 原因：検索時のURLの指定が`127.0.0.1:8000`でコードと承認済みリダイレクトURIが`localhost`と一致しなかったから
- 解決：`localhost`に統一
### 次回やること
- フロントエンドテスト

## 2026-11-03
### 作業内容
#### フロントエンドテスト
##### ログイン
- 非ログインでの挑戦禁止＋リダイレクト 〇
- Falseでのログイン後のメッセージとリダイレクト ✕（リダイレクト）`400 Bad Request`
- True状態でのログイン ✕ `400 Bad Request`
```
・http://127.0.0.1:5173/からのログイン→失敗
・http://localhost:5173/→成功
詳細は↓エラー・解決
```
- True状態でのログイン(localhost) △ 認証〇 リダイレクト✕
- False状態でのログイン(localhost) △ Google認証〇 利用許可✕ リダイレクト✕
- データなし状態でのログイン △ Google認証〇 仮登録〇 リダイレクト✕

- Reactのリダイレクトが機能していない
  - Reactのリダイレクト→`login_checker`のときだけ
  - auth時のリダイレクトは別途必要

#### 認証後のリダイレクト
- 候補
```
1. FastAPIのGET "/"にlogin_checkerを導入する
2. RedirectResponseでReactへ戻す＋クエリパラメーターで判別
- FastAPIで認証結果を判定
3. FastAPI側でGUI（HTML画面）を用意する
4. HTTPレスポンスヘッダーに認証結果を追加する
- カスタムヘッダーで成功・失敗を区別する。
- Nginxのアクセスログにヘッダー情報を記録する。
5. ログ記録用の関数を別に作成して呼び出す
- 認証結果が確定した時点でログ記録関数を呼び出す。
- その後、Reactへリダイレクトする。
6. async defを使って途中から処理を分ける
- 認証処理とログ記録処理を別の関数に分ける。
- awaitや非同期処理を使って実行することを検討する。
```
- ログ管理しつつ、リダイレクトをしたい
- 2+5で行う
##### 2:RedirectResponseの設定
- 各関数の`raise`を`RedirectResponse`に変更して、パラメータを割り振る
```
           user_data = identify_user(sub, db)
            if user_data:
                if user_data.is_allowed == True:
                    request.session['uid'] = user_data.uid #user情報からuidを見つけて、セッションに保存
                    return RedirectResponse(url="http://localhost:5173/?auth_result=allowed") 
                else:
                    return RedirectResponse(url="http://localhost:5173/?auth_result=denied") 
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                return RedirectResponse(url="http://localhost:5173/?auth_result=requested") 
        else:
            return RedirectResponse(url="http://localhost:5173/?auth_result=data_failed") 
    return RedirectResponse(url="http://localhost:5173/?auth_result=google_request_failed") 
```
- react側で判断させるために、codexに今回の変更を伝える
```
今回のあなたの仕事は　@app.get('/api/auth')  の結果として送られるクエリパラメータに応じて、reactの画面にメッセージを表示させることです。

変更点
            if user_data:
                if user_data.is_allowed == True:
                    request.session['uid'] = user_data.uid #user情報からuidを見つけて、セッションに保存
                    return "認証に成功しました"
                else:
                    raise HTTPException(
                        status_code=403,
                        detail="認証が許可されていません"
                        )
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                raise HTTPException(
                        status_code=403,
                        detail="ユーザー情報を送信しました。管理者の許可をお待ちください。"
                        )
        else:
            raise HTTPException(
                status_code=401,
                detail="正確なユーザー情報の取得に失敗しました"
                )
    raise HTTPException(
                status_code=401,
                detail="Googleからユーザー情報を取得できませんでした"
                    return RedirectResponse(url="http://localhost:5173/?auth_result=allowed") 
                else:
                    return RedirectResponse(url="http://localhost:5173/?auth_result=denied") 
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                return RedirectResponse(url="http://localhost:5173/?auth_result=requested") 
        else:
            return RedirectResponse(url="http://localhost:5173/?auth_result=data_failed") 
    return RedirectResponse(url="http://localhost:5173/?auth_result=google_request_failed") 
‐以上の様にraiseでHTTPステータス＋discriptionで表示していた方法から、リダイレクト＋クエリパラメータでデータを送信する形に変えました。

成功要件

・リダイレクトが可能

・各段階に応じて、それぞれ対応するエラーメッセージが表示されること

・クエリパラメータが存在しない場合通常ページが表示されること

・既存機能が動くかテストを行い、結果を示すこと

条件

・変更箇所の記録必須

・バックエンドには手を付けない

・最小限の変更　既存のコードの確認必要

・表示するメッセージ
auth_result	メッセージ
allowed	ログインに成功しました。
denied	アプリの利用が許可されていません。
requested	ユーザー情報を送信しました。管理者の許可をお待ちください。
data_failed	正確なユーザー情報の取得に失敗しました。
google_request_failed	Googleからユーザー情報を取得できませんでした。
```
- 実装完了後
- テスト(API)
```
True 〇
False 〇
データなし 〇
データなし（別アカウント） 〇
```
‐ テスト（クエリパラメータ直接指定、エラーメッセージと挑戦時の誤って認可されないか）
```
allowed 〇
denied 〇
requested 〇
data_failed 〇
google_request_failed 〇
```
##### 5:ログ関数の導入
- Pythonログの学習→ [logging.md](https://github.com/binara-study/Python-study-log/blob/main/standard-library/logging.md)に記録
- ログ設計
```
認証結果に応じてログレベルとメッセージを変更する。
ユーザーを特定できる場合はuidをログに追加する。
.各ログメッセージ
ERROR：トークンリクエスト送信エラー（e.errorを追加）
INFO：認証成功（uidを追加）
INFO：認証済未許可（uidを追加）
INFO：新規登録（uidを追加）
WARNING：sub取得失敗
WARNING：Googleユーザー情報取得失敗
・uidの記録
既存ユーザーは`user_data.uid`を使用する。
新規ユーザーはDB登録後に再検索し、ログに記録する。
logger.info("認証成功 uid=%s", user_data.uid)のように%sでuidを埋め込む。

```
- ログ記述用ファイル`logger.py`、作成するログ記述関数`auth_logging()`を作成し  import
- 書いてみたらファイルである必要がなかったため、main.pyに直接書きこむ

```
from logging import getLogger, StreamHandler, Formatter, INFO, WARNING

logger=getLogger(__name__) #ログ出力命令
handler=StreamHandler() #ログ出力方法
logger.setLevel(INFO) #扱うログレベルの指定

@app.get('/api/auth') #認可コード受け取り場所 /auth
async def auth(request: Request, db: Session = Depends(get_db)): #認可コードを受け取り、送信してトークンを取得する関数
    try:
        token = await oauth.google.authorize_access_token(request) #非同期で認可コードを送りアクセストークンのリクエストを送る
    except OAuthError as e: #エラー時の処理　as e:エラー内容を変数eに保存
        logger.error("トークンリクエスト送信エラー: %s", e.error)
        raise HTTPException(
              status_code=400,
              detail="認証に失敗しました"
        ) #HTTPステータス（400エラー）とエラーメッセージ
    user = token.get('userinfo') #トークンの取得結果からuserinfoを取り出し、変数userに保存
    if user: #userあれば
        sub = user.get('sub')
        if sub:
            user_data = identify_user(sub, db)
            if user_data:
                if user_data.is_allowed == True:
                    request.session['uid'] = user_data.uid #user情報からuidを見つけて、セッションに保存
                    logger.info("認証成功 uid=%s", user_data.uid)
                    return RedirectResponse(url="http://localhost:5173/?auth_result=allowed") 
                else:
                    logger.info("認証済未許可 uid=%s", user_data.uid)
                    return RedirectResponse(url="http://localhost:5173/?auth_result=denied") 
            else:
                db.add(sql_dbmodels.SQLUsers(sub=sub, is_allowed=False))
                db.commit()
                added_data = identify_user(sub, db)
                logger.info("新規登録 uid=%s", added_data.uid)
                return RedirectResponse(url="http://localhost:5173/?auth_result=requested") 
        else:
            logger.warning("sub取得失敗")
            return RedirectResponse(url="http://localhost:5173/?auth_result=data_failed") 
    logger.warning("Googleユーザー取得失敗")
    return RedirectResponse(url="http://localhost:5173/?auth_result=google_request_failed") 
    #HTTPステータス（401エラー）とエラーメッセージ

```
- テスト
- 失敗　原因`logger.addHandler(handler)`と`handler.setFormatter(formatter)`を忘れていた
- 再テスト
- ログイン済許可、未許可、新規いずれの場合もログがターミナルに表示された
- Warningの２つは調査できなかった
- URLを直接指定した場合は、FastAPIには関係ないためリダイレクトのみ行われた

#### Linuxカーネルの脆弱性対策（CVE-2026-98432）
- ↑を受けて10/30にカーネル更新の対策を行ったが、その時点では今回の脆弱性の対策がなされていなかったので、新たに対策を行った。
- CertbotとVPSへのSSHを使用しているため、TCP通信を完全に遮断することはできない
##### 脆弱性の概要
- CVE：CVE-2026-98432
- 深刻度：CVSS 9.8（Critical）
- LinuxカーネルのIPv4 TCP接続処理におけるUse-After-Free（解放済みメモリの使用）の脆弱性。
- 認証されていない外部の攻撃者によって、リモートコード実行などが発生する可能性がある。

##### 実施した対策（2026/11/03）
- iptablesによる一時的な対策
`sudo iptables -I INPUT 1 -p tcp -m u32 --u32 '0>>24&0x0f=6:15' -j DROP`
- `-I INPUT 1`：INPUTチェーンの先頭にルールを追加。
- `-p tcp`：TCP通信を対象にする。
- `-m u32`：パケットのヘッダー情報を数値として検査する。
- `0>>24&0x0f=6:15`：IPv4ヘッダー長が6〜15（24〜60バイト）のパケットを検出する。
- `-j DROP`：条件に一致したパケットを破棄する。
通常のIPv4ヘッダー長は20バイト（値5）。20バイトより長いヘッダーにはIPv4オプションが含まれる。
今回の脆弱性に関係するIPv4オプション付きTCPパケットを遮断することで、攻撃リスクの軽減を図る。

- ルールの適用確認
`sudo iptables -S INPUT`
実行結果：
```
-P INPUT DROP
-A INPUT -p tcp -m u32 --u32 "0x0>>0x18&0xf=0x6:0xf" -j DROP
```

- Certbotへの影響確認
`sudo certbot renew --dry-run`
実行結果：
```
Congratulations, all simulated renewals succeeded:
  /etc/letsencrypt/live/my-webquiz.duckdns.org/fullchain.pem (success)
```
- 成功

- SSHへの影響確認
- 接続した状態で、新規ターミナルからSSH接続をテスト
- 成功
##### 注意点
- iptablesに直接追加したルールは、再起動やUFWの再読み込みなどで消える可能性がある。
- 根本対策には修正済みLinuxカーネルへの更新と再起動が必要

##### ルールの削除方法
`sudo iptables -D INPUT -p tcp -m u32 --u32 '0>>24&0x0f=6:15' -j DROP`

##### 今後の対応
- テスト段階の最新カーネルの更新をするか否かを考える。
- Ubuntuの修正済みカーネルが正式配布されたら更新する。
- 更新後に再起動し、`uname -r` でバージョンを確認する。
- 修正適用を確認した後、一時対策ルールを削除する。

##### 参考資料
- [Ubuntu公式：CVE-2026-98432](https://ubuntu.com/blog/fixes-available-in-proposed-pocket-for-cve-2026-98432)
- [AWS Security Bulletin](https://aws.amazon.com/security/security-bulletins/2026-160-aws/)

### 設計・判断
### 学んだこと
### エラー・解決
- 400 Bad Request
  - `127.0.0.1:5173`からGoogleログインを開始すると失敗する
  - `localhost:5173`からログインすると成功する

- 究明方法
  - `except OAuthError as e:`でエラー時の例外情報をeとして受け取とっていた
  - `print("OAuth error:", e.error)`でターミナルにエラーを表示

- 原因:→ `mismatching_state`　stateの不一致
- stateはランダムな値を認証時に送信すると同時にセッションに保存することで、OAuthプロバーダーからのコールバック時に別の認証URLとの判別ができる　値の照合が合わなかったら拒否しアラームで伝えることができると学んだ
  → `127.0.0.1:5173/`から認証を開始した際にstateの照合情報を127.0.0.1側のセッションCookieに保存しているけど、redirect URIは`localhost:8000/api/auth`に返す設計になっているから、Cookieが送信されずstateのランダムな合言葉が照合できずにエラーが起きた

- 解決
  - `localhost:5173`に統一してログインする
---
- True→Falseに変更したがログインが通るエラー
- 原因
- pgAdminの画面上では`is_allowed=False`に変更されていたが、実際のDBには反映されておらず、`True`のままだった。
- テーブルを開き直すことで判明した。
- 解決
- 再度`is_allowed=False`に変更して保存。

### 次回やること
- 最終チェック後VPSデプロイ

## 2026-11-04
### 作業内容
#### VPSデプロイ前チェック
##### 変更箇所
- cookie導入
- OAuth2.0を使ったOIDC導入
- /login,/auth,クエリパラメータ導入
- フロントエンドの変更
- ログ機能追加
- 各関数をOAuth準拠に変更
##### セキュリティチェック
**OAuth**
- state:リダイレクトURIのホスト名をlocalhostに設定した認可サーバーに127.0.0.1でリクエストを送った時に、`mismatching_state`とstateの不一致エラーが起こり、作動していることを確認した。
- リクエスト元として127.0.0.1のcookieにstateを保存していたが、コールバック先はlocalhostになっていた
**Nonce**
- Nonce：トークンが誰のものかを判別させることで、トークンが盗まれたときになりすましを防ぐ。セッションのnonceとトークンに付加されたnonceを比較してこのセッション用のトークンなのかを判断する
- セッションのnonceを変える？

**PKCE**
- PKCE:最初にクライアントがクライアントがランダムな検証用コードcode_verifierを生成し、ハッシュ化(SHA-256)させたcode_challengeを作る→認可サーバーに認可リクエストとcode_challengeを伝える→Googleはcode_challengeを保存し、クライアントに認可コード（引換券）を渡す→クライアントがcode_verifierと認可コード（引換券）を送る→認可サーバーはcode_verifierを再度ハッシュ化(SHA-256)してcode_challengeと一致するか比較する→一致すればアクセストークンと交換して返信する
- code_verifierを変える？

###### セッションハイジャック
- ↑の二つを改ざんするためにセッションハイジャックを試したが、これではピンポイントでNonceとcode_verifierを変えることが出来なかった
- - セッションハイジャックの仕組みと対策について、[YouTube「【初心者向け】パスワード不要でログイン突破？セッションハイジャックの恐怖」](https://www.youtube.com/watch?v=_1T3jrW1RBY)を参考に学習した。
- セッションハイジャックの流れ
```
1. 登録済みTrueユーザーでログイン
2. 正規ユーザーのCookieを開発者ツールの`Application → Cookies`や
`Network → ?token=~~~のヘッダー`から取得する
3. 別のログインしていないブラウザにコピーしたCookieを設定
- 開発者ツールの`Application → Cookies`からsessionの値を書き換える
4. クイズに挑戦できる
→cookie内の情報にsubなどのデータが入っているので、既に認証済ユーザーとしてログインした状態と認識されて挑戦出来た
```
- セッションハイジャックの防止→HTTPS通信以外にSecure,HTTPOnly,Samesite,cookieの期限の設定が必要
- セッション設定へ↑の項目を追加 参考：[Starlette公式ドキュメント「Response.set_cookie()」](https://starlette.dev/responses/#set-cookie)
```
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_COOKEY,
    secure=True, #HTTPS,SSLのときだけcookieがサーバーに送信されるかどうかのブール値
    httponly=True, #JavaScript から Cookie にアクセスできないようにするかどうかのブール値
    samesite="lax", #クロスサイトリクエストを防ぐ
    max_age=3600 #有効期限（秒）
    )
```
- samesite補足
```
Strict：クロスサイトリクエストではCookieを送信しない。　＊これだとOAuthのコールバック時にcookieが送信されない
Lax：クロスサイトの通常のリンクによるGET画面遷移などでは送信を許可する。
None：クロスサイトでもCookie送信を許可する（Secure属性が必要）。
```
**テスト**
- `secure`が存在しないエラー
- `sessionMiddleware`では、`secure=True`ではなく`https_only=True`
- `http_omly`は自動でTrue *`secure`は`Response.set_cookie()`
- `samesite="lax"`は`same_site="lax"`
- 参考[Starlette公式ドキュメント「SessionMiddleware」](https://starlette.dev/middleware/#sessionmiddleware)
- 動かないと思っていたが`https_only=True`ありの状態で動いた→ブラウザがlocalhostを例外的に扱うため
- 追加項目のテスト
```
・Apllication→CookieでHTTPOnly,Secureにチェック 〇 ,Samesite Lax 〇
・HTTPSで動くかは本番で確認
・SameSite
コールバック出来ている確認→ログイン 〇
クロスサイトは後日テスト
・max_age=10にしてCookieが消えるかチェック　ログインして１０秒後、Cookiesを再度開くと消えた 〇　クイズ挑戦拒否 〇

```
###### Nonceのチェック
- セッションハイジャックを調整していた中で、Cookieの署名鍵を変更した後、別アカウントでGoogleログインを押した際に、Googleログイン画面のURLで`client_id,nonce,response_type,state,flowName,continue,app_domain,rart`などのパラメータがあった
- この中の`nonce`を書き換えてログインする　ログイン成功→ここのnonceを変えても効果が無かった
- 仮説：urlはこれから送るnonceでそれを送信時にcookieに保存して帰ってきてから確認するから変えても意味が無かった　→　✕
- 理由：Googleのアカウント選択画面に遷移した時点で、Googleはすでに認可リクエストを受け付けており、選択画面のURLを変更しても反映されないから？今回変更したURLはGoogleが認可リクエストを受け付けた後、アカウント選択画面を表示するためのURLを絞るためのものでnonceの中身として送るパラメータではない。
- Googleの/signin/...にあるnonceを書き換えても、Request URL（auth?response_type=code...）のnonceは変わらなかった→auth?response_typeのRequest URLを先に送っていて、googleはこれをもとに判断していると思われる
- このRequest URLを書き換えて送る
- `nonce=`以下を`korehatesuto`に変えて送る↓で、nonceの前に弾かれている
```
400 Bad Request→state不一致エラー
404 Not Found→Chromeの開発者ツール（DevTools）が/.well-known/appspecific/com.chrome.devtools.json、FastAPIに対して設定ファイルを探すリクエストを送ったがファイルが無かったため
```
- URLを書き換える方法ではstate不一致エラーしか起きず断念　AIの用意した以下の方法を試す

- **nonce改ざんによるチェック**
- `/api/login`の`authorize_redirect()`で生成したリダイレクトURLの`nonce`だけを書き換えた。
- Authlibがセッションに保存した元の`nonce`は変更しない。

**変更したコード**
```python
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

@app.get("/api/login")
async def login(request: Request):
    url = request.url_for("auth")
    response = await oauth.google.authorize_redirect(request, url)

    parts = urlsplit(response.headers["location"])
    params = parse_qsl(parts.query, keep_blank_values=True)

    params = [
        (k, "korehatesuto" if k == "nonce" else v)
        for k, v in params
    ]

    response.headers["location"] = urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        urlencode(params),
        parts.fragment
    ))

    return response
```

**検証結果**
- Googleログイン後、FastAPIで`500 Internal Server Error`が発生。
- ログに`InvalidClaimError("nonce")`が表示された。
- `authlib/oidc/core/claims.py`の`validate_nonce()`でnonceの不一致を検出したことを確認。
- 検証後`/api/login`を元のコードに戻した。

###### PKCEのチェック
- nonceのチェックの時にURLを確認したがcode_challengeやverifierなどそれらしいものが無かった
- AuthlibではPKCEを導入するためには`"code_challenge_method": "S256",`をclient_kwargsに登録しなければならない事が分かった
- - [Authlib公式ドキュメント](https://docs.authlib.org/en/stable/oauth2/client/web/index.html#oauth-2-0-code-challenge)のWebClients-OAuth 2.0 Code Challengeを参考にPKCEを導入した。
- `client_kwargs`に`"code_challenge_method": "S256",`を追加した
- ログイン時のURLに`code_challenge=`が追加されていることを確認した
- PKCE導入後のコードチェック
```
True 〇
False 〇
データなし 〇
Trueログイン後挑戦前False変更 〇
```

- **PKCE改ざんによるチェック**
- `/api/login`の`authorize_redirect()`で生成したリダイレクトURLの`code_challenge`だけを書き換えた。
- Authlibがセッションに保存した元の`code_verifier`は変更しない。

**変更したコード**
```python
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

@app.get("/api/login")
async def login(request: Request):
    url = request.url_for("auth")
    response = await oauth.google.authorize_redirect(request, url)

    parts = urlsplit(response.headers["location"])
    params = parse_qsl(parts.query, keep_blank_values=True)

    if not any(k == "code_challenge" for k, v in params):
        raise RuntimeError("PKCEが有効ではありません")

    params = [
        (k, "A" * 43 if k == "code_challenge" else v)
        for k, v in params
    ]

    response.headers["location"] = urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        urlencode(params),
        parts.fragment
    ))

    return response
```

**検証結果**
- Googleログイン後、トークンリクエストで`invalid_grant`が発生。
- Googleがトークン交換を拒否したことを確認。
- `code_challenge`と`code_verifier`の不一致によって拒否された可能性が高く、PKCEの検証が機能していると考えられる。
- 検証後、`/api/login`を元のコードに戻した。

##### ログアウト機能追加
**バックエンド**
- ログアウトが無いとセッションが残り続けてしまう
- 参考動画では`pop`を使用していたが、このアプリでは`uid`で区別して、追加しているので`userやuid`だけでは他のデータが残る→clear()ですべて消す
- リダイレクト時のパラメーターでreactからメッセージを表示する
```
@app.get('/logout')
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="http://localhost:5173/?status=logouted")
```
- get('/ogout')/→post('/api/logout')に変更
- 理由：CRSF攻撃防止のために状態変遷を伴う操作にはGETではなくPOSTで行うべきだから
- 参考：[OWASP「Cross-Site Request Forgery Prevention Cheat Sheet」](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- CRSF＝ユーザーがログインしているWebサイトに対して、攻撃者がユーザーの意図しないリクエストを送信させる攻撃
**フロントエンド**
- codexにログアウト用フロントエンド、画面遷移Reactを追加させる＋画面のレイアウトを変更する
- 命令文
```
クイズアプリにログアウト機能を作りました。あなたは、このログアウト機能にpostを送るためのエンドポイントのボタンを作ってください。また、／画面のレイアウトを　２＊２で並べているところを上から　挑戦する１→前回結果１→問題追加１→ｇｏｏｇｌｅログインとログアウトで１列と縦並びにしてください　
完成条件
レイアウトが指示通りになっている
ログアウト後、クエリを受け取って以下のメッセージを表示する"ログアウトしました"
テストを行い他機能含めて利用可能であること
条件
バックエンドに変更を加えない
変更箇所の記録必須
最小限の変更　既存のコードの確認必要
変更箇所は説明必須
既存APIの使用は必ず確認する
変更箇所
以下のコードを追加
@app.post('/api/logout')
def logout(request: Request, login_check_result: int = Depends(login_checker)):
        request.session.clear()
        return RedirectResponse(url="http://localhost:5173/?status=logouted")
```
- テスト　レイアウト 〇、ログアウト 〇、ログアウト状態でログアウト 〇、cookieの削除 〇、再ログイン 〇
### 学んだこと
### エラー・解決
### 次回やること
- 本番環境導入

## 2026-11-05
### 作業内容
#### CSRFによるsamesiteの確認
- CRSFの学習 [詳細](https://github.com/binara-study/Security-Study-Log/blob/main/Web/CRSF.md)
- codexでCSRF用の偽サイトを作って行う
- 命令文
```
CSRFの仕組みを学習するため、ローカル環境に検証用の悪意あるWebサイトを作成してください。

目的
ログイン済みのクイズアプリに対して、別サイトからPOSTリクエストを送信し、SameSite=LaxによってセッションCookieが送信されないことを検証する。

環境
・クイズアプリ：`http://localhost:5173`
・FastAPI：`http://localhost:8000`
・攻撃対象：`POST http://localhost:8000/api/logout`
・偽サイト：`http://127.0.0.1:9000`

実装要件
1. 偽サイトは作業用ディレクトリ(~/English_vocab_quiz/test.samesite)に作成する。
2. Python標準ライブラリのHTTPサーバーなどで起動できるようにする。
3. 偽サイトに「攻撃実行」ボタンを配置する。
4. ボタンをクリックすると、HTMLフォームを使用してクイズアプリのログアウトAPIにPOSTリクエストを送信する。
5. JavaScriptのfetchではなく、通常のHTMLフォームを使用する。
6. 検証方法をREADMEに記載する。

注意事項
・既存のクイズアプリのコードは変更しない。
・認証Cookieや秘密情報を収集・表示・保存しない。
・外部サーバーへ通信しない。
・すべてローカル環境で検証する。
```
**テスト実行**
- same_siteを"none"にする ＊webサーバー再起動しないと設定反映されない
- ログインして、開発者ツールのApplication→Cookiesで設定とcookieがあることを確認
- 偽サイト：`http://127.0.0.1:9000`にアクセスして攻撃する
- cookieが消えて、挑戦時にログインを求められたら成功
- same_siteを"lax"に戻して同じくテストして、cookieが消えずに挑戦出来たら"lax"の動作確認終了

#### VPS移行準備
- codexに現在の状況からVPSデプロイする上で足りない事項をレビューしてもらい、対策を進める
**リダイレクト先URLの変更**
- 評価：最優先	localhost:5173固定のリダイレクト	本番URLへの切り替え
- 移行に向けて`http://localhost:5173`にしていたリダイレクト先URLを環境変数に置き換えることで移行しやすくする
`RedirectResponse(url="localhost:5173/?auth_result=allowed")`から
`RedirectResponse(url=f"{FRONTEND_URL}/?auth_result=allowed")`に変更

**セッション署名鍵の未設定チェックの追加**
- 評価：高	セッション署名鍵の未設定チェック不足	起動時に必須設定を検証
- app.add_middlewareの直前にifをつけてセッション署名鍵があるか調べてから行うようにする
`if SECRET_COOKEY:`をつけたが、これではスペースだけの時はOKになってしまう
```
if not isinstance(SECRET_COOKEY, str) or not SECRET_COOKEY.strip():
    raise RuntimeError("セッション署名鍵が設定されていません")
```
を追加して、空白時も止めるようにし、RuntimeErrorで実行エラーを起こすようにする
- テスト
```
・鍵なし
raise RuntimeError("セッション署名鍵が設定されていません")
RuntimeError: セッション署名鍵が設定されていません

・鍵空白
raise RuntimeError("セッション署名鍵が設定されていません")
RuntimeError: セッション署名鍵が設定されていません

・ランダム文字列
起動
```

**バックエンドの自動テスト**
- 評価：高	バックエンドの自動テストが0件

**認証失敗時の例外処理**
- 評価：高	認証失敗時の例外処理
- OAuthErrorとは別の例外が発生したとき、捕捉できずに500 Internal Server Errorになる
- 署名が一致しない時のエラーを捕捉するJoseErrorを追加する
- JoseErrorはJWS,JWT,JWEの署名検証、クレーム検証、復号処理に関するエラーに向けて設計された
```
from joserfc.errors import JoseError

    except JoseError as e: #JoseErrorを追加
        logger.warning("IDトークン検証エラー: %s", e.error)
        raise HTTPException(
            status_code=401,
            detail="IDトークンの検証に失敗しました"
        ) #401エラーとメッセージ
```
- `except`以下を`OAuthError`の下に追加
‐ テスト
```
nonce改ざんエラーを再実行する
(WARNING)2026-11-05 19:21:36,399-IDトークン検証エラー: invalid_claim
```
**CSRF対策強化**
- 評価：高	管理API・ログアウトのCSRF対策
- 多層防御技術を追加する
- same_siteに加えて、標準ヘッダーによるorigin検証を追加する
- originやrefereはヘッダーに含まれる→ヘッダーからデータを受け取って照合
- ヘッダーからのデータ取得は`request.headers.get` 参考[Starlette公式ドキュメント：Requests（Headers）](https://starlette.dev/requests/#headers)
```
origin=request.headers.get("origin")
referer=request.headers.get("referer")
```
- ログイン時、開発者ツールのネットワークでrefererのURLがhttp://localhost:5173/だった→リクエスト元URLはフロントエンドのURL
- ifでURLが違うときには弾く関数を作る
- リクエストに対するフィルターとして使うので、起動時のチェックではなくリクエストに依存先として取り入れる
- def check_origin()を作り、logoutなど必要なリクエストと関連付ける
```
from urllib.parse import urlsplit

def origin_checker(FRONTEND_URL,request: Request):
    origin = request.headers.get("origin")
    referer = request.headers.get("referer")

    if origin:
        if origin == FRONTEND_URL:
            return 1

    elif referer:
        parsed = urlsplit(referer)
        referer_origin = f"{parsed.scheme}://{parsed.netloc}"

        if referer_origin == FRONTEND_URL:
            return 1

    raise HTTPException(
        status_code=403,
        detail="不正な経路からのアクセスです"
    )
```
- referer_originのリクエスト元URL指定は、リクエストをした時のURLなので`/quiz`など`/○○`が続くことがある→urlsplitでURLを分解し、オリジン部分だけを取り出してFRONTEND_URLと照合する
- logoutの`login_checker`にifでresultが１かどうかのチェックを入れ忘れていたが、作動していているので、HTTPExceptionがあればreturnで判別する必要がないことが分かった
- returnの数字を消して　`origin_check_result = Depends(origin_checker)`を追加した
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- CRSF対策のテスト

## 2026-11-06
### 作業内容
#### GitHub ActionsのCI/CD導入
- CSRF対策のテストを始める前に、CI/CDのCIによるテストの自動化の仕組みを作る
##### GitHub Actionsの学習
‐ [詳細、制作ログ](https://github.com/binara-study/DevOps-Study-Log/blob/fef6d8f967507cccabafae5bdc862a314c15e10b/CI-CD/GitHub-Actions/GitHub-Actions.md)
##### pytestの学習
- codexに作らせたテストコードのチェックやリファクタリングを行うためにpytestの学習を行う
- 各部品を自分で作りながら確認して、codexのものと比較する　＊変更：codexに作らせたひな形の意味が分からなかったので、自分で作る
- [学習ログ](https://github.com/binara-study/Python-study-log/blob/8132071a186f5a8e784870cbb5df6b70bd28e133/testing/pytest.md)

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- テストコード制作

## 2026-11-08
### 作業内容
#### テストコード制作
- [詳細](https://github.com/binara-study/Python-study-log/blob/8132071a186f5a8e784870cbb5df6b70bd28e133/testing/pytest.md)
- 作成できたものは随時 testsに追加
### 設計・判断
**`login_checker`の変更**
- 今→if == 1でTrue、FalseはHTTPエラーで分けているが、`origin_checker`導入時に他がHTTPエラーならif == 1なしでもよいと気付いた
- 動作に変わりないのでそのままにしていたが、ipytest制作時に`if == 1`のチェックを毎回する必要が出てきたため、`origin_checker`と同様の`return`で何も返さない使用に変更する
- `if login_check_result == 1:`の削除
- `login_check_result: int = Depends(login_checker)`の`int`指定削除
- インシデント戻す
- login_checker変更
```
if permission == True:
    return
```
### 学んだこと
### エラー・解決
### 次回やること
- テストコード続き

## 2026-11-09
### 作業内容
#### 前回続き

### 設計・判断
- logoutの`RedirectResponse`のurlを変更
- 変更前`(url=f"{FRONTEND_URL}:?status=logouted")`と:?で空のポートを指定しているみたいになっていた
- 変更後`(url=f"{FRONTEND_URL}/?status=logouted")`
### 学んだこと
### エラー・解決
### 次回やること

## 2026-11-10
### 作業内容
#### テストコード制作終了
- 以下のテストコードを作成
```
test_prepare_questions.py:挑戦数、パスワードチェック

test_get_questions.py:問題取得

test_auth.py:Google OIDC認証

test_login.py:Googleログイン開始処理

test_logout.py:ログアウト・セッション削除

test_login_checker.py:ログイン・認可チェック

test_origin_checker.py:Origin・Refererのチェック
```
#### GitHub actionsのCI導入
- reqirement.txtの用意`python -m pip freeze > requirements.txt`
- 変更箇所、テストコード、.githubのpush
- GitHub Actionsのエラー発生
```
_______________ ERROR collecting tests/test_prepare_questions.py _______________
ImportError while importing test module '/home/runner/work/English_vocab_quiz/English_vocab_quiz/web/vps-web/backend/tests/test_prepare_questions.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
web/vps-web/backend/tests/test_prepare_questions.py:1: in <module>
    import main
E   ModuleNotFoundError: No module named 'main'
```
- テスト実行時にGitHub Actionsがmainを見つけられずにエラーが起きた
- `working-directory: web/vps-web/backend`でテストを実行するディレクトリを指定する
```
run: pytest web/vps-web/backend/tests
working-directory: web/vps-web/backend
```
- 修正後、pytestがworking-directoryからさらにweb/vps-web/backend/testsまで潜って実行をしようとするエラーが起きた
-  run: python -m pytest tests/ -vに変更して、pytestがworking-directoryで実行されるように変更した
```
- name: Run pytest
  working-directory: web/vps-web/backend
  run: python -m pytest tests/ -v
```
- 修正後、再度エラー　`sqlalchemy.exc.ArgumentError:Expected string or URL object, got None`
- main.py内でDB接続などを行う関数を実行するようにしているが、githubの方には.envを導入していないので、main.pyのimport時にDBへのURLなどを読み取れずにエラーが起きた
- runs-on: ubuntu-latestの下に↓を追加
```
env:
  DATABASE_URL: "db_url"
  FRONTEND_URL: "frontend_url"
```
- 再度エラー　`Could not parse SQLAlchemy URL from given URL string`
- URLの形式が正しくないので、SQLAlchemyが解釈できない
- GitHub Actionsの実行中だけ、テスト用PostgreSQLをDockerコンテナで起動する方法を試す
- 詳細は[DevOps-Study-Log/CI-CD/GitHub-Actions]
-  GitHub ActionsでPostgreSQLを起動するサービスコンテナを利用する
-  コンテナ作成、環境変数の設定後pushでCI成功を確認

#### warning対応
```
PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
The CallSpec2 alias will be removed in pytest 10.
Update imports to use CallSpec instead.
```
```
MovedIn20Warning: The ``declarative_base()`` function is now available as sqlalchemy.orm.declarative_base(). (deprecated since: 2.0) (Background on SQLAlchemy 2.0 at: https://sqlalche.me/e/b8d9)
    Base = declarative_base()
```
```
AuthlibDeprecationWarning: The httpx module is deprecated; please use httpx2 instead.
```
```
PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the "fixture" caching scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session"
```

- 上記の４つのwarningがテストで示されているので、それぞれ対応する
- PytestDeprecationWarning:：現在はイベントループのスコープが明示されておらず、将来的にデフォルト値が変わるため、設定をするべきという推奨　`vim pytest.ini`で設定ファイルを開いて`asyncio_default_fixture_loop_scope = function`を追記
- MovedIn20Warning：`declarative_base()`のライブラリを`sqlalchemy.orm`ライブラリの`declarative_base()`を使うようにimportを変更する
- AuthlibDeprecationWarning：authlibが使うhttpクライアントは普通httpx2を使うけど、httpxしか環境になかったのでそちらを使っているから警告が発生している。httpx2を導入する
- https導入後requires.txtにも導入
- PytestRemovedIn10Warning:AnyIO内部で、pytestの非推奨API CallSpec2 を使用していた

```
python -m pip install --upgrade anyio
python -m pip show anyio 
```

- でアップデート後require.txtに追加
- warningが消えていることを確認

#### CSRFテスト
- `origin_checker`が正しく動いているか確認
- pytestで関数自体は動いていることが確認できたので、実際に正常パターンと異常パターンの２種類だけチェックする
- テスト項目↓
- 通常状態で挑戦　ログアウト成功
- `same_site`の確認で使ったログアウトリクエストを送るhtmlを再利用した別originからのリクエスト
- `localhost:9000`からリクエストを送信するように変更
- 結果：{"detail":"不正な経路からのアクセスです"}　と`origin_checker`が動いてログインが維持されている
- ＊`same_site = "lax"`はスキームとホスト名で判別するので、`localhost:9000`は同一サイトと判別される　一方、`origin`はスキーム、ホスト名、ポート番号で判別するので別のオリジンとして拒否できる　また、`refrere`は`origin`にパスやクエリパラメータを加えたものがあるが、関数内で `origin部`として切り分けているのでこちらも同様に判断できると考えられる
### 設計・判断
**origin_checkerの修正**
- origin_checker() の引数から FRONTEND_URL を削除。
- FRONTEND_URL は環境変数から取得したグローバル変数を参照するように変更。
- 修正理由： FastAPIのDepends()がFRONTEND_URLをリクエストのクエリパラメータとして解釈し、422エラーになる可能性があったため。
- テストコードも引数の変更に合わせて修正。

### 学んだこと
### エラー・解決
### 次回やること
- VPSデプロイ

## 2026-11-11
### 作業内容
#### VPSデプロイ前準備
##### 既存システムの確認
##### バックアップ
- バックアップ用ディレクトリを作成
```
mkdir -p ~/backups
chmod 700 ~/backups
```
- `umask 077`で作るこれからバックアップファイル,ディレクトリの権限を設定
- バックアップ
```
sudo -u postgres pg_dump -Fc -d english_quiz > ~/backups/english_quiz_before_deploy.dump
```
- バックアップが成功しているか確認（テーブル一覧など表示で成功）
```
 pg_restore -l ~/backups/english_quiz_before_deploy.dump
```
- 既存システムのディレクトリや設定ファイルをtar,gzでまとめて圧縮して保存
`sudo tar -czf ~/backups/webquiz_app_before_deploy.tar.gz -C / opt/webquiz var/www/webquiz etc/nginx/sites-available/webquiz etc/nginx/sites-enabled/webquiz`
- systemdサービスを保存
`sudo cp /etc/systemd/system/webquiz.service ~/backups/webquiz.service.before_deploy`
- 権限を変更 umaskはsudoで作った時はsudo側のumaskが適用されるので事前設定したようにならない
` sudo chmod 600 ~/backups/webquiz_app_before_deploy.tar.gz ~/backups/webquiz.service.before_deploy`

##### ソースコードの調整
- 本番環境ように設定を変更しやすいように、`http://localhost:5173`を環境変数に統一する
`allow_origins=[FRONTEND_URL],`に変更
#### VPSデプロイ
- git pullで新環境を導入
‐ 本番環境用に設定変更
```
やること
・環境変数設定
・認証用DBテーブルの作成
・リダイレクトURL設定などソースコードの調整
・Google Cloud Console側のリダイレクトURIの設定
・Nginx,HTTPSなど既存サービス設定との連携
```
- 環境変数設定　開発用dir配下の.envを編集して/opt配下の.envにcpする
- 新しくOAuthクライアントを取得して`AUTH_CLIENT_ID=``AUTH_CLIENT_SECRET=`を設定する
- Google Auth Platform のクライアント/クライアント作成でリダイレクトURIに`https://my-webquiz.duckdns.org/api/auth`を設定する
- クライアントID,シークレットを取得してenvに保存
- `python3 -c 'import secrets; print(secrets.token_urlsafe(48))'`でランダムパスワードを生成して、セッション署名キーに登録
- フロントエンドのURLを`FRONTEND_URL=https://my-webquiz.duckdns.org`に設定
---
- 認証用DBの設定
- なければ自動で作られる設定になっているので、DBのモデル設定などを確認
---
- ソースコードの調整
- ` 'redirect_url': 'http://localhost:8000/api/auth',`の削除　login処理の時点で`/api/auth`の関数'auth'にリダイレクトされる設定になっているので、ここをあえて本番用URLに書き換える必要がない　ローカルでも削除
- アカウント切り替え時に旧uidが残る問題、許可取り消し後にログアウトできない問題の解消↓設計・判断
- 非認可別アカウントでの再ログイン時にクイズ挑戦が出来ず、falseに変えた後もログアウトできることを確認
- aud検証の追加　現状の設計ではIDトークンがどのOAuthクライアント向けに発行されたかを判別できず、別のアプリに向けたトークンを受け取ってしまう可能性がある　そのため、宛先が書かれたaudと比較することで判別する仕組みを追加する　↓設計・判断
- pytestでaudが違うIDトークンを送るテストケースを追加してチェック
- pull
---
- Nginxの設定
- proxy_set_headerでホスト名、プロトコルの指定を行う必要がある
```
proxy_set_headerで、クライアントがアクセスしたホスト名と通信プロトコルをFastAPIに伝える。
proxy_set_header Host $host;：ホスト名を転送する。
proxy_set_header X-Forwarded-Proto $scheme;：通信プロトコル（HTTP/HTTPS）を転送する。
```
- FastAPIの`request.url_for("auth")`がリダイレクトURIを生成する際に、この指定が無ければFastAPI上である`127.0.0.1:8000`の`/api/auth`にしてしまう可能性や、`http`のURIを提示してしまう可能性がある
- `/etc/nginx/sites-available/webquiz`の`location /api`内に追加する
- `sudo nginx -t`で設定の構文チェックを行い、`sudo systemctl reload nginx`で反映
- 参考： [Integrating Google Authentication with FastAPI: A Step-by-Step Guide（FutureSmart AI）](https://blog.futuresmart.ai/integrating-google-authentication-with-fastapi-a-step-by-step-guide)
---
**VPSデプロイ**
- `.env`を`/opt`配下にcp,権限を640に変更
- `ls -la`を本番用と開発用dirで実行して確認 更新時刻やサイズが異なるファイルを見つけて変更箇所を絞る
```
main.py	
models.py	
sql_dbmodels.py	
requirements.txt
auth_conf.py	
identify_user.py
.env_example
pytest.ini
test.py
```
- `README,.env,.venv`を含めなければこれらが変更されている
- その内上の６つが本番環境でも使われるファイルなのでこれらをcpする
- 権限を640に変更して確認する
- `requirements.txt`を使用して、`/opt/webquiz/.venv`の既存の仮想環境に、必要なライブラリをインストール・更新
`sudo /opt/webquiz/.venv/bin/python3 -m pip install  -r /opt/webquiz/requirements.txt`
- 更新したソースコードを反映するため、systemdでFastAPIサービスを再起動 `sudo systemctl restart webquiz.service`
- `sudo -u postgres psql -d english_quiz -c '\dt'`でテーブルが追加されてるか確認
- `sudo -u postgres psql -d english_quiz -c '\d webquiz_users'`でテーブル形式を確認
---
**デプロイ後チェック**
- ブラウザから`https://my-webquiz.duckdns.org/api/login`に直接アクセスしてログインできるか確認
- ログイン処理成功
- `sudo -u postgres psql -d english_quiz -c "SELECT * FROM webquiz_users ORDER BY uid;"`でテーブルに追加されているか確認
- `sudo -u postgres psql -d english_quiz -c "UPDATE webquiz_users SET is_allowed = TRUE WHERE uid = 1;"`で利用許可
- URLのリダイレクトとクエリパラメータを確認
---
**フロントエンドのデプロイ**
- 前回と同様に開発側で作って転送する
```
npm ci　で依存ライブラリをインストール
npm run build　でビルド
scpで転送
sudo cp -r dist/* /var/www/webquiz でフロントエンドの適用
```
#### デプロイ後チェック
- `https://my-webquiz.duckdns.org`に接続して確認
- ログイン後、旧バージョンのフロントエンドに変わるエラー発生
- `ctrl+shift+r`で治るが、毎回押さなければ治らない→キャッシュの問題が継続
- Nginxのキャッシュが新しいフロントエンドを認識していない
- SPAのサーバーブロックにキャッシュコントロールを追加して、キャッシュ再利用時に更新確認させるように設定
```
location = /index.html {
    add_header Cache-Control "no-cache, must-revalidate" always;
}
```
- テストしたが同じエラー　ブラウザの開発者画面でdisable cacheを有効にし再読み込み、解除してさらに再読み込みで修正完了→ブラウザ側の古いキャッシュが問題
- 修正後　再度クイズの挑戦・採点・ログアウト・再ログイン再度を確認し、デプロイ完了
### 設計・判断
- **アカウント切り替え時のセッション管理**：許可済みアカウントAから未許可アカウントBに切り替えた際、以前の`uid`がセッションに残り、Aの権限でAPIを利用できてしまう可能性があるため、修正する
- Googleの認証・トークン検証成功後、利用許可を判定する前に`request.session.pop("uid", None)`で元々セッションに保存していた`uid`を削除する。
- 新しいアカウントの認証と利用許可が成功した場合のみ、新しい`uid`を保存する。
- なしだと非認可別アカウントで再ログインした時にクイズを挑戦できるが、設定した後はできなくなったのでテスト成功
- **ログアウト時の権限チェック**：利用許可を取り消されたユーザーは`login_checker`によってログアウトできなくなるため、修正する
- ログアウト処理から`Depends(login_checker)`を削除し、利用許可の状態に関係なくセッションを削除できるようにする。
- falseに変えた後もログインを確認
- **IDトークンのaud検証の追加**
- `aud`は、IDトークンがどのOAuthクライアント向けに発行されたかを示す
- AuthlibによるIDトークンの検証に加え、`aud`が自身の`CLIENT_ID`と一致することを明示的に確認する
- `aud`が異なる場合、他のアプリケーション向けのIDトークンを受け入れないようにHTTP 401を返す。
- subを取得する前にif文を追加
```
if user: #userあれば
        aud = user.get("aud")
        if aud != CLIENT_ID:
            logger.warning("クライアント不一致エラー aud=%s", aud)
            raise HTTPException(
            status_code=401,
            detail="別クライアントへのIDトークンです"
        )
        else:
            sub = user.get('sub')
            if sub:
                user_data = identify_user(sub, db)
```

- **動作確認**
- 正しい`aud`の場合は認証処理を継続、 異なる`aud`の場合はHTTP 401を返すことをpytestで確認する。
- pytestのテストパターン追加 `oauth`のモックの`uinfo`に`aud`の項目を追加してtrueの場合は`"aud": main.CLIENT_ID`にする
- `aud`が無いパターンと違うパターンのモック`bad_aud_token_mock,no_aud_token_mock`を追加して、それらを使う`test_bad_aud_auth,test_no_aud_auth`を作った
- 新しく作ったモックを`reset_session`に追加
- pytest通過を確認してpush
### 学んだこと
### エラー・解決
### 次回やること


## 2026-11-16
### 作業内容
#### ユーザー別単語登録システム追加
##### word_checkerの追加
- uidでDBを検索して単語があるかないかを調べる`word_checker`を追加
- uidのあるなしは依存関係でチェック済
```
def word_checker(uid: int,db :Session): 
    user_words = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid).first()
    if user_words:
        return
    else:
        return "no words"
```
- `prepare_question`に適用
```
from word_checker import word_checker

  uid = request.session.get('uid')
    word_check_result = word_checker(uid, db)
    if word_check_result = "no words":
        RedirectResponse(url=f"{FRONTEND_URL}/?status=no-words")
    else:
        if attempt_count >= 100:
```
##### db変更
- 単語用DBにuidのカラムを追加 idの主キー指定削除
```
class SQLQuestion(Base):

    __tablename__ = "eng_vocabulary_words"

    uid = Column(Integer, index=True)
    id = Column(Integer, index=True)
    word = Column(String)
    meaning = Column(String)
```
- ↑の適用
- 適用する関数に`uid = request.session.get('uid')`を追加
- prepare_questions, get_questions
`uid = request.session.get('uid')`
`get_questions(uid, attempt_count, db)`
`solutions = db.query(sql_dbmodels.SQLQuestion.id, sql_dbmodels.SQLQuestion.meaning).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.id.in_(answer_ids)).all()`
##### word_checkerの変更
- 各関数に別ファイルの関数word_checkerを書きこんで判定する設計だったが、全てに書きこむのが面倒で、依存関係＋HTTPエラーに変更 以下を依存関係に追加
```
def word_exist_checker(request: Request, db: Session = Depends(get_db)):
    uid = request.session.get('uid')
    user_words = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid).first()
    if user_words:
        return
    else:
        return HTTPException(
                status_code=404,
                detail="単語が存在しません"
                )

```
##### db変更 
- check_and_counter
`solutions = db.query(sql_dbmodels.SQLQuestion.id, sql_dbmodels.SQLQuestion.meaning).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.id.in_(answer_ids)).all()`
- replace_questions
`old_data = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.id == new_data.id).first()
        if old_data:`

- add_question
`same_word = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.word == new_question.word).first()`

- delete_question
`delete_items = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.id.in_(delete_ids)).all()`

---
**DBに変更の適用**
- カラム追加、主キーを（uid+id）に変更、各uidごとのid振り分けとDBの構造を変更する必要がある
- 複合主キーの登録　複合主キーは複数のカラムに主キー指定をすると出来る
```
uid = Column(Integer, primary_key=True)
id = Column(Integer, primary_key=True)
```
- `index=True`の削除：主キー設定の時点でindexを作成してくれるので二重で指定する必要がない
- 外部キーの指定　オブジェクト`ForeignKey`の引数に外部テーブルのカラムを登録することで、外部テーブルにない値が登録されないようにできる`ForeignKey("webquiz_users.uid")` 参考：[SQLAlchemy 2.0 Documentation - Defining Foreign Keys](https://docs.sqlalchemy.org/en/20/core/constraints.html#defining-foreign-keys)
- uidごとのidの自動採番　関数側で設定する
- 方法１：uidとidをmodelに追加して`model_dump`を行う
- 方法２：addの時点で指定？できるか不明
- add内では`model_dump`と並列で足りないカラムは指定できる
`db.add(sql_dbmodels.SQLQuestion(**new_question.model_dump(), uid=uid, id=new_data_id))`
- 最新のidを取得して、+1した値を新idとする　for文内で+1を繰り返す
```
            new_data_id = latest_id_row.id + 1
        for new_question in new_questions:
            same_word = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid, sql_dbmodels.SQLQuestion.word == new_question.word).first()

            if same_word:
                error_message.append({
                    "word": same_word.word,
                    "message": "同一単語が存在します"
                })

            else:
                db.add(sql_dbmodels.SQLQuestion(**new_question.model_dump(), uid=uid, id=new_data_id))
                db.commit()
                success_message.append({
                    "word": new_question.word,
                    "message": "単語が追加されました"
                })
                new_data_id = new_data_id + 1
```

- テーブルにカラム変更の適用
- テーブル定義の変更は`ALTER TABLE`でできる
- カラムの追加は`ADD COLUMN`
- デフォルトの自動採番設定の削除は`DROP DEFAULT`
- テーブル制約の追加は`ADD [CONSTRAINT 制約名] 制約内容`
- カラム設定は`ALTER COLUMN uid SET`
- NOT NULLは主キーの場合自動で設定される
- 適用手順
- pgadminでバックアップ
- pgadmin上で`ALTER TABLE eng_vocabulary_words
ADD COLUMN uid INTEGER;`を実行
- nullのuid追加を確認
```
UPDATE eng_vocabulary_words
SET uid = 
WHERE uid IS NULL;
```
- でuidを追加
```
ALTER TABLE eng_vocabulary_words
ADD CONSTRAINT fk_uid
FOREIGN KEY (uid)
REFERENCES webquiz_users(uid);
```
- で外部制約を追加
```
ALTER TABLE eng_vocabulary_words
ALTER COLUMN id DROP DEFAULT;
```
- でIDの自動採番設定の解除
```
SELECT conname, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE conrelid = 'eng_vocabulary_words'::regclass
AND contype = 'p';
```
‐ で主キーの名前を確認し、
```
ALTER TABLE eng_vocabulary_words
DROP CONSTRAINT eng_vocabulary_words_pkey,
ADD PRIMARY KEY (uid, id);
```
- で複合主キーの設定
- テストエラー修正
- `uid = Column(Integer, ForeignKey("webquiz_users.uid"), primary_key=True)`
- ForeignKey("webquiz_users.uid")は位置引数なので、primary_key=Trueより前に書く必要がある
- 関数のテストはpytest
##### origin_checker依存関係の追加
- データ登録システムの公開にあたってorigin_checkerをデータ管理apiの依存関係に関連付けた

##### データ一括取得APIの追加
```
@app.get("/api/data")
def get_all_questions(request: Request, db: Session = Depends(get_db), login_check_result = Depends(login_checker)):
    uid = request.session.get('uid')
    questions = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid).all()
    if questions is None:
        return "まだデータが登録されていません"
    else:
        return questions
```
- `.all()`はデータがないと空リスト[]を返すので、`if questions is None:`では動かない
- データのあるなしでの判断が必要
- `if not questions:`
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-11-17
### 作業内容
#### pytest変更
‐ コードの変更箇所
```
・word_exist_checker追加と依存関係
・各関数にuid取得追加
・DB変更
・uidフィルター
・add_questionの変更
```
---
- **test_word_exist_checker**
- モック　セッション、db
- HTTPエラーの例外処理は`pytest.raises`
- first()の返り値はRow→
```
from collections import namedtuple
Row = namedtuple("Row", ["id", "word", "meaning", "uid"])
```
```
import main
from unittest.mock import MagicMock
from fastapi import HTTPException
import pytest
from collections import namedtuple

Row = namedtuple("Row", ["id", "word", "meaning", "uid"])

request_mock = MagicMock()
request_mock.session = {"uid": 10}

db_mock = MagicMock()
db_mock.query.return_value.filter.return_value.first.return_value = Row(1,"cat","ねこ",10)

db_no_words_mock = MagicMock()
db_no_words_mock.query.return_value.filter.return_value.first.return_value = None

def test_word_exist_checker():
    result = main.word_exist_checker(request_mock, db_mock)
    assert result is None

def test_no_word_exist_checker():
    with pytest.raises(HTTPException) as e:
        main.word_exist_checker(request_mock, db_no_words_mock)
    assert (e.value.status_code, e.value.detail) == (
                404,
                "単語が存在しません"
            )

```
---
**test_prepare_question**
- requestのモック追加
```
request_mock = MagicMock()
request_mock.session = {"uid": 10}
```
- word_exist_checkerのモック追加
```
def word_exist_checker_mock():
    return
```
- 引数追加と`monkeypatch`で適用
- `get_questions_mock`の引数にuid追加
---
**test_get_questions**
- dbのモックに`filter`追加
`mock.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value =`
‐ 引数にuidの追加
---
**test_check_and_counter**
- 新規作成
```
import main
from unittest.mock import MagicMock
from collections import namedtuple

Row = namedtuple("Row", ["id", "meaning"])  DBクエリ結果用

request_mock = MagicMock()
request_mock.session = {"uid": 10}

db_all_true_mock = MagicMock()　DBクエリモック
db_all_true_mock.query.return_value.filter.return_value.all.return_value = [
    Row(1,"猫"),
    Row(2,"犬")
]

def login_checker_mock():
    return 

def word_exist_checker_mock():
    return


def test_check_and_counter_all_true(monkeypatch):　
    monkeypatch.setattr(
        main,'login_checker',login_checker_mock
    )
    monkeypatch.setattr(
        main,'word_exist_checker',word_exist_checker_mock
    )
    answers = [
    main.Answer(id=1, meaning="猫"),
    main.Answer(id=2, meaning="犬")
    ]　解答例

    result = main.check_and_counter(request_mock, answers, db_all_true_mock)
    assert result == {
        "results": [
            {"result": "〇"},
            {"result": "〇"}
        ],
        "attempt": 2,
        "score": 2,
        "percentage": 100,
        "message": "天才",
    }
```
- モック関数を追加したが、必要ないことが分かったので削除
- モック関数はDBなどの外部と接続するものを実際に接続せずに実行するために置き換えたいときや、途中の関数を置き換えることで処理から切り分けて別々でテストしたい時に使う　関数内に出てくる別の関数は、main内にimportして、そのmainをテストファイルにimportしていたら使えるのでモックに置き換える必要はない
- login_checkerやword_exist_checkerのモック関数とパッチも必要ないことが分かったので削除
- 理由：FastAPIのDepends()は、FastAPIがリクエストを処理するときに実行される仕組みで、pytest実行時には呼び出されないから
- main.pyの関数をpytestから直接呼び出していて、関数内から直接呼ばれていない時は、Dependsの関数はモックにする必要がない
- ほかの関数も↑の削除　`logout,prepare_questions`
- 半分間違いverも追加して完成
```
import main
from unittest.mock import MagicMock
from collections import namedtuple

Row = namedtuple("Row", ["id", "meaning"])

request_mock = MagicMock()
request_mock.session = {"uid": 10}

db_all_true_mock = MagicMock()
db_all_true_mock.query.return_value.filter.return_value.all.return_value = [
    Row(1,"猫"),
    Row(2,"犬")
]

def test_check_and_counter_all_true():

    answers = [
    main.Answer(id=1, meaning="猫"),
    main.Answer(id=2, meaning="犬")
    ]

    result = main.check_and_counter(request_mock, answers, db_all_true_mock)
    assert result == {
        "results": [
            {"result": "〇"},
            {"result": "〇"}
        ],
        "attempt": 2,
        "score": 2,
        "percentage": 100,
        "message": "天才",
    }

def test_check_and_counter_half_true():
    
    answers = [
    main.Answer(id=1, meaning="猫"),
    main.Answer(id=2, meaning="オオカミ")
    ]

    result = main.check_and_counter(request_mock, answers, db_all_true_mock)
    assert result == {
        "results": [
            {"result": "〇"},
            {
                "result": "✕",
                "answer": "犬"
            }
        ],
        "attempt": 2,
        "score": 1,
        "percentage": 50,
        "message": "一番おもんない",
    }
```
---
**test_add_question**
- db用モック４パターン
```
db_all_true_mock = MagicMock()
db_all_true_mock.query.return_value.filter.return_value.order_by.return_value.first.return_value = Latest_id_Row(3)
db_all_true_mock.query.return_value.filter.return_value.first.return_value = None
db_all_true_mock.add.return_value = None
db_all_true_mock.return_value = None

db_same_word_mock = MagicMock()
db_same_word_mock.query.return_value.filter.return_value.order_by.return_value.first.return_value = Latest_id_Row(3)
db_same_word_mock.query.return_value.filter.return_value.first.return_value = Same_data_Row(1, "cat", "猫", 10)
db_same_word_mock.add.return_value = None
db_same_word_mock.return_value = None

db_no_words_mock = MagicMock()
db_no_words_mock.query.return_value.filter.return_value.order_by.return_value.first.return_value = None
db_no_words_mock.query.return_value.filter.return_value.first.return_value = Same_data_Row(1, "cat", "猫", 10)
db_no_words_mock.add.return_value = None
db_no_words_mock.return_value = None

db_all_none_mock = MagicMock()
db_all_none_mock.query.return_value.filter.return_value.order_by.return_value.first.return_value = None
db_all_none_mock.query.return_value.filter.return_value.first.return_value = None
db_all_none_mock.add.return_value = None
db_all_none_mock.return_value = None
```
- `latest_id`が3,`same_word`がNoneの時
```
def test_add_question_all_true():
    new_questions = [
        main.NewQuestion(word="cat", meaning="猫"),
        main.NewQuestion(word="dog", meaning="犬"),
        main.NewQuestion(word="bird", meaning="鳥"),
        main.NewQuestion(word="cow", meaning="牛")
    ]
    result = main.add_question(request_mock, new_questions,db_all_true_mock)
    assert result == (
    [
        {"id": 4, "word": "cat", "message": "単語が追加されました"},
        {"id": 5, "word": "dog", "message": "単語が追加されました"},
        {"id": 6, "word": "bird", "message": "単語が追加されました"},
        {"id": 7, "word": "cow", "message": "単語が追加されました"},
    ],
    []
    )

```
### 設計・判断
‐ word_exist_checkerの修正 HTTPエラーの部分がraiseじゃなくreturnになっていた
```
    else:
        raise HTTPException(
                status_code=404,
                detail="単語が存在しません"
                )
```
- パスワード認証の削除
- コード修正
- 認証系コードの削除
```
[main]
def check_password
def authorize_data_change
from fastapi.security import APIKeyHeader
from pass_auth import password_auth
from data_change_auth import dcpassword_auth
```
```
[.env]
PASSWORD=
API_PASSWORD=
```
- 依存関係削除
- 認証用条件分岐削除
- `data_change_auth.py``pass_auth.py`の削除
- `header_scheme = APIKeyHeader()`の削除
- テストコード該当モック、条件分岐削除
### 学んだこと
### エラー・解決
### 次回やること

## 2026-11-18
### 作業内容
#### pytest変更続き
**test_add_question**
- 同一単語検索のクエリのモックをそのまま置き換えていて、for文で毎回同一単語があるようになるエラー発生
```
 [
            {
  -             'id': 4,
  -             'word': 'dog',
  ?                      ^^^
  +             'word': 'cat',
  ?                      ^^^
  -             'message': '単語が追加されました',
  ?                            ^^^^ ^^
  +             'message': '同一単語が存在します',
  ?                         ++   ^^^ ^
            },
            {
  -             'id': 5,
  -             'word': 'bird',
  ?                      ^^^^
  +             'word': 'cat',
  ?                      ^^^
  -             'message': '単語が追加されました',
  ?                            ^^^^ ^^
  +             'message': '同一単語が存在します',
  ?                         ++   ^^^ ^
            },
            {
  -             'id': 6,
  -             'word': 'cow',
  ?                       ^^
  +             'word': 'cat',
  ?                       ^^
  -             'message': '単語が追加されました',
  ?                            ^^^^ ^^
  +             'message': '同一単語が存在します',
  ?                         ++   ^^^ ^
            },
  -     ],
  -     [
            {
                'word': 'cat',
                'message': '同一単語が存在します',
            },
        ],
```
- `side_effect`でfor文ごとの返り値を与える
```
db_same_word_mock.query.return_value.filter.return_value.first.side_effect = [
    Same_data_Row(1, "cat", "猫", 10),
    None,
    None,
    None
]
```
- 同様に４パターン分作る
- db_no_words_mock はDBに単語が無いのに重複エラーを返す矛盾した仕組みなので削除し、全権重複に変更
```
db_all_same_mock = MagicMock()
db_all_same_mock.query.return_value.filter.return_value.order_by.return_value.first.return_value = Latest_id_Row(4)
db_all_same_mock.query.return_value.filter.return_value.first.side_effect = [
    Same_data_Row(1, "cat", "猫", 10),
    Same_data_Row(2, "dog", "犬", 10),
    Same_data_Row(3, "bird", "鳥", 10),
    Same_data_Row(4, "cow", "牛", 10),
]
db_all_same_mock.add.return_value = None
db_all_same_mock.return_value = None
```
- db.commit()のモックにcommitと書くのを忘れていたので追加
---
**get_all_questions**
- ↑で使ったRowを流用
```
import main
from unittest.mock import MagicMock
from collections import namedtuple

Row = namedtuple("Row", ["id", "word", "meaning", "uid"])

request_mock = MagicMock()
request_mock.session = {"uid": 10}

db_mock = MagicMock()
db_mock.query.return_value.filter.return_value.all.return_value = [
    Row(1, "cat", "猫", 10),
    Row(2, "dog", "犬", 10),
    Row(3, "bird", "鳥", 10),
    Row(4, "cow", "牛", 10),
]

db_no_mock = MagicMock()
db_no_mock.query.return_value.filter.return_value.all.return_value = []

def test_get_all_questions():
    result = main.get_all_questions(request_mock, db_mock)
    assert result == [
    Row(1, "cat", "猫", 10),
    Row(2, "dog", "犬", 10),
    Row(3, "bird", "鳥", 10),
    Row(4, "cow", "牛", 10),
]

def test_get_no_questions():
    result = main.get_all_questions(request_mock, db_no_mock)
    assert result == "まだデータが登録されていません"
```
---
**replace_questions**
‐ 返り値が成功メッセージだけでテスト成功の判別がしにくいのと、変更完了をわかりやすくするためにreplace_questionsの返り値にidと単語を追加
```
import main
from unittest.mock import MagicMock
from collections import namedtuple

request_mock = MagicMock()
request_mock.session = {"uid": 10}

Row = namedtuple("Row", ["id", "word", "meaning", "uid"])

db_mock = MagicMock()
db_mock.query.return_value.filter.return_value.first.return_value = Row(1, "cat", "猫", 10)

db_no_mock = MagicMock()
db_no_mock.query.return_value.filter.return_value.first.return_value = None

def test_replace_questions():
    new_data = main.Question(id=1, word="duck", meaning="アヒル")
    result = main.replace_questions(request_mock, new_data, db_mock)
    assert result == ("テーブルがアップデートされました", 1, "duck")
```
- `namedtuple`の中身が変更できないことによるエラー発生
- `SimpleNamespace`を代わりに使う　→Rowの代わりとして扱えるオブジェクトで書き換え可能
```
from types import SimpleNamespace

db_mock.query.return_value.filter.return_value.first.return_value = SimpleNamespace(
        id=1,
        word="cat",
        meaning="猫",
        uid=10
    )

```
---
**delete_question**
- データ削除の時、id検索で見つからなかった時の２パターンチェック
```
import main
from unittest.mock import MagicMock
from types import SimpleNamespace

request_mock = MagicMock()
request_mock.session = {"uid": 10}

db_mock = MagicMock()
db_mock.query.return_value.filter.return_value.all.return_value = [
    SimpleNamespace(id=1, word="cat", meaning="猫", uid=10),
    SimpleNamespace(id=2, word="dog", meaning="犬", uid=10),
    SimpleNamespace(id=3, word="bird", meaning="鳥", uid=10),
    SimpleNamespace(id=4, word="cow", meaning="牛", uid=10)
]
db_mock.commit.return_value = None

db_no_mock = MagicMock()
db_no_mock.query.return_value.filter.return_value.all.return_value = []

def test_delete_question():
    delete_ids = [
        1,
        2,
        3,
        4,
    ]
    result = main.delete_question(request_mock, delete_ids, db_mock)
    assert result == ("以下の問題が削除されました",[
        "cat",
        "dog",
        "bird",
        "cow"
    ])

def test_delete_no_question():
    delete_ids = [
    1,
    2,
    3,
    4,
]
    result = main.delete_question(request_mock, delete_ids, db_no_mock)
    assert result == "データが削除されませんでした"
```
---
- pytest完成　push
- CI時にGitHub上でDBコンテナを作る際にエラー発生
- `init_db`がDB接続時にテーブルが無ければ、リストにある数個のpydanticモデルのデータを登録する仕組みが残っているが、そのデータ型にuidが登録されておらずuidの`NotNull`と矛盾した
```
sqlalchemy.exc.IntegrityError
psycopg2.errors.NotNullViolation

null value in column "uid" of relation
"eng_vocabulary_words" violates not-null constraint
```
- `init_db`を見直し（詳細↓設計・判断）
- `init_db`、初期データ用リストの削除
- 再度Push CI成功
### 設計・判断
- `add_questions`で単語が無いとき、idが０から始まるようになっていたので、１から始まるように修正
```
if latest_id_row is None:
    new_data_id = 1
```
- `replace_questions`の返り値を文字列だけじゃなく、変更後データのid,wordも表示されるように変更
```
   if old_data:
        old_data.word = new_data.word
        old_data.meaning = new_data.meaning
        db.commit()
        return "テーブルがアップデートされました", old_data.id, old_data.word
```
- `init_db`の見直し
- FastAPI学習時の名残で、リストから初期データをDBに登録する`init_db`を残していたが、`add_questions`の制作やCIのエラーがあり削除する
- 同時に初期データ用リストも削除する
### 学んだこと
### エラー・解決
### 次回やること
‐ CD導入


## 2026-11-19
### 作業内容
#### CD導入
- [詳細](https://github.com/binara-study/DevOps-Study-Log/blob/236b64e16382b63a8971abbe94cdf8812cfdc3a8/CI-CD/GitHub-Actions/GitHub-Actions.md)
- SSH設定
- ワークフローのYAMLファイル設定
- バックエンドのデプロイ、フロントエンドのビルド＋デプロイを実装
#### フロントエンド変更
- codexに変更箇所を伝えてフロントエンドを調整させる
- 変更箇所
```
ユーザー別単語登録システム追加
DB構造変更　（uid追加）
単語登録チェック追加
DB構造変更に伴う他コードの調整（uidフィルター、単語登録チェックなど）
get_allquestions追加
テストコード変更
```
- フロントエンドに追加したい機能
```
coming soonの単語追加の解放(/data)
単語追加を問題管理ボタンに変更
問題管理を押すと全件取得
全件取得後　管理画面に表示、管理画面内にデータの追加、削除、変更ボタン
データの追加、削除は右上にずっと出るように　形は角丸四角　色は追加が淡い黄緑、削除が淡い赤　
↑のメソッドの成功、エラーメッセージ
一部、パラメータでエラーメッセージの変更
ワードチェッカー失敗時のメッセージ表示
左上に家マーク「ホームへ」　でホームに戻れるようにする
キャンセルは全部１つ前の画面に戻る
問題変更後に一覧取得を再実行して管理画面に戻る
失敗時は現在の入力画面にとどまり、エラー内容を表示
```
- 各関数ごとの詳細
- **word_exist_checker**
- エラー時の"単語が存在しません"メッセージ表示
- **get_all_questions**
- メニューの問題管理を押すと一括取得して問題管理画面に単語一覧が表示される
- なければ空リストが返って、Reactで判断して"まだデータが登録されていません"メッセージ表示
- id,uidはバックエンド用で表示しない
- **replace_questions**
- 単語データを一覧表示後、各単語の横に変更ボタンを置いて、押したら置き換える単語と意味を訊く idは`get_all_questions`で取得後に保持しておいて送信時に単語と意味と一緒に送る
- idはユーザーが直接触らない設計にしているが、curlなどで直接送られた時にエラーが起きないようにif分岐は残す　エラーメッセージは直接リクエストされた時用
- **add_question**
- 単語データを一覧表示後、右上に追加ボタンを置いてそれを押せば単語と意味を聞く
- ECのカートみたいに追加して送信する方法と、コンマ、改行区切りの単語と意味の一覧を一度で送信する方法の２つを選べるようにする
- 片方の送信は片方だけに干渉して、カートに追加した後に一度送信を選んでも衝突しないようにする
- 右上に「単語の追加」ボタンを置いて、そこを押すと吹き出しみたいに中央に「１つずつカートに入力して追加」と「一括で入力して追加」の選択肢が出されてそれぞれの画面に移行　左下に「キャンセル」　右下に「追加リクエスト」を置いてずっと表示させて送信できるようにする　色は追加が管理画面の追加と同じ色　キャンセルはその色が外枠の白
- 一括入力は四角の入力場所の上に
- 一部成功一部失敗の場合はそれぞれの結果を分けて表示
```
cat,猫
dog,犬
```
のように半角英単語　,　意味を１単語ずつ改行で区切って入力してくださいという注意書きを置く
- ひとつずつの場合は、角丸四角の入れ物に左が英単語　右が意味みたいに薄く表示させて書いた後に　意味の下あたり右側に「カートに追加」ボタン(管理画面の追加と同じ色)を置く
- 右下に「カートへ」左下に「キャンセル」をカートへが管理画面の追加と同じ色　キャンセルはその色が外枠の白　で置いて、カートへを押すと追加予定が表示されて同じく追加とキャンセル　キャンセルはそれぞれ１つ前の画面に戻る

- **delete_question**
- 「単語の削除」ボタンを追加して、押したらチェックボックスが出てきて選択→「確認画面へ」のボタン（確認画面内で削除のキャンセルが出来るように）→削除ボタンで削除ＡＰＩへ送信
- 「確認画面へ」は右下にずっと表示されるようにして、その左隣には選択数
- 右上の「単語の削除」ボタンがあった場所にキャンセルを色枠中白で
- 削除画面では「削除予定リスト」と上にタイトルを置いて右下に単語の削除、左下にキャンセルがずっと表示されるようにする 色は追加が管理画面の削除と同じ色　キャンセルはその色が外枠の白
---
‐ まとめてCodexへ命令
- `add_question`に`word_exist_checker`が依存関係として置かれている矛盾が露見→削除
  
### 設計・判断
**データ管理画面の設計**
- メニューの問題管理を押すと問題一覧が表示されて、その問題の置き換え、削除、追加が出来るようにする
- 問題が無いときもエラーではなく、空の管理画面が表示されるように`get_all_questions`の返り値を`questions`に統一
```
@app.get("/api/data")
def get_all_questions(request: Request, db: Session = Depends(get_db), login_check_result = Depends(login_checker)):
    uid = request.session.get('uid')
    questions = db.query(sql_dbmodels.SQLQuestion).filter(sql_dbmodels.SQLQuestion.uid == uid).all()
    return questions
```
- pytestも変更
```
def test_get_no_questions():
    result = main.get_all_questions(request_mock, db_no_mock)
    assert result == []
```
- 問題変更後に`get_all_questions`を再起動するようにリダイレクト？が必要
- `RedirectResponse`よりも、返り値を受け取った時にReact側で`get_all_questions`を再呼び出しする設計の方が良い
- 理由：API間のデータの受け渡しがないのでFastAPIで画面の管理をする必要がないから
- `replace_questions`のif分岐は残す　理由：idはユーザーが直接触らない設計にしているが、curlなどで直接送られた時にエラーが起きないようにするため
---
**add_questionのword_exist_checkerの削除**
- `add_question`にも`word_exist_checker`を依存関係に追加してしまっていたため、単語が０の時に起動できない状態になっていた
- 必要ないので削除

### 学んだこと
### エラー・解決
### 次回やること
- フロントエンド導入後のテスト→CD


## 2026-11-20
### 作業内容
#### CD前チェック
- フロントエンドをテストして調整
- パスワード認証を変更したのでフロントエンドのパス認証関連の部分を削除
- バックエンドコードによるID割り当て方式における脆弱性への対応
- IDが再利用されることによるデータの誤操作リスクへの対応
- 最新の単語（最大ID）を削除後、新たに単語を追加すると、削除したIDが再利用される
- 古い画面から変更・削除リクエストを送信すると、新しく登録した別の単語が操作される可能性がある
- PostgreSQLのシーケンスを利用してIDを採番し、削除済みIDを再利用しないようにする
- 問題管理の設計でユーザーがIDの指定をしなくてもよくなったので、IDをそれぞれ１から始めさせる必要がなくなったから
- `add_question`の以下のコードの削除
```
latest_id_row = db.query(sql_dbmodels.SQLQuestion.id).filter(sql_dbmodels.SQLQuestion.uid == uid).order_by(sql_dbmodels.SQLQuestion.id.desc()).first()
    if latest_id_row is None:
        new_data_id = 1
    else:
        new_data_id = latest_id_row.id +

     new_data_id = new_data_id + 1
```
- 自動採番の再登録
- `autoincrement=True`をSQLQuestionモデルのidに追加
```
ALTER TABLE eng_vocabulary_words
ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY;
```
‐ でidカラムにデフォルトで自動採番を追加
```
SELECT setval(
    pg_get_serial_sequence('eng_vocabulary_words', 'id'),
    COALESCE((SELECT MAX(id) FROM eng_vocabulary_words), 0) + 1,
    false
);
```
- で自動採番の初期値を設定
- エラー発生（この時点で別の自動採番シーケンスを作っていた）
- 詳細は↓エラー・解決
- 使用しているシーケンスの初期値を変更し、成功
```
ALTER TABLE eng_vocabulary_words
ALTER COLUMN id RESTART WITH 61;
```
--- 
- シーケンス追加に伴うpytestの変更　id振り分けやassertのidを削除
```
import main
from unittest.mock import MagicMock
from collections import namedtuple

Same_data_Row = namedtuple("Row", ["id", "word", "meaning", "uid"])
request_mock = MagicMock()
request_mock.session = {"uid": 10}



db_all_true_mock = MagicMock()
db_all_true_mock.query.return_value.filter.return_value.first.return_value = None
db_all_true_mock.add.return_value = None
db_all_true_mock.commit.return_value = None

db_same_word_mock = MagicMock()
db_same_word_mock.query.return_value.filter.return_value.first.side_effect = [
    Same_data_Row(1, "cat", "猫", 10),
    None,
    None,
    None
]
db_same_word_mock.add.return_value = None
db_same_word_mock.commit.return_value = None

db_all_same_mock = MagicMock()
db_all_same_mock.query.return_value.filter.return_value.first.side_effect = [
    Same_data_Row(1, "cat", "猫", 10),
    Same_data_Row(2, "dog", "犬", 10),
    Same_data_Row(3, "bird", "鳥", 10),
    Same_data_Row(4, "cow", "牛", 10),
]
db_all_same_mock.add.return_value = None
db_all_same_mock.commit.return_value = None


def test_add_question_all_true():
    new_questions = [
        main.NewQuestion(word="cat", meaning="猫"),
        main.NewQuestion(word="dog", meaning="犬"),
        main.NewQuestion(word="bird", meaning="鳥"),
        main.NewQuestion(word="cow", meaning="牛")
    ]
    result = main.add_question(request_mock, new_questions,db_all_true_mock)
    assert result == (
    [
        {"word": "cat", "message": "単語が追加されました"},
        {"word": "dog", "message": "単語が追加されました"},
        {"word": "bird", "message": "単語が追加されました"},
        {"word": "cow", "message": "単語が追加されました"},
    ],
    []
    )

def test_add_question_same_word():
    new_questions = [
        main.NewQuestion(word="cat", meaning="猫"),
        main.NewQuestion(word="dog", meaning="犬"),
        main.NewQuestion(word="bird", meaning="鳥"),
        main.NewQuestion(word="cow", meaning="牛")
    ]
    result = main.add_question(request_mock, new_questions,db_same_word_mock)
    assert result == (
    [
        {"word": "dog", "message": "単語が追加されました"},
        {"word": "bird", "message": "単語が追加されました"},
        {"word": "cow", "message": "単語が追加されました"},
    ],
    [
        {"word": "cat", "message": "同一単語が存在します"}
    ]
    )

def test_add_question_all_same():
    new_questions = [
        main.NewQuestion(word="cat", meaning="猫"),
        main.NewQuestion(word="dog", meaning="犬"),
        main.NewQuestion(word="bird", meaning="鳥"),
        main.NewQuestion(word="cow", meaning="牛")
    ]
    result = main.add_question(request_mock, new_questions,db_all_same_mock)
    assert result == (
    [],
    [
        {"word": "cat", "message": "同一単語が存在します"},
        {"word": "dog", "message": "同一単語が存在します"},
        {"word": "bird", "message": "同一単語が存在します"},
        {"word": "cow", "message": "同一単語が存在します"},
    ]
    )
```
---
- VPS内DBの変更
- バックアップ後　同じ方法でテーブル設定を変更
- 自動採番だけ残す設計に
```
ALTER TABLE eng_vocabulary_words
ADD COLUMN uid INTEGER;

UPDATE eng_vocabulary_words
SET uid = 1
WHERE uid IS NULL;

ALTER TABLE eng_vocabulary_words
ALTER COLUMN uid SET NOT NULL;

ALTER TABLE eng_vocabulary_words
ADD CONSTRAINT fk_uid
FOREIGN KEY (uid)
REFERENCES webquiz_users(uid);

ALTER TABLE eng_vocabulary_words
DROP CONSTRAINT eng_vocabulary_words_pkey;

ALTER TABLE eng_vocabulary_words
ADD CONSTRAINT eng_vocabulary_words_pkey
PRIMARY KEY (uid, id);
```
#### デプロイ
- CI/CD連携　[詳細](https://github.com/binara-study/DevOps-Study-Log/blob/236b64e16382b63a8971abbe94cdf8812cfdc3a8/CI-CD/GitHub-Actions/GitHub-Actions.md)
- `deploy.yml`にテストの実行結果を基にデプロイを実行するかの判断をさせるように`workflow_runトリガー`による連鎖を追加
- 追加後`deploy.yml`だけをpushしてdry runをテスト
- /opt/webquizへのrsyncで権限が無いためエラー
---
- **rsync権限問題の対策**
- rsyncは送信者側と受信側で実行されていて、送信側でsudoを指定しても、それはVPS側の権限じゃない　    VPS側でsudoの権限を変える必要があるが、そうすると受信側のユーザーが`sudo rsync`を無制限でパスワードなしで実行できるようになる
- 受取用のファイル？を用意して一旦送った後、SSH接続してVPS内でsudo権限を使ったrsyncを行う設計にする　（ここで依存ジョブ使うかも？）←ジョブ内のstepは自動で上から順番に実行してくれるので必要無い
- visudoで特定のrsyncだけノーパスを許可する
- VPS上で転送先のディレクトリを作成する`/deploy-staging/backend/`
- 最初の転送先を変更` ${{ secrets.VPS_USER }}@${{ secrets.VPS_HOST }}:/home/murabito/deploy-staging/backend/`＊名前も変更`name: Deploy backend to staging`
- SSH接続して`sudo -n`で転送先から本番環境に`rsync`するstepの追加
```
- name: Deploy backend to Production #本番環境/opt/webquizへのデプロイ
        run: |
          ssh ${{ secrets.VPS_USER }}@${{ secrets.VPS_HOST }} \
            "sudo -n rsync -avzn /home/murabito/deploy-staging/backend/ /opt/webquiz/"
```
- ファイルの権限が受け継がれるので受け継がれないように指定を追加＋長いから改行区切りにした
```
          "sudo -n rsync -avzn \
            --chown=root:webquiz \
            /home/murabito/deploy-staging/backend/ \
            /opt/webquiz/"
```
- `--delete`をdry-run後に追加するので、削除されないように転送しないファイルを除外するように設定
```
          ssh ${{ secrets.VPS_USER }}@${{ secrets.VPS_HOST }} \
            "sudo -n rsync -avzn \
            --exclude='.env' \
            --exclude='.venv/' \
            --exclude='__pycache__/' \
            --exclude='venv.sh' \
            --chown=root:webquiz \
            /home/murabito/deploy-staging/backend/ \
            /opt/webquiz/"
```
- 一回目の転送は本番に影響がないので-nを消す
- `sudo visudo -f /etc/sudoers.d/webquiz-deploy`でサービス再起動用に作ったsudoersファイルに `murabito ALL=(root) NOPASSWD: /usr/bin/rsync -avzn  --exclude=.env --exclude=.venv/ --exclude=__pycache__/ --exclude=venv.sh --chown=root\:webquiz /home/murabito/deploy-staging/backend/ /opt/webquiz/`を追加
- ドライランで成功を確認
- サービスを停止して中断
### 設計・判断
### 学んだこと
### エラー・解決
- 自動採番シーケンス追加エラー
- ９月にも同じエラーが発生した　前回はテーブルを作り直したが今回は修正することにした
- LLMに質問したところ最初はFastAPIが接続しているDBとpgadminが扱っているDBが違う可能性を延々と指摘された
- 変更前まで出来ていたことを踏まえ、シーケンス側にしか問題があるとは思えないことを指摘し、解決に進んだ
- 原因： IDENTITY追加時に新しいシーケンスが作成され、既存のIDと重複した。
- 特定方法
```
SELECT
    schemaname,
    sequencename,
    last_value
FROM pg_sequences
WHERE sequencename LIKE 'eng_vocabulary_words_id_seq%';
```
で２つ以上シーケンスが無いか確認
- エラー： duplicate key value violates unique constraint
- 修正： 実際に使用するシーケンスの開始値を変更した
```
ALTER TABLE eng_vocabulary_words
ALTER COLUMN id RESTART WITH 61;
```
### 次回やること

## 2026-11-22
### 作業内容
#### 本番環境へCD実行
- ドライランを解除
- NOPASSWD設定をした`Deploy backend to Production`のコードのドライランも解除
- `requirements.txt`のインストールも必要と気づいた
- CDのワークフローに追加
```
      - name: Install Python Dependencies
        run: |
          ssh ${{ secrets.VPS_USER }}@${{ secrets.VPS_HOST }} \
            "sudo -n /opt/webquiz/.venv/bin/python3 -m pip install -r /opt/webquiz/requirements.txt"
```
- `pip install`では、パッケージのビルドなどでPythonコードが実行されることがあり、`requirements.txt`に絞っていたとしてもNOPASSWDを与えるのは危険
- LLMは仮想環境の所有者をクイズアプリの実行ユーザーの`webquiz`に変更することを提案　←　FastAPIが奪われた時に.venvを書き換えられるのは危険だと指摘
- デプロイ専用ユーザ―`deploy`を作成して実行させる方針に変更
##### デプロイ専用ユーザー登録と適用
- ユーザー追加→.venv権限変更 `755 deploy deploy`→/opt/webquizにアクセスできるように権限の変更→`sudo -u deploy`をstepに登録→`sudo -u deploy`にNOPASS権限追加
- ユーザーの追加`sudo useradd -M -s -user/sbin/nologin "d
eploy"`
- .venv権限変更`sudo chown deploy:deploy /opt/webquiz/.venv`
- webquizグループに追加して/opt/webquizにアクセス許可`sudo usermod -aG webquiz deploy`
- `sudo -u`に変更して、Install Python Dependenciesの実行ユーザーをdeployに変更`"sudo -n -u deploy /opt/webquiz/.venv/bin/python3 -m pip install -r /opt/webquiz/requirements.txt"`
- `murabito ALL=(deploy) NOPASSWD: /opt/webquiz/.venv/bin/python3 -m pip install -r /opt/webquiz/requirements.txt`を`/sudoers.d/webquiz-deploy`に登録してNOPASSでdeployユーザーの権限で`pip install`できるように設定

#### CD実行
- DB以外のバックアップを取得（シェルスクリプト）
```
#!/bin/bash
set -e                                                                          sudo tar -czf ~/backups/webquiz_backend_backup.tar.gz -C /opt webquiz

sudo tar -czf ~/backups/webquiz_frontend_backup.tar.gz -C /var/www webquiz

sudo cp "$(systemctl show -p FragmentPath --value webquiz.service)" ~/backups/webquiz.service.backup

sudo chmod 600 ~/backups/*.tar.gz ~/backups/webquiz.service.
backup

echo "バックアップ完了"
```
- Push実行
- ＊`in-active`状態は`restart`でも起動可能
- （`git rm --cached web/vps-web/frontend/tsconfig.app.tsbuildinfo`,`echo "*.tsbuildinfo" >> .gitignore`を実行してTypeScriptのビルド時のキャッシュファイルをpushしないように設定）
- CI,CD完了を確認

#### CI/CD確認
‐ アプリを一時停止中なのでCI失敗時にCDの実行が止まるかを中断時ついでに確認する
- ダミー用テストファイルを作成
```
def test_dummy():
    assert False
```
- pytest実行で失敗を確認
- push
- CIがFailed、CDがSkippedになっていることを確認
- deily-devlogを保存して作業中断
### 設計・判断
#### UI見直し
- 実際に体験してUIを最適化した
- 削除画面と追加画面の配置の統一「キャンセル」の位置を追加画面と同じが所に揃え、「問題一覧へ」を両方のリクエスト画面に追加した
#### client_kwargs設定の変更
- テスト時にOIDCが実行できているか毎回確認するために`client_kwargs`設定に`'prompt': 'select_account'`を追加して、毎回アカウント選択を行う設定にしていた　アプリがある程度完成してきたのでこの設定を解除した
### 学んだこと
### エラー・解決
#### フロントエンドの不具合修正
- １．問題追加時に成功していても「追加処理結果を確認できない」というエラーが表示される
- ２．問題追加画面に、元の画面へ戻るボタンがあらず、キャンセルボタンで戻ってもget_all_questionが再実行されないので新規追加単語が表示されない
- 原因（１）：フロントエンドとバックエンドのレスポンス形式の不一致
- フロントエンドを作らせた後にDB設計変更を行い、idのカラムに自動採番を追加した。それに応じて`add_question`の単語追加時の返り値からidを無くした。その結果、成功時のレスポンスがフロントエンド側の条件を満たさず、エラーメッセージが表示された。
- codexに修正を依頼
- 追加成功時、一部追加成功後に問題管理画面に戻った時に問題一覧への新規項目の反映
- 追加リクエスト、削除リクエスト画面に問題管理画面に一度で戻るボタンの追加
- ↑２つを確認]
 
#### Google OIDC認証時のフィッシング警告
- Googleログインでアカウント選択後、Chromeに「危険なサイト」と表示された
- 警告内容：Google Safe Browsingによってフィッシングが検出された
- 警告が発生したURL：`/api/auth`
- ＊トップページでは警告は発生しなかった
- 発生時の状況
- Authlibの`client_kwargs`から`prompt="select_account"`を削除した
- その後、Googleアカウント選択後のリダイレクト先で警告が発生した。
- Google Safe Browsingのサイト診断では「現在のステータス：データがありません」と表示された。
- 対応と結果
- Googleログインを最初からやり直したところ、警告が消え、正常にアクセスできた。
- 考えられる原因
1. Chrome Safe Browsingの一時的な判定
2. `/api/auth`のURL固有のフィッシング判定
3. DuckDNSの他のサブドメインに対する評価の影響
4. `client_kwargs`の設定変更前のキャッシュが残った状態のURLでログインした

####  Google OIDC認証時のフィッシング警告（再発）
- ↑で一時解決後、１時間後に再発した
- 一時的にサービスを停止し、原因特定を行う
##### Google Search Consoleによるセキュリティ調査
- 原因の特定を行うために、Webサイトの検索パフォーマンスやセキュリティ上の問題の検出を提供する Google Search Consoleを利用した
- 手順
```
Google Search Consoleで「URLプレフィックス」を選択。
https://my-webquiz.duckdns.org/を登録
所有権確認用HTMLファイルをダウンロード
scpでVPSに転送し、/var/www/webquiz/に配置し所有権確認
```
- 結果：「セキュリティと手動による対策」→「セキュリティの問題」を確認し、「不正なページ」が1件検出された
- サイト内にユーザーを騙す可能性のあるコンテンツが存在するとされたが、問題の具体的なURL例は表示されなかった
##### VPS内の確認
- ファイルや設定ファイルの変更履歴や更新日時を確認
- `SHA-256`によるハッシュ値での確認
- OIDC認証の履歴
- 環境変数の確認
- ↑のようにＶＰＳ内の環境を確認したが異常はなった

##### 一部セキュリティ上の脆弱性の改善
- Nginxのログ設定にセキュリティ上の問題が見つかり、改善した
- `access_log /var/log/nginx/access.log;`から↓に変更した
```
 log_format webquiz_safe '$remote_addr [$time_local] '
                        '"$request_method $uri $server_protocol" '
                        '$status $body_bytes_sent';

access_log /var/log/nginx/access.log webquiz_safe;
```
- 認可コードやstateも含んだURLの記録である`$request`や認可コードのクエリパラメータがついている可能性があるrefererの記録である`$http_referer`を含めてすべてをログにしており、認可コードやstateが盗まれるリスクがあった

#### 結論
- `prompt="select_account"`はGoogleのアカウント選択画面を要求するパラメータであり、フィッシング判定を直接変更するものではない。
- 認証途中の設定変更はOIDCの認証エラーにつながる可能性があるが、Chromeのフィッシング警告との因果関係は不明。
- 最初から認証をやり直すことで警告は解消した。
- 原因は特定できていないため、再発した場合はGoogle Search Consoleやサーバーログを確認する。

### 次回やること
- 同様事例の調査

## 2026-11-24
### 作業内容
#### フィッシング警告　同様事例の調査
- **事例**
- OAuth2   認可コードフローでの警告
- [Google warning - Deceptive site ahead on OAuth2 authorization code grant flow - Google Search Central Community](https://support.google.com/webmasters/thread/235924499/google-warning-deceptive-site-ahead-on-oauth2-authorization-code-grant-flow?hl=en-GB)
- **現象**
- 一部のユーザーにDeceptive aheadと書かれた赤い画面が表示される
- `redirect_uri`と書かれたURL→リダイレクトの時点でエラーが発生している
- Search Consoleには情報がない
- 誤検知として報告すると解決扱いになるが、数日後に再発する
- リダイレクトのURLに含まれるcodeパラメータが悪さをしているかもしれないと投稿者は推測している
- 誤検知の報告をすると一時的に治るが、数日後に再発する

- **共通事項**
‐ 画面表示
- Search Consoleの検出結果
- リダイレクトのフローでエラーが発生している
- **相違事項**
- 趣味の個人開発ではなく、1日10万件以上のリクエストがあるサービス
- 定期的に回復するとは書かれていない
- 解決したかどうかは未確認
- ドメインが無料ドメインではない可能性もある

**考察**
- 検知のタイミングやSearch Consoleの結果から同様の問題の可能性が高い
- チャットを見た感じでは未解決
- 誤検知報告がよさそう
- 他の事例も探す

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-11-26
### 作業内容
#### CD時のビルド用Node.jsのバージョン指定追加
- README制作時にビルド用の環境を設定していないことに気づいた
- デプロイ用YAMLファイルを変更して指定するようにする
- GitHub ActionsにNodeのバージョン指定用のアクションがあるので、それを使う
- 参考:- [actions/setup-node (GitHub)](https://github.com/actions/setup-node)
```
      - name: Set up node
        uses: actions/setup-node@v7
        with:
          node-version: '26'
```
‐ 変更してpush後アプリ動作を確認
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- docsの統一

## 2026-11-27
### 作業内容
#### docs
- `docs`の位置をルート直下に統一
- `docs/web`と`docs/cli`に
- `docs/web/devlog.md`を最新版に

#### SNS開始
- 件の赤画面エラーの意見を得るためにSNSの運用を開始
- 運用に開始に合わせて、GitHubのユーザー名を`binara-study`変更した
- `git remote set-url`で開発環境のSSHのURLを変更した
- log内のURL指定も`sed -i`で置き換えた

#### Claude Codeの導入
- AI駆動開発の学習も経験するために`Claude Code CLI`を利用した開発も行うようにする
- WSLの開発ディレクトリ内にClaude Codeをインストール`https://code.claude.com/docs/en/overview`
- `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc&& source ~/.bashrc`で環境変数PATHに追加
- `claude --version`で追加とバージョンを確認
- テーマを選択`Auto (match terminal)`
- 有料プランユーザー用の`❯ 1. Claude account with subscription · Individual, Team,
or Enterprise`を選択
‐ 提示されたurlを開いてログイン、認証パスワードをコピペでセッションを開始
- `Yes, I trust this folder`でプロジェクト内でセッション開始
- `このプロジェクトは何をするものか説明して`を指示して動作確認
- 参考：[Claude Code Docs クイックスタート](https://code.claude.com/docs/ja/quickstart)


### 設計・判断
#### CORS設定の修正
- CORSの`allow_headers`に `enterd-password`と`data-change-key`が残っていたので削除した
#### Claude Codeの導入
- `Claude Code`をプロジェクトに導入して、AI駆動開発を導入する
- `Codex`は解約した

### 学んだこと
### エラー・解決
### 次回やること
- `Claude Code CLI`を使って前回結果システムを追加

## 2026-11-28
### 作業内容
#### Claude Code設定
- `.claude/settings.json`を編集して、`claude code`のパーティッションを設定する
- 拒否ルールを追加して、機密ファイルに触れられないようにする
- 参考：[Claude Code Docs　”権限を設定する”](https://code.claude.com/docs/ja/permissions)
```
{
   "permissions": {
     "deny": [
       "Read(./web/vps-web/backend/.env)",
       "Read(./web/vps-web/frontend/.env)",
       "Read(./.env)",
       "Read(~/.ssh/**)"
     ]
   }
}
```
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
- AI駆動開発
  
## 2026-11-30
### 作業内容
#### Claude Code 学習
- [学習ログ](https://github.com/binara-study/Claude-Code-study-log.git)

#### Claude Code導入
##### CLAUDE.md作成
- `claude`で起動して`/init`で初期バージョンを作らせる
- `CLAUDE.md`を調整
  - `/doctor`で削る候補を提案させる
  ```
   ルートのCLAUDE.mdから、コードを読めば分かる約22行を削除
   バックエンドとフロントエンドのセクションを、各サブフォルダのCLAUDE.mdに移動
  ```
  - 必要な情報を追加する
  - practice_tests/ の用途の説明　ユーザー利用の仮の場所　テストコードを書くときに使ってCIには使用しない
- [詳細](https://github.com/binara-study/Claude-Code-study-log/blob/e44c26b6c1508ebde5cbf80b341500cd8b1c00d8/CLAUDE_dot_md.md)
##### VScodeにclaude code拡張機能を導入
- 拡張機能ストアからAnthropic公式のclaude code拡張機能をインストール

#### 前回結果を表示機能のAI駆動開発
##### 設計
- 結果表示の範囲：一旦　無制限
- 結果表示の内容：何回前、点数、％、間違えた単語、（日時）
- DB構造：専用テーブルで↑をカラムに　主キー：uid,何番目か
- 結果表示の流れ：過去の結果ボタン→結果表示　いったんすべて表示で
- その他：何回前の挑戦かは、現在の最新の総挑戦数(uidで絞った時の総数) ー 各回の何番目のカラムの値で出す？？　←ここまで考える必要あるのか
#### ワークフロー計画
- `Explore→Plan→Code→Commit`の順で行う
- **Explore,Plan**
  - VScodeの拡張パッケージで行う

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
 前回結果を表示機能のAI駆動開発続き
 
## 2026-12-01
### 作業内容
#### 前回結果を表示機能のAI駆動開発
##### Planモードで実行
- 前回の設計の内、DB構造などの細かい設計は指示せずclaude codeに考えさせた方が良いことが分かったので、削除
- 縛りを決める
  - 前回結果に関連する機能以外のバックエンドコードは変更しない　必要なら聞く → 抽象化してmd（新たに機能を追加するときは、その機能に関連するもの以外のバックエンドコードは変更しない）
  - 既存のコードに変更を加えた場合は、その箇所を説明する → md
  - 既存テーブルの構造は変更しない  
  - ユーザーはsubじゃなくuidで識別 → md
  - 認証機能は変更しない → md
  - .env等機密ファイルは触らない → permissions
  - 前回結果に関連する機能ではユーザーから直接データを受け取らず、‎check_and_counterの結果から受け取る
  - uidは他の関数と同様にセッションから取得する → md
  - 本番環境への `git push`やデプロイはしない → permissions
  - CSRF対策 origin_checkerを適用させる → 抽象化してmd（DBに変更を加える機能にはCSRF対策 origin_checkerを適用させる）
- ↑　共通することは`CLAUDE.md`に、禁止事項は`.claude/settings.json`に、その他固有のことはプロンプトで指示

- **mdのルール追加**
---
＃＃ 変更のルール
- 新たに機能を追加するときは、その機能に関連するもの以外のバ
ックエンドコードは変更しない

- 既存のコードに変更を加えた場合は、その箇所を説明する

- ユーザーはsubじゃなくuidで識別

- 認証機能は変更しない

- uidは他の関数と同様にセッションから取得する

- DBに変更を加える機能にはCSRF対策 origin_checkerを適用させ>る

- 既存テーブルの構造は変更しない（マイグレーションツールを使
っておらず、本番DBも create_all で作成しているため）　
---
‐ ＊「マイグレーションツールを使っておらず、本番DBも create_all で作成しているため」と情報を追加
- マイグレーションツール(Alembicなど)を使っていない
- 本番のDBも、main へのpushで create_all によって作られている
- ↑の情報を持っていないため、claudeが別の方法で既存テーブルを変えようとする可能性があるから
---

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
## 2026-12-03
### 作業内容
#### 前回結果を表示機能のAI駆動開発続き
##### Planモードで実行　続き
- **プロンプト**
```
クイズアプリに過去の挑戦結果を記録・表示する機能を追加したい
バックエンド
結果表示の範囲：１０００件まで
結果表示の内容：何回前、点数、％、間違えた単語、日時
結果表示の流れ：過去の結果ボタン→すべての過去結果表示
縛り：前回結果に関連する機能ではユーザーから直接データを受け取らず、check_and_counterの結果から受け取る
エッジケース：be ambitious　過去に挑戦したことが無いとき　→　”挑戦した履歴が存在しません”と表示、全問正解時は間違えた問題の欄には”な
し”、履歴が１０００を超えるときは古いものから削除して新しく追加

フロントエンド
前回結果　coming soon　のボタンを　挑戦履歴に変更
問題管理と同じようにホームボタンを配置　スクロール形式で履歴を表示

計画上の留意事項
バックエンドを制作後、テストを実行し報告
報告後は一時的に止まって、指示者の確認を待つ
その後フロントエンドを制作してテストを実行
現状のライブラリをアップグレードやダウングレードしない　必要なら説明
テストファイルについて、新たに追加した関数をテストするファイルや機能追加によって変更した関数に対応するファイル、その依存先以外は手を加えない　変更は最小限にし、変更箇所は報告する

成功条件
バックエンド、フロントエンド共にテストを実行し、成功結果を報告できるようにする
既存のテストも実行し、成功すること
仕様の機能を全てテストで確認する
自分の履歴だけが返ってくる
```
- ↑の内容で形式を整えてmdにしてファイルとして保存`docs/specs/challenge_history.md`
- 機能の要件を`docs/specs/`以下に保存して追加するたびにそこに足していくことで設計書にする
- 留意事項は他にも共通するので場所を変更
```
計画上の留意事項　
バックエンドを制作後、テストを実行し報告
報告後は一時的に止まって、指示者の確認を待つ
その後フロントエンドを制作してテストを実行　→　制作後にテスト・報告だけをCLAUDE.mdに追加　バックエンドで停止は別途命令
現状のライブラリをアップグレードやダウングレードしない　必要なら説明　→　CLAUDE.mdに追加
テストファイルについて、新たに追加した関数をテストするファイルや機能追加によって変更した関数に対応するファイル、その依存先以外は手を加えない　変更は最小限にし、変更箇所は報告する　→　CLAUDE.mdに追加
```
‐ `sudo`をpermissionsのaskに登録して`apt`などによるインストールやアップグレードに許可を求めるようにする
```
     "ask":[
       "Bash(sudo:*)"
     ]
```
- `backend/CLAUDE.md`の変更のルールで設定した　・新たに機能を追加するときは、その機能に関連するもの以外のバ
ックエンドコードは変更しない　　・既存のコードに変更を加えた場合は、その箇所を説明する　　について、フロントエンドの変更にも同様のルールを適用したいので　ルートに移動する
- プロンプト送信
- Planモードで"Web版アプリに挑戦履歴を確認する機能を追加したい　機能の詳細は　@docs/specs/challenge_history.md　に記載　今回だけの追加ルール：「バックエンドを制作してテストをした後、フロントエンドにとりかかる前に一時停止して、指示者の確認が終わるまで待つ。指示者の確認と了承を得たあとにフロントエンドを制作、テストを実行する」"
---
- プロンプトを送信する前にブランチを切って作業を行ってみることにした
- [学習ログ](https://github.com/binara-study/DevOps-Study-Log/tree/4761750944393a9543b84b7dc13b900453836893/Git/Branch)
- `git pull`で最新版を取得
- `git checkout -b feature/challenge-history`でブランチを作成
- `git branch -a`で新ブランチにいることを確認
---
- featureブランチ上でclaudeを起動、Planモードでプロンプトを送信
- 送信結果
```
 Ready to code?

 Here is Claude's plan:
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
 挑戦履歴機能 実装計画

 Context

 Web版(web/vps-web)に過去の挑戦結果を確認できる機能を追加する。仕様は docs/specs/challenge_history.md。
 今回だけの進行ルール: バックエンド実装＋テスト実行 → 結果報告して一時停止 → 指示者の確認・了承後にフロントエンド実装＋テスト。

 フェーズ1: バックエンド (web/vps-web/backend/)

 1. 新テーブル sql_dbmodels.py（追記のみ。既存テーブルは変更しない）

 SQLChallengeHistory (webquiz_challenge_history)
 - history_id Integer PK autoincrement
 - uid Integer FK webquiz_users.uid, index
 - attempt(問題数), score, percentage(Float)
 - wrong_words Text（JSON文字列。全問正解は空配列）
 - created_at DateTime(timezone) default now
 - 起動時の create_all(main.py:87)で自動作成される（既存テーブル非変更ルールに合致）。

 2. 保存 main.py の check_and_counter（146-191）

 - 履歴データは check_and_counter 自身の結果(score/attempt/percentage/不正解の単語)から
   作る。ユーザー入力を直接保存しない（縛り）。
 - 既存クエリを SQLQuestion.id, .meaning → .word 
   も取得に変更（不正解の単語名のため）。クエリチェーン query().filter().all() は維持。
 - 新ヘルパー save_history(uid, result_dict, wrong_words, db) を追加し、return 
   直前に呼ぶ。add → commit。
 - 上限1000件: 保存後、そのuidの件数が1000超なら古い順に超過分を削除。
 - attempt == 0 の場合は保存しない（既存の percentage 未定義バグには触れない）。
 - 戻り値 dict は変更しない（既存テストの完全一致を維持）。
 - CLAUDE.md 規約「DB変更には origin_checker」に従い、POST /api/quiz に Depends(origin_checker) を追加（既存コード変更箇所として報告。フロントは fetch で 
   Origin が付くため影響なし。直接関数呼び出しの既存テストにも影響なし）。

 3. 取得 GET /api/history

 - 依存: login_checker のみ（単語0件でも履歴は見られるよう word_exist_checker は付けない）。クエリ/ボディ引数なし。
 - uid = request.session.get('uid') で filter(uid == uid)、order_by(created_at desc, history_id desc).limit(1000)。
 - 返却: [{"times_ago": 1.., "score", "attempt", "percentage", "wrong_words": [...], "created_at": ISO}]。times_ago は新しい順に 1,2,3…（「何回前」）。履歴なしは 
   []、全問正解は wrong_words: []。「なし」「挑戦した履歴が存在しません」の文言表示はフロント担当。

 4. テスト (tests/)

 - 新規 tests/test_history.py: get_history（自uidでfilterされる、新しい順/times_ago、空、全問正解、1000件上限のlimit）、save_history（追加・commit・1000超で古い削除・attempt=0は保存しない・wrong_words内容）。
 - 修正 tests/test_check_and_counter.py: Row に word を追加、履歴保存呼び出し(db.add/commit)の確認を追記（変更した関数に対応するテストのみ）。
 - 実行: python -m pytest tests/ -v（全既存テスト含む）。要 PostgreSQL＋環境変数。
 - ここで結果を報告し、一時停止してユーザーの確認を待つ。

 フェーズ2: フロントエンド（バックエンド承認後のみ着手）(web/vps-web/frontend/)

 - src/api/historyApi.ts 新規（dataApi.ts と同じ型ガード方式、GET /history, credentials: "include"）。型は src/types/ に追加。
 - src/pages/HistoryPage.tsx(+css) 新規: ⌂ ホームへ の Link（DataPage の .top-nav/.back-link と同形式）、overflow-y:auto のスクロールリスト。各行に 何回前・点数(score/attempt)・%・間違えた単語（空なら「なし」）・日時。空なら「挑戦した履歴が存在しません」。loading/エラー再試行/401,403はホームへ戻す（DataPage/QuizPage に倣う）。
 - App.tsx に /history ルート追加、main.tsx に CSS import 追加。
 - HomePage.tsx:49 の disabled「前回結果 Coming Soon」を <Link to="/history">挑戦履歴</Link> に変更。
 - テスト: tests/pages.test.mjs:62-93 の「only previous results disabled」を新構成に更新、新規 tests/history.test.mjs（API呼び出し、空/全問正解/一覧表示、ホームリンク、ホームのリンク）。
 - 実行: npm test（既存含む）と npm run build（型チェック）。

 検証・報告

 - バックエンド: python -m pytest tests/ -v 全件成功を報告 → 停止。
 - フロント: npm test 全件成功＋npm run build を報告。
 - 自分の履歴だけ返ること: uid フィルタを mock チェーンのテストで確認。
 - ライブラリのバージョンは変更しない。関連外のコードは触らない。変更した既存箇所（check_and_counter のクエリ・origin_checker追加、HomePage ボタン、既存テスト2箇所）は最後に列挙して報告する。
```
- DB設計で間違えた単語をJSONで保存する仕組みになっていて、今後追加する予定の各単語の間違えた回数の集計機能への拡張と相性が悪いから修正させる
- 追加で、正解した単語も保存させるようにして各単語の正誤履歴集計機能を将来的に追加できるようにする

- **設計を変更**
  - 挑戦回、日時、点数、％、間違えた単語を一覧表示する設計から↓に変更する
  
  - 履歴一覧には何回前・点数・%・日時だけを表示し、「詳細」ボタンを付ける
  - 詳細画面にはその挑戦の全単語の正誤と、各単語の直近5回分の正誤を 〇✕ で表示する
 
  - 履歴はuidとhistory_idで絞ることでユーザーを識別するバックエンドを用意
  - spacの設計ファイルを変更して再度命令する
 
  - 変更箇所
    - 追加箇所
    - ＃＃　機能　の追加
    ```
    ## 機能
    1. ホーム画面の「挑戦履歴」ボタンを押す
    2. 履歴一覧が表示される(何回前・点数・%・日時)
    3. 各履歴の「詳細」ボタンを押す
    4. その挑戦の全単語の正誤と、ユーザー毎の各単語の直近5回分の 〇✕ が表示される
    5. ホームボタンでホーム画面に戻る
    ```
    - バックエンド
    ```
    仕様
    点数・%・日時に加えて、各単語とその正誤も保存する
    詳細を押したときに、挑戦回ごとの単語の正誤を返す処理を用意し、履歴の検索には history_id と uid の両方を使う
  
    縛り
    将来の単語ごとの集計のため、JSON ではなく1単語ずつDBに保存する　
    ```
    - エッジケース
    ```
    単語の正誤は直近5回分まで表示し、それより少ないときは 〇✕ を減らし、なければ何も表示しない
    ```
    - フロントエンド
    ```
    履歴画面に「挑戦回」「点数」「%」「日時」を並べ、右側に詳細ボタンを付ける
    色合いを問題管理画面に合わせる
    詳細画面の左上に「← 履歴画面へ」と「ホームへ」を並べる
    ```
    - 削除箇所
    ```
    結果表示の内容」「結果表示の流れ」の行
    エッジケース「全問正解のとき: 間違えた問題の欄は『なし』」
    ```
    - 変更箇所
    ```
    結果表示項目：結果と詳細に分割
    データ保存項目：正解した単語も保存
    結果表示の流れ：履歴→詳細に
    全問正解時のエッジケース：正誤関わらず表示する
    フロントエンド：詳細ボタン、色合い、配置など明確に
    ```
‐ `git push -u origin feature/challenge-history`でブランチをプッシュして作業中断　ブランチの追加を確認
  
### 設計・判断
- `deploy.yml`の修正　新しく追加した`web/vps-web/backend/CLAUDE.md`がCDでデプロイされないように `--exclude='CLAUDE.md'`を追加した
### 学んだこと
### エラー・解決
### 次回やること
- 仕様変更後の設計ファイルを使ってPlanモード再実行

## 2026-12-04
### 作業内容
#### Planモード再実行
- 仕様変更後の設計ファイルを使ってPlanモード再実行
- **プロンプト**
   - "Web版のクイズアプリの挑戦履歴を表示する機能について、設計書`docs/specs/challenge-history.md`の内容に変更を加えたからこの設計書を見直してもう一度計画を立てて。　追加ルール：バックエンドを制作してテストをした後、フロントエンドにとりかかる前に一時停止して、指示者の確認が終わるまで待つ。指示者の確認と了承を得たあとにフロントエンドを制作、テストを実行する"
 
- 設計で足りなかった点
- 以下の部分の説明が足りなかった
```
 ● 詳細画面の「各単語の直近5回分の〇✕」は、どの時点を基準にしますか？
   → 全履歴の最新5回 (Recommended)
 ● 1000件の上限は何の単位ですか？
   → ユーザーごとに1000件 (Recommended)
```
- 設計図をレビューさせた結果問題が発覚した
   - １．回答の中身をユーザーが自由に作れる
   - ２．送れる回答の件数に上限がなく、1回で大量の行をDBに書き込める
   - ３．存在しない単語idの扱いが未定で、点数の問題数と保存する単語の数がずれる
   - ４．今のテスト(MagicMock)では、「自分の履歴だけ返る」ことを証明できない
‐ ↑の問題の解決　
   - (a) 出題時に問題 id をセッションや DB に保存し、採点時に照合する(スコープは広がる)
   - (b) 既知の制約として受け入れ、設計書に明記する
   - １はレビュー時にOpusが提案した↑の内の(a)を採用
   - ２はバックエンドコードに`answers`が１００以上、１未満のときに弾くコードを追加
   - ３は既知の制約として受け入れ、設計書に明記する
   - ４は一旦保留する
### 設計・判断
‐ 単語テーブルの単語との解答正誤テーブルの単語の扱いの設計
- 単語テーブルの単語を削除しても、挑戦履歴に保存したその単語
はそのまま残す。単語の削除機能は今まで通り動くようにする　←　`docs/specs/challenge_history.md`のエッジケースに追加

-詳細画面の「各単語の直近5回分の〇✕」の基準の時点
- 全履歴の最新5回にする
### 学んだこと
### エラー・解決
#### check_and_counterのリクエスト受け入れの脆弱性
- Opusにレビューさせた結果問題が以下の問題が発覚した
- 回答の中身をユーザーが自由に作れる
- 送れる回答の件数に上限がなく、1回で大量の行をDBに書き込める
- answers: list[Answer]を縛る関数を入れていなかったため`curl`などでクイズの解答からじゃなくても、直接リクエストを送れることに気づいていなかった
- 原因：`curl`などでリクエストを送れることを知ったのがこの関数を作った後だったから
### 次回やること

## 2026-12-17
### 作業内容
#### 修正後のPlanモードの出力の確認と承認
##### 出力の確認
- 前回決めた指摘への対応を伝えてPlanモードを再実行　＊３の存在しないidは保存しないようにする
```
挑戦履歴機能 実装計画(レビュー指摘反映版)

## Context

設計書 docs/specs/challenge_history.md(ユーザー指定の challenge-history.md は存在せず、アンダースコア版が実体)の改訂と、計画レビューの指摘を反映した計画。

- 単語を削除しても履歴は残す → 履歴は単語テーブルと紐づけず、単語の文字と正誤のみ保存(単語 id は保存しない)
- 指摘1: 回答の中身を自由に作れる → 出題 id をセッションに保存し採点時に照合(使い捨て)
- 指摘2: 回答件数に上限なし → 1件未満・100件以上を弾く
- 指摘3: 存在しない id → 保存しない。件数のずれは既知の制約として設計書に記載
- 指摘4: 「自分の履歴だけ返る」のテストでの証明 → 今回は保留
- 既決: 直近5回は「その単語の全履歴の最新5回」、1000件上限は「ユーザーごと」

進行ルール: バックエンド実装 → テスト → ⏸ 一時停止し指示者の確認・了承を待つ → 了承後にフロントエンド実装 → テスト。
守るルール: 関連外コードは変更しない / 既存テーブル構造は変更しない(新規テーブル追加のみ) / ライブラリ変更なし / 既存コード変更箇所は報告。

## バックエンド (web/vps-web/backend/)

### 1. 新規テーブル (sql_dbmodels.py に追記のみ、create_all で作成)

- SQLChallenge (webquiz_challenges)
  - id PK, uid FK→webquiz_users.uid (index), score, attempt, percentage Float
  - created_at DateTime(timezone=True, UTC now)
- SQLChallengeWord (webquiz_challenge_words)
  - id PK, challenge_id FK→webquiz_challenges.id (index), uid (index), word String, is_correct Boolean
  - 単語 id 列なし・eng_vocabulary_words への FK なし → DELETE /api/data は無変更で動き、履歴は残る
  - 1単語1行(将来の集計用)。index (uid, word)(直近5回取得用)

### 2. 新規 history.py(履歴ロジック)

- save_challenge(db, uid, score, attempt, percentage, word_results)
  - Challenge 1行 + Word N行を保存 → commit
  - ユーザーの件数が1000超なら、古い順に超過分の Word → Challenge を削除
- list_challenges(db, uid)
  - uid で絞り、新しい順に最大1000件。nth_back(1=最新)を付与
- get_challenge_detail(db, uid, history_id)
  - id == history_id AND uid == uid で取得(なければ None → 404)
  - 各単語の recent は、同ユーザー・同じ単語文字列の最新5回(古い→新しい、0〜5件)
  - row_number() over (partition by word order by challenge_id desc) <= 5 で取得し、整形は純粋関数 build_recent(rows) に分離
  - 既知の制約: 単語を削除して同じ綴りで再登録した場合も同一単語として集計される(文字で紐づけるため)。設計書に記載

### 3. main.py の変更(既存コード変更 → 報告対象)

- prepare_questions(GET /api/quiz)
  - 既存処理の後に、返す問題の id リストを request.session["quiz_ids"] に保存する1〜2行を追加。戻り値は不変
- check_and_counter(POST /api/quiz)
  - 既存の採点・点数計算ループは変更しない。前後に追加するのみ
  - 前処理(追加)
    1. len(answers) < 1 または >= 100 → 400
    2. issued = request.session.pop("quiz_ids", None) で取り出し即削除(使い捨て。照合失敗時も消費され、同じ回答の再送は不可)
    3. issued が無い、または answers の id が重複/issued に含まれない → 400
  - 後処理(追加)
    - 既存ループ後、solutions と ask_question の結果から (word, is_correct) を組み立て save_challenge を呼ぶ
    - solutions に無い id(出題後に削除された等)は保存しない。ユーザー入力の文字列は保存しない
    - 既存ループを変えないため、solutions 取得クエリに word 列を追加するのではなく、保存用に id → word を引く別クエリを後処理側で1本追加する(または solutions クエリへの列追加。どちらにするかは実装時に変更量の少ない方を選び報告)
  - レスポンス形式は不変
  - DB を変更するようになるため origin_checker を Depends に追加(backend ルール)
- 新規ルート(login_checker、uid はセッションから)
  - GET /api/history → [{history_id, nth_back, score, attempt, percentage, created_at}](無ければ [])
  - GET /api/history/{history_id} → {history_id, score, attempt, percentage, created_at, words: [{word, is_correct, recent: [bool...]}]}、他人/不在 id は 404

### 4. 設計書の更新 (docs/specs/challenge_history.md)

「既知の制約」節を追記:

- 出題後に単語が削除された場合、その単語は採点上 ✕ として問題数・点数・% に含まれるが、履歴の単語一覧には保存されないため件数がずれる
- 直近5回は単語の文字で集計するため、削除後に同じ綴りで再登録した単語は同一扱い
- 出題 id はセッション cookie に保存(最大99件)

### 5. テスト(既存流儀: ルート関数直接呼び出し + MagicMock)

- 新規 tests/test_history.py
  - 保存: Challenge/Word が正しい値で add、採点結果由来のみ・不在 id は保存されない
  - 1000件超で最古が削除 / 1000件以下は削除なし
  - 一覧: 空→[]、新しい順・nth_back
  - 詳細: 不在/他人 id で 404、build_recent で 5件超→5件・少ない→その件数・0件→空
  - 単語削除後も残る: SQLChallengeWord に単語テーブルへの FK・id 列が無い、delete_question が履歴テーブルに触れない
  - 不正回答: 0件・100件で 400、セッションに quiz_ids 無しで 400、出題外 id・重複 id で 400、照合後 quiz_ids が消えている(再送で 400)
- 既存テスト(変更した関数に対応するもののみ最小修正)
  - tests/test_check_and_counter.py: request_mock.session に quiz_ids を設定、patch("main.save_challenge")。レスポンス不変を確認
  - tests/test_prepare_questions.py: セッション保存の追加で失敗する場合のみ調整
- 指摘4(自分の履歴だけ返ることの証明)は保留
- 実行: cd web/vps-web/backend && python -m pytest tests/ -v(.env と PostgreSQL が必要)

## ⏸ 停止ポイント

テスト結果、追加/変更ファイル、既存コードの変更箇所、API のレスポンス例を報告し、指示者の了承までフロントエンドに着手しない。

## フロントエンド (web/vps-web/frontend/) ※了承後

- 新規 src/types/history.ts、src/api/historyApi.ts(fetchHistories / fetchHistoryDetail、quizApi.ts のエラー処理流儀を踏襲)
- 新規 src/pages/HistoryPage.tsx + HistoryPage.css(配色は DataPage.css に合わせる)
  - 一覧: 「N回前 / 点数 / % / 日時」+右に「詳細」、スクロール、DataPage と同様のホームボタン。空なら「挑戦した履歴が存在しません」
  - 詳細: 左上に「← 履歴画面へ」「ホームへ」。全単語の 〇/✕ と直近5回の 〇✕(少なければ減らし、無ければ表示なし)
- src/App.tsx: /history ルート追加
- src/pages/HomePage.tsx:57: 「前回結果 Coming Soon」→「挑戦履歴」リンク
- 採点 POST が 400 を返すケース(セッション切れ等)の表示が既存 QuizPage で問題ないか確認し、必要なら相談
- テスト: tests/pages.test.mjs:79,87-88 の「前回結果」前提を更新、新規 tests/history.test.mjs、API テスト追加
- 実行: npm test と npx tsc -b

## 検証(成功条件)

- バックエンド・フロントエンドの新規 + 既存テストがすべて成功し、結果を報告
- 仕様項目(一覧・詳細・空表示・1000件削除・直近5回の増減・単語削除後の保持・不正回答の拒否)をテストで確認(自分の履歴のみの証明は保留)

## 留意点

- 既存 check_and_counter の answers 空時の percentage 未定義問題は、件数チェック追加で結果的に到達しなくなる
```
- 確認項目
  - 指摘への対応：OK
  - ルール：OK
  - テーブル設計：OK
    - ２テーブルのモデル追加　SQLChallenge (webquiz_challenges),SQLChallengeWord (webquiz_challenge_words)
    - １はid,uid,結果
    - ２はid,uid,challenge_id,単語と正誤
    - 単語検索や直近の結果表示への拡張
 
  - 履歴用コードファイル：OK
    - save_challenge：挑戦結果１行と挑戦した単語N行保存＋１０００件超過で削除
    - list_challenges：挑戦履歴一覧
    - get_challenge_detail：挑戦結果詳細（単語）　履歴id,uidともに一致で表示各単語の５件の正誤履歴
  - main.py：OK
    - prepare_questions：存在しないid検証用idリストをセッションに追加する機能の追加
    - check_and_counter：挑戦件数フィルター追加、issuedに↑のリストを追加→解答のidと比較することで解答の不正をチェック　重複解答や別の問題にないidの解答など
      - solutionsとask_question の結果をsave_challengeに送ることでDBに存在しない単語の登録を防ぐ
      - 既存ループを変えないため、solutions 取得クエリに word 列を追加するのではなく、保存用に id → word を引く別クエリを後処理側で1本追加する(または solutions クエリへの列追加。どちらにするかは実装時に変更量の少ない方を選び報告)　→
        solutionsで単語を取得するように元のコードの変更を許可　テストもそれに合わせて変更
  - 設計書の更新：OK
  - テスト：OK
    - tests/test_history.py：保存のされ方、1000件の上限、一覧の空と並び順、詳細の404と直近5回、単語を消しても残るか、回答が1件から99件以外なら弾くか
    - tests/test_check_and_counter.py：request用のモックを追加　issuedにidのリストモックが追加されるように
    - test_prepare_questions.py：出題の関数がセッションにidを書き込む変更をしたので、それによるエラーがあれば修正
  - 停止ポイント：OK
  - フロントエンド：OK
  - 成功条件：OK
  - 留意点：OK
- 追加の指示
- solutionsで単語を取得するように元のコードの変更を許可　テストもそれに合わせて変更
- テスト採点後、結果のDB保存に失敗したときに採点結果も返らない問題があるのでその修正案も指示　保存に失敗しても採点結果を返す
- 追加指示反映結果：OK
```
- 保存失敗: save_challenge が例外を投げても採点結果が通常どおり返る、db.rollback() が呼ばれる、エラーログが出る(patch("main.logger") で確認)
- solutions クエリへの列追加に合わせてモックの Row に word を追加
- 保存用の単語は、既存の solutions 取得クエリに SQLQuestion.word 列を追加して取得する(別クエリは作らない)。ループ本体は変更しない
```
- ２で実行
- バックエンドのテスト完了、変更箇所、追加・削除箇所、APIレスポンスを確認
- フロントエンドのテスト完了、追加機能、変更箇所の確認
- 相談事項
```
採点が 400 になったときの表示

バックエンドの変更で、採点の POST が 400 を返すことがあります。たとえばセッションが切れたときや、同じ回答を2回送ったときです。今の QuizPage は変更していないので、そのときの動きは次のとおりです。

- 「採点に失敗しました。（HTTP 400）」と出るだけで、バックエンドが返す理由は表示されません。
- 出題した id はもう消えているので、もう一度送っても 400 になります。抜けるにはホームに戻って出題からやり直すしかありません。

採点の結果は返らないので、点数が壊れることはありません。ただ、操作としては分かりにくいです。対応するなら、400 のときに「出題からやり直してください」と案内するのがよいと思いますが、QuizPage（既存の機能）を変えることになるので、まだ手を付けていません。
```
- 以下の使用に変更
  - QuizPageへの変更を許可　「出題からやり直してください」と表示し、再出題　と　ホームへのボタンを追加
  - 送信中は送信ボタンを押せないようにして、二重送信を防ぐ
  - この部分だけ変更する

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-12-18
### 作業内容
#### PR作成
-　[詳細](https://github.com/binara-study/DevOps-Study-Log/blob/942908dcdab18585368d061599ef1b388e7e617b/Git/Branch/Branch.md)
- コンフリクト解消 → push でPRを送る
- claudeに PR の description を作らせる
- PRを作成しmainにマージ　(作成時CI　マージ時CD)
- ブランチを削除しローカルにも適用
- webページで確認　
### 設計・判断
- Codexに作らせたUIを変更　「WORDS FOR TODAY」を削除
### 学んだこと
### エラー・解決
### 次回やること
- docker環境構築

## 2026-12-29
### 作業内容
#### Docker構築
##### 計画
- 1. ローカルでバックエンドを Docker 化 
   ↓
- 2. ローカルでテスト（自動テスト、画面、Google ログイン）
   ↓
- 3. PR → main にマージ
   ↓
- 4. VPS の準備
   ↓
- 5. deploy.yml を変更
   ↓
- 6. 本番で確認
   ↓
- 7. フロントエンドの Docker 化 （保留）
##### 1.1 Dockerfileの作成
- ブランチを切る
- backend に `Dockerfile` を作成
  - ベースイメージ　python:3.12-slim （VPSで確認）
  - WOKDIR　/app
  - `COPY requirements.txt requirements.txt`で`/app/`に`requirements.txt`をコピー
  - `RUN pip install -r requirements.txt`でインストール
  - `COPY . .`でバックエンドを`/app`にコピー `requirements.txt`もコピーされるがそのまま
    - 注：`.env`も一緒にイメージに保存されてしまうので危険　`.dockerignore`でイメージに保存されないようにする
  - `EXPOSE 8000`でコンテナが8000番から通信を受け取ることを明記（メモだけ）
  - `CMD ["python3", "-m", "uvicorn", "main:app", "--host", "0.0.0.0" ,"--port", "8000", "--workers", "1"]`でコンテナ起動時にバックエンドサーバー起動コマンドを実行させるようにする
    - systemd の `webquiz.service` では `--host 127.0.0.1`　だが、コンテナの場合はコンテナ内からの通信しか受け取らなくなるので`0.0.0.0`でコンテナ以外から受け取れるようにする
   - この時点ではコンテナ内のネットワークで`0.0.0.0`で通信を待ち受けているだけなので安全　コンテナ起動時のオプションでは開くポートや通信の受付口を制限する必要がある
```
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python3", "-m", "uvicorn", "main:app", "--host", "0.0.0.0" ,"--port", "8000", "--workers", "1"]
```
##### 1.2 .dockerignoreの作成
- `.gitignore`で除外しているものとdocker内に置く必要が無いもの、本番環境にしかない物を列挙してファイルに書く
```
**/.env
**/.venv/
**/__pycache__/
**/webserver.sh
**/venv.sh
**/tests/**
**/practice_tests/**
**/CLAUDE.md
**/.env.*
**/.pytest_cache
```
##### 1.3　ビルド
- `docker build -t webquiz-backend .`を`backend/`で実行してイメージを作成
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること

## 2026-12-31
### 作業内容
#### Docker構築続き
##### 1.4 コンテナの起動
- 8000番ポートで待ち受ける設定にしているので起動オプションで `-p 8000:8000`でポート指定
- `.env`が無いことによるエラー発生
- 先に`compose`を作って指定する
##### docker-compose.ymlの作成
- `web/vps-web/`に`docker-compose.yml`ファイルを作る
- 困りごと
  - CD では `backend/*` を `/opt/webquiz/` に差分転送するので ↑ の場所に置くと送られない
  - また、VPS上ではバックエンドとフロントエンドの場所が離れているのでフロントエンドコンテナ化するときはどうすべきか
- 解決
  - `deploy-yml`の変更
  - アプリの中身自体じゃなく、イメージごと送るので今までの場所関係なくコンテナ用の置き場を作るか、`/opt/webquiz/`に送ればよい
  - VPS に置くのは compose と `.env`
- ファイル書き込み
```
services:
  backend:
    image: webquiz-backend
    container_name: webquiz-backend
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - 8000:8000
    env_file:
      - ./backend/.env
```
  - 実行後　エラー発生`connection to server at "localhost" ..., port 5432 failed: Connection refused
webquiz-backend exited with code 1`
  - `.env`内で DB の接続先を localhost にしており、コンテナ自身の localhost の DB を探したことによるエラーが発生した
  - `.env`の内容を変更してコンテナからホストのDBに接続できるようにした`.env.docker`を作成する
    - コンテナからホストへの指定の方法：　DBの接続情報の localhost の部分を `host.docker.internal`に変更する
  - compose ファイルの　`env_file` の指定を `.env.docker` に変更して再度実行
  - Swagger UI で起動を確認
#### 2 フロントエンドと接続後　テスト
- `npm run dev`でフロントエンド実行
- ホストの8000とコンテナの8000を接続しているので VITE の接続先は変更しなくてよい
- 接続確認後　ログイン等テスト成功
#### commit と push
- 作業の区切りで　commit , push
- `git status`で` web/vps-web/backend/.env.docker`があるのを確認したので　`.gitignore`を修正
- `.env.*`を追記
- 除外を確認後　add commit push
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
‐ VPSにデプロイ　（deploy.ymlの修正、VPS内に .env.docker の追加、GHCR設定）

## 2026-01-01
### 作業内容
#### 3 PR作成とmainへのマージ
‐ CD を変更していないので、マージしてもファイルが移動するだけで影響がなく、ブランチが長くなるのを防ぐために一度区切る
- `deploy.yml` を変更していないので `backend/` の中身しか送られておらず、　`docker-compose.yml` は送られていない
#### 4 VPS内の調整
##### 4.1 docker engine の導入
- 公式手順に従い docker engine を導入　[詳細](https://github.com/binara-study/DevOps-Study-Log/blob/c58a7da03b29a7dd80690d21cf6e1698be7ee4f9/Container/Docker/Docker.md)
- スワップ領域の設定
  - `free -h && df -h /`でメモリ、Swap とディスクのの空きを確認
```
                 total        used        free      shared  buff/cache   available
Mem:           960Mi       456Mi       149Mi        15Mi       545Mi       503Mi
Swap:             0B          0B          0B
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda2        50G  6.7G   40G  15% /
```
  - 結果　ディスク空き容量はあるがメモリをすでに 半分ほど使っており Swap が無いことを確認できた
  - ここで Docker Engine を起動して、コンテナを起動したり、切り替え作業を行うとメモリが足りなくなる可能性があるので、スワップ領域を作る
  - Swap 作成手順
    - `dd`でスワップ用のファイルを作る　`sudo dd if=/dev/zero of=/swapfile bs=1M count=2048`でゼロだけが詰まった2GBの空ファイルを、/swapfile に作る
    - `sudo chmod 600 /swapfile` 
    - `sudo mkswap /swapfile`でファイルをスワップにする　``
    - `sudo swapon /swapfile`でスワップ領域を有効化
    - `sudo cp /etc/fstab /etc/fstab.bak`で fstab をバックアップ
    - `echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab` で　fstab に追記することで起動時に swapon されるようにする
    - `sudo findmnt --verify`で fstab の構文ミスや指定先の有無を確認
    - `tail -n 3 /etc/fstab` fstab に追加されているか確認
    - `sudo systemctl daemon-reload`で変更を適用
    - `sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin`でインストール
    - `sudo docker run --rm hello-world`でコンテナを起動できるか確認

##### 4.2 `.env.docker`の作成
‐ `/opt/webquiz`に `.env.docker`を作成　
‐ 権限を644に変更　所有者を root:webquiz に変更
- `.env`の localhost を host.docker.internal に変更

### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
‐ deplpy.ymlの修正

## 日時
### 作業内容
### 設計・判断
### 学んだこと
### エラー・解決
### 次回やること
