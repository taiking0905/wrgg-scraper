# WRGG Scraper

Wild Riftのチャンピオン情報、パッチ情報、ランク別統合データを収集し、Cloudflare R2へ保存するスクレイピング基盤です。Geminiでデータの変化を分析し、上位結果をJSON・CSVとして出力します。

## 処理モード

| モード | 主な処理 | 主な出力 |
| --- | --- | --- |
| `champion` | チャンピオン一覧と統合統計を取得 | `champions.json`、`all_champion_data.json`、`champion_data/` |
| `patch` | パッチノートを取得しレーン情報を補完 | `patch_notes.json`、`patch_contents.json` |
| `ai` | 直近パッチとの差分をGeminiへ送信 | `output_ai.json`、`output_ai.csv` |

## 全体フロー

```text
main.py
  |
  +-- R2から data/ をダウンロード
  |
  +-- モード別処理を実行
  |     +-- champion
  |     +-- patch
  |     +-- ai
  |
  +-- R2へ data/ をアップロード
```

実行前後は[R2同期処理](r2.py)が担当します。すべてのモードが同じローカルデータ領域を使うため、ジョブの同時実行は避けます。

## 主なファイル

| ファイル | 役割 |
| --- | --- |
| `main.py` | モード選択とR2同期 |
| `config.py` | データ保存先の設定 |
| `r2.py` | Cloudflare R2とのダウンロード・アップロード |
| `scraper/champion_scraper.py` | チャンピオン一覧取得 |
| `scraper/championdata_scraper.py` | ランク別統計データ取得 |
| `scraper/patch_scraper.py` | パッチノート取得 |
| `scraper/champion_lane.py` | チャンピオンのレーン補完 |
| `scraper/make_ai_input.py` | 差分データ生成 |
| `scraper/response_ai.py` | Geminiによる分析とCSV/JSON出力 |

## ローカル実行

依存関係をインストールします。

```bash
pip install -r requirements.txt
```

環境変数を設定します。

```env
R2_ACCOUNT_ID=your_account_id
R2_ACCESS_KEY=your_access_key
R2_SECRET_KEY=your_secret_key
R2_BUCKET=your_bucket_name
GEMINI_API=your_gemini_api_key
DATA_DIR=/absolute/path/to/data
```

リポジトリのルートでモードを指定します。

```bash
python main.py champion
python main.py patch
python main.py ai
```

`DATA_DIR`を未設定にした場合、`config.py`の既定値を使用します。Cloud Runでは明示的な保存先を環境変数で指定してください。

## Docker Composeで実行

```bash
docker compose build
docker compose run --rm scraper champion
docker compose run --rm scraper patch
docker compose run --rm scraper ai
```

`.env`はCompose実行時に読み込まれます。

## Google Cloud実行

Cloud Run Jobsでは次のように実行します。

```powershell
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=champion --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=patch --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=ai --wait
```

現在の実行モードや自動化状況は[CLOUD_RUN.md](CLOUD_RUN.md)、進捗は[todo.md](todo.md)、障害記録は[error.md](error.md)を参照してください。

## 注意事項

- 外部サイトのHTML構造や公開データAPIに依存するため、取得処理が変わる可能性があります。
- R2認証情報とGemini APIキーはSecret Managerまたはローカルの`.env`で管理します。
- Champion、Patch、AIジョブは同時実行せず、データ依存関係のある順番で実行します。
- `.env`やAPIキーをGitへコミットしないでください。
