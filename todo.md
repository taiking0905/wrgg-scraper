# WR.GG Cloud Run移行 TODO

## 目標
Google Cloudでスクレイパーを定期実行し、最新データの取得・保存と単体テストまで完了させる。

## 1. 基盤構築

- [x] Cloud Run Jobsの構築
- [x] Secret Managerの設定
- [x] Dockerイメージのビルド・登録

Job名：`wrgg-scraper`  
リージョン：`europe-west1`

## 2. championの動作確認

- [ ] championの正常実行
- [ ] 最新データの取得確認
- [ ] R2への保存確認
- [ ] 既存データとの整合性確認

**実行コマンド**
```bash
gcloud run jobs execute wrgg-scraper \
  --region=europe-west1 \
  --args=champion \
  --wait
```

**ログ確認**
```bash
gcloud logging read \
  'resource.type="cloud_run_job" AND resource.labels.job_name="wrgg-scraper"' \
  --project=wrgg-scraper \
  --limit=100 \
  --order=desc \
  --format="table(timestamp,severity,textPayload)"
```

## 3. patch / aiの動作確認

- [ ] patchの実行・保存確認
- [ ] aiの実行・保存確認

```bash
gcloud run jobs execute wrgg-scraper \
  --region=europe-west1 \
  --args=patch \
  --wait
```

```bash
gcloud run jobs execute wrgg-scraper \
  --region=europe-west1 \
  --args=ai \
  --wait
```

## 4. 単体テスト

- [ ] テスト対象の整理
- [ ] データ取得処理のテスト
- [ ] データ加工・集計処理のテスト
- [ ] JSON出力のテスト
- [ ] R2連携処理のテスト
- [ ] 異常系のテスト

※テストフレームワークは既存構成を確認して決定する。

## 5. Cloud Buildの自動化

- [ ] cloudbuild.yamlの整理
- [ ] Dockerイメージのビルド・Push
- [ ] Cloud Run Jobsのイメージ更新
- [ ] GitHub Pushによる自動実行確認

**手動ビルドコマンド**
```bash
gcloud builds submit \
  --tag=europe-west1-docker.pkg.dev/wrgg-scraper/cloud-run-source-deploy/wrgg-scraper:latest \
  .
```

## 6. Cloud Schedulerの設定

- [ ] Scheduler用の認証・権限設定
- [ ] championの定期実行
- [ ] aiの定期実行
- [ ] Schedulerの動作確認

| 処理 | スケジュール |
|---|---|
| champion | 火・木・土 9:00 |
| ai | 火・木・土 10:00 |
| patch | パッチ更新時 |

タイムゾーン：`Asia/Tokyo`

## 完了条件

- Google Cloud上で全処理が正常終了する
- 最新データがR2に保存される
- 既存データとの整合性が確認できる
- 単体テストが成功する
- Cloud Schedulerによる定期実行が成功する