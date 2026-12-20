# WRGG Scraper

Wild Rift のチャンピオン情報・パッチ情報・統計データを収集し、ローカル JSON と Cloudflare R2 に保存し、最終的に Gemini を使って重要な変化をまとめるためのスクレイピング/データ収集基盤です。

このプロジェクトは、単なるデータ取得ではなく、

- チャンピオン一覧の収集
- 最新パッチ情報の取得
- ランク別・レーン別の勝率/ピック率/ban率の取得
- 変化量の差分計算
- AI による上位15件の要約生成

を一連のパイプラインとして組んだものです。

---

## 何をしようとしていたか

コードの構成から見ると、作者は以下を目標にしていました。

1. Wild Rift の公式サイトと関連データソースから最新情報を定期的に取得する
2. チャンピオン名・画像・中国語名などを揃える
3. パッチノートと、各チャンピオンの勝率・ピック率・ban率を時系列で保存する
4. 前回パッチとの差分を計算して、どのチャンピオンが急に変化したかを特定する
5. その差分データを Gemini に渡し、ランキング形式の要約を CSV/JSON で出力する

つまり、このリポジトリは「Wild Rift のメタ変化を自動収集し、AI で読みやすく要約する仕組み」を作ろうとしていたプロジェクトです。

---

## 主要な処理の流れ

### 1. チャンピオン情報収集
- `scraper/champion_scraper.py`
- Wild Rift 公式のチャンピオン一覧からチャンピオン名・画像URL・IDを取得
- `champions.json` に保存
- `name_cn` などの補助情報も追加

### 2. 各チャンピオンの統計取得
- `scraper/championdata_scraper.py`
- 中国語のチャンピオン名とゲーム統計データを照合
- 各チャンピオンの `patches` を保存
- `all_champion_data.json` などの集約データも生成

### 3. パッチ情報収集
- `scraper/patch_scraper.py`
- Wild Rift の patch notes をスクレイピング
- `patch_notes.json` と `patch_contents.json` を作成

### 4. 差分計算
- `scraper/make_ai_input.py`
- 直近2パッチの勝率/ピック率/ban率の差分を計算
- 変化が大きいデータだけ `AI/diff_input.json` に出力

### 5. AI への入力
- `scraper/response_ai.py`
- Gemini に差分データを投げて、上位15件の理由付きランキングを CSV/JSON で生成
- `output_ai.csv`, `output_ai.json` を保存

### 6. Cloudflare R2 との同期
- `r2.py`
- `DATA_DIR` 配下のデータを Cloudflare R2 にアップロード/ダウンロード
- ローカル開発とクラウド保存の両立を目指している

---

## 使い方

### 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 環境変数

`.env` を作成して、次の設定を入れてください。

```env
R2_ACCOUNT_ID=your_account_id
R2_ACCESS_KEY=your_access_key
R2_SECRET_KEY=your_secret_key
R2_BUCKET=your_bucket_name
GEMINI_API=your_gemini_api_key
DATA_DIR=./data
```

`config.py` では `DATA_DIR` が未設定時に `../data` を使うようになっています。

### ローカルで実行

各コマンドは、リポジトリのルートディレクトリで実行してください。

```bash
python main.py champion
python main.py patch
python main.py ai
```

- `champion`: チャンピオン一覧と統計を収集
- `patch`: パッチ情報を収集してチャンピオンのレーン情報を補完
- `ai`: 差分データから Gemini による分析結果を生成

`main.py` の中では、各実行前後に `sync_from_r2()` / `sync_to_r2()` を呼んで、Cloudflare R2 と同期しています。

### Docker Compose で実行

Docker Desktop など、Docker Compose が使える環境が必要です。イメージをビルドします。

```bash
docker compose build
```

実行する処理を指定して起動します。

```bash
docker compose run --rm scraper champion
docker compose run --rm scraper patch
docker compose run --rm scraper ai
```

Compose の `scraper` サービスは1回の処理を実行する設定です。`docker compose up` ではなく、上記のように `run` とモード名を指定してください。`.env` はCompose実行時に自動で読み込まれます。

---

## ディレクトリ構成

```text
.
├── main.py                 # 実行入口
├── config.py               # データ保存先の設定
├── r2.py                   # Cloudflare R2 同期
├── requirements.txt        # Python 依存関係
├── Dockerfile
├── compose.yml
├── scraper/
│   ├── champion_scraper.py     # チャンピオン一覧取得
│   ├── championdata_scraper.py # ランク統計データ取得
│   ├── patch_scraper.py        # パッチノート収集
│   ├── champion_lane.py        # レーン補完
│   ├── make_ai_input.py        # 差分データ生成
│   ├── response_ai.py          # Gemini による要約生成
│   ├── delete_champion_data.py  # 履歴データの古いもの削減
│   ├── modeule.py              # JSON 読み書き補助
│   └── __pycache__
└── .env
```

---

## 使う技術

- Python
- requests
- BeautifulSoup
- Selenium
- chromedriver-autoinstaller
- boto3
- google-genai
- Cloudflare R2
- dotenv

---

## まとめ

このリポジトリは、単なるスクレイパーではなく、「Wild Rift のメタ変化を収集して、差分を見つけ、AI で選定理由付きのランキングを作る」ための自動化パイプラインでした。

特に、

- `make_ai_input.py` で変化の大きいチャンピオンを抽出し
- `response_ai.py` で Gemini が要約を生成する

という部分が、このプロジェクトの中核でした。

実際の目的は、ゲーム内のメタ変化を人間が読む前提で、AI に「今注目すべきチャンピオン」を抽出させることでした。

---

## 注意点

- これは外部サイトのスクレイピングを前提にしているため、サイト側の構造変更に弱いです。
- 読み取り先のデータソースは Wild Rift 公式・中国サーバー向けの公開データ・ゲーム統計ページが中心です。
- Cloudflare R2 の接続情報が必要です。
- Gemini API キーが必要です。

```
read -s -p "R2_BUCKET: " SECRET_VALUE
echo
printf '%s' "$SECRET_VALUE" | gcloud secrets versions add R2_BUCKET --data-file=-
unset SECRET_VALUE
```