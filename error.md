# 障害記録：Cloud Runで`config.py`を検出できない

## 症状

ChampionモードのCloud Run Job実行時に、次のエラーが発生しました。

```text
ModuleNotFoundError: No module named 'config'
```

対象コード:

```python
from config import DATA_DIR
```

## 原因

Cloud Run Jobでは、R2からのダウンロードまでは正常に完了しましたが、子プロセスとして起動したスクレイパーがプロジェクトルートをモジュール検索パスに含めませんでした。

処理は次の流れです。

```text
main.py
  -> python scraper/champion_scraper.py
  -> scraper/champion_scraper.pyがconfigをインポート
  -> プロジェクトルートが検索対象外
  -> ModuleNotFoundError
```

ローカル実行ではリポジトリ構成と起動方法の違いにより問題が表面化しませんでした。

## 対応

`Dockerfile`にプロジェクトルートをPythonの検索パスへ追加しました。

```dockerfile
ENV PYTHONPATH=/app
```

コンテナ内の作業ディレクトリも`/app`です。

```dockerfile
WORKDIR /app
```

これにより、子プロセスからも`/app/config.py`を検出できます。

## 確認結果

- エラー発生時はR2からのダウンロードまで完了
- `PYTHONPATH=/app`を追加して再ビルド
- Cloud RunでChampion、Patch、AIジョブを手動実行
- 3モードとも正常終了
- R2へのアップロードも完了

## 再発防止

- Dockerイメージを変更した後は各モードを実行する
- モジュール検索の起点をテストする場合は、プロジェクトルートとスクリプト実行の両方を確認する
- 障害時はR2ダウンロード、モード処理、R2アップロードのどこで失敗したかをログで切り分ける

Cloud Runの実行手順は[CLOUD_RUN.md](CLOUD_RUN.md)、進捗は[todo.md](todo.md)を参照してください。
