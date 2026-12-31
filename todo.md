# WR.GG Cloud Run移行 TODO

## 進捗サマリー

- Cloud Run JobとSecret Managerは設定済み
- Champion、Patch、AIジョブは手動実行で正常終了済み
- R2へのアップロードも完了済み
- Dockerイメージ最適化も完了済み
- 残る主作業はCI/CD、定期実行、テスト、運用監視

## 1. 基盤構築

- [x] Cloud Run Job `wrgg-scraper` を作成
- [x] Secret Managerを設定
- [x] Dockerイメージをビルド・登録
- [x] `PYTHONPATH=/app`を設定

リージョン：`europe-west1`  
ジョブ名：`wrgg-scraper`

## 2. Dockerイメージ最適化

- [x] `python:3.12-slim`へ変更
- [x] Chromium・ChromeDriverをインストール
- [x] `pip install --no-cache-dir`を使用
- [x] aptを`--no-install-recommends`でインストール
- [x] aptリストを削除
- [x] `.dockerignore`を作成
- [x] Championモードの動作確認
- [x] Patchモードの動作確認
- [x] AIモードの動作確認
- [x] Cloud Run Jobsでの動作確認
- [ ] 最終イメージ容量の記録
- [ ] 最適化前後のイメージ容量比較

主な除外対象は`.git`、`.venv`、`__pycache__`、ローカルの`.env`、ローカルデータ、ログ、Markdown、Docker開発用ファイルです。

## 3. 手動ジョブ実行

- [x] Championモードを実行
- [x] Championモードが正常終了
- [x] ChampionデータをR2へ保存
- [x] Patchモードを実行
- [x] Patchモードが正常終了
- [x] PatchデータをR2へ保存
- [x] AIモードを実行
- [x] AIモードが正常終了
- [x] AIデータをR2へ保存
- [ ] 既存データとの整合性を継続確認

実行例:

```powershell
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=champion --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=patch --wait
gcloud run jobs execute wrgg-scraper --region=europe-west1 --args=ai --wait
```

## 4. Cloud Build

- [x] `cloudbuild.yaml`を作成
- [x] Dockerイメージをビルド
- [x] Artifact RegistryへPush
- [x] Cloud Run Jobのイメージ更新へ変更
- [ ] GitHubリポジトリへCloud Build Triggerを接続
- [ ] `main`ブランチへのPushでビルドを実行
- [ ] Trigger実行でジョブイメージが更新されることを確認
- [ ] CIビルド失敗時の通知方法を設定

ビルドの手動実行:

```powershell
gcloud builds submit --config=cloudbuild.yaml .
```

## 5. Cloud Scheduler

- [ ] Scheduler用の実行サービスアカウントを設定
- [ ] Cloud Run Job実行権限を付与
- [ ] Championジョブのスケジュールを設定
- [ ] Patchジョブのスケジュールを設定
- [ ] AIジョブのスケジュールを設定
- [ ] ジョブを順番に実行する連携方法を決定
- [ ] 各スケジュールの実行結果を確認

タイムゾーン：`Asia/Tokyo`

| モード | 予定 |
| --- | --- |
| Champion | 火・木・土 9:00 |
| AI | Champion完了後または火・木・土 10:00 |
| Patch | パッチ更新時 |

Champion・Patch・AIはR2を共有するため、同時実行せず順番に実行する構成を推奨します。

## 6. テスト

- [ ] テスト対象と実行コマンドを整理
- [ ] チャンピオンデータ取得テスト
- [ ] パッチデータ取得テスト
- [ ] 差分データ生成テスト
- [ ] JSON・CSV出力テスト
- [ ] R2同期テスト
- [ ] 異常系とタイムアウトテスト

## 7. 完了条件

- GitHubの`main`へPushするとイメージが更新される
- Cloud Schedulerからジョブが自動起動される
- Champion、Patch、AIが重複せず順番に完了する
- 最新データがR2へ保存される
- ログからジョブの成否を確認できる
- 手動実行に依存しない運用になっている

運用コマンドは[CLOUD_RUN.md](CLOUD_RUN.md)を参照してください。
