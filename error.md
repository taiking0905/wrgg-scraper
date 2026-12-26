# Cloud Run実行エラーの原因

## 発生した問題

Cloud Run Jobsで `champion` モードを実行した際、以下のエラーが発生した。

```text
ModuleNotFoundError: No module named 'config'
```

## 原因

`scraper/champion_scraper.py` で、プロジェクト直下にある `config.py` をインポートできていない。

```python
from config import DATA_DIR
```

ローカル環境では `python main.py champion` で正常に動作するが、Cloud Run環境では子プロセス起動時のPythonモジュール検索パスが異なる可能性がある。

## 原因と対応

- R2からのデータダウンロードは成功。
- `main.py` の起動は成功。
- `python scraper/champion_scraper.py` の実行時は、スクリプトのある `scraper/` が Python のモジュール検索パスの先頭になる。
- そのため、プロジェクトルートの `config.py` が検索パスに含まれず、`from config import DATA_DIR` が失敗する。

Dockerfileで `PYTHONPATH=/app` を設定し、コンテナ内の子プロセスからもプロジェクトルートを検索できるようにする。