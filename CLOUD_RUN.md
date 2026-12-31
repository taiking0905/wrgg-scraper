# Google Cloud運用ガイド

## 1. 全体の流れ

```text
現在の手動フロー

ローカルまたはgcloud
  -> Cloud Run Jobを起動
  -> champion / patch / aiを実行
  -> R2へdata/を保存

目標の自動フロー

GitHubへPush
  -> Cloud Build Trigger
  -> Dockerイメージをビルド
  -> Artifact RegistryへPush
  -> Cloud Run Jobのイメージを更新

Cloud Scheduler
  -> Cloud Run Jobを定期起動
  -> champion / patch / aiを実行
  -> R2へdata/を保存
```

Cloud Buildとジョブ実行は別の仕組みです。

- Cloud Build：Pushされたコードをビルドし、ジョブのイメージを更新
- Cloud Run Jobs：スクレイピング処理を実行
- Cloud Scheduler：ジョブを定期的に起動
- Cloudflare R2：スクレイピング結果と履歴データを保存

## 2. 現在の構成

| 項目 | 設定 |
| --- | --- |
| GCPプロジェクト | `wrgg-scraper` |
| リージョン | `europe-west1` |
| Cloud Run Job | `wrgg-scraper` |
| Artifact Registryイメージ | `europe-west1-docker.pkg.dev/wrgg-scraper/cloud-run-source-deploy/wrgg-scraper/wrgg-scraper` |
| Job実行サービスアカウント | `wrgg-scraper-job@wrgg-scraper.iam.gserviceaccount.com` |
| ビルド用サービスアカウント | `wrgg-scraper@wrgg-scraper.iam.gserviceaccount.com` |
| Dockerイメージ | `python:3.12-slim` |
| Docker最適化 | `--no-cache-dir`、`--no-install-recommends`、`.dockerignore` |
| データ保存先 | Cloudflare R2 |

## 3. 実行モード

同じジョブをモード引数で実行します。

| モード | 処理 |
| --- | --- |
| `champion` | チャンピオン一覧と統計データを収集 |
| `patch` | パッチ情報とチャンピオンレーンを収集 |
| `ai` | 差分データからGeminiの分析結果を生成 |

## 4. 手動ジョブ実行

実行完了まで待つ場合は`--wait`を付けます。

```powershell
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=champion --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=patch --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=ai --wait
```

Champion、Patch、AIはR2を共有するため、原則として順番に実行します。

## 5. 実行状態の確認

ジョブ実行履歴を確認します。

```powershell
gcloud run jobs executions list wrgg-scraper --region=europe-west1 --limit=10
```

ジョブログを確認します。

```powershell
gcloud logging read 'resource.type="cloud_run_job" AND resource.labels.job_name="wrgg-scraper"' --project=wrgg-scraper --limit=100 --order=desc --format="table(timestamp,severity,textPayload)"
```

## 6. cloudbuild.yaml

[cloudbuild.yaml](cloudbuild.yaml)は次を実行します。

1. コミットハッシュ付きでDockerイメージをビルド
2. Artifact RegistryへPush
3. `wrgg-scraper`ジョブのイメージを更新

手動実行:

```powershell
gcloud builds submit --config=cloudbuild.yaml .
```

この設定はジョブを起動せず、ジョブが参照するイメージだけを更新します。実行モードはジョブ起動時の`--args`で指定します。

## 7. 自動化の残作業

- GitHubリポジトリへCloud Build Triggerを接続
- `main`ブランチへのPushでビルドを起動
- Trigger実行でジョブイメージが更新されることを確認
- Scheduler実行用サービスアカウントと権限を設定
- Champion、Patch、AIジョブを順番にスケジュール
- ジョブ失敗時の通知を設定

## 8. 現在の進捗

完了:

- Cloud Run Job `wrgg-scraper`を作成
- Secret Managerを設定
- Dockerイメージをビルド・登録
- Docker子プロセスから`config.py`を検出できるよう修正
- Champion、Patch、AIジョブを手動実行して正常終了
- R2へのアップロードを完了
- `cloudbuild.yaml`でJobイメージ更新へ修正
- `python:3.12-slim`へ変更
- pipキャッシュとapt推奨パッケージを除外
- `.dockerignore`を追加

未完了:

- GitHub PushからCloud Buildを自動実行
- Cloud Build Triggerの設定
- Cloud Schedulerによる定期実行
- ジョブの順番制御
- ジョブ失敗時の通知

進捗管理は[todo.md](todo.md)を参照してください。
