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

## 現状

- R2からのデータダウンロードは成功。
- `main.py` の起動は成功。
- `champion_scraper.py` の実行時にインポートエラーが発生。
- 根本原因は未確定。Cloud RunのPython検索パスやDockerイメージ内のファイル配置を確認する必要がある。

## 対応方針

Cloud Run環境でプロジェクト直下をPythonのモジュール検索パスに含める方法を確認する。