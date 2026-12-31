import os
import time
import hashlib
import boto3
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from config import DATA_DIR

load_dotenv()

BUCKET = os.getenv("R2_BUCKET")
R2_BASELINE_HASHES = {}


def file_sha256(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


R2_SCOPES = {
    "champion": {
        "download": (
            "data/champions.json",
            "data/id_map.json",
            "data/wr_exclusive.json",
            "data/patch_contents.json",
            "data/champion_data/",
            "data/champion_images/",
        ),
        "upload": (
            "champions.json",
            "all_champion_data.json",
            "champion_data",
            "champion_images",
            "AI",
        ),
    },
    "patch": {
        "download": (
            "data/champions.json",
            "data/id_map.json",
            "data/wr_exclusive.json",
            "data/champion_data/",
            "data/champion_images/",
            "data/patch_notes.json",
            "data/patch_contents.json",
        ),
        "upload": (
            "champions.json",
            "patch_notes.json",
            "patch_contents.json",
            "champion_data",
            "champion_images",
        ),
    },
    "ai": {
        "download": (
            "data/champions.json",
            "data/AI/diff_input.json",
        ),
        "upload": (
            "output_ai.csv",
            "output_ai.json",
        ),
    },
}

s3 = boto3.client(
    "s3",
    endpoint_url=f"https://{os.getenv('R2_ACCOUNT_ID')}.r2.cloudflarestorage.com",
    aws_access_key_id=os.getenv("R2_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("R2_SECRET_KEY"),
    region_name="auto"
)


def sync_from_r2(mode=None):
    """
    指定モードに必要なR2(data/)データだけをDATA_DIRへダウンロードする。
    """
    print("[R2] Download Start")
    download_started = time.monotonic()
    R2_BASELINE_HASHES.clear()

    os.makedirs(DATA_DIR, exist_ok=True)

    if mode is not None:
        if mode not in R2_SCOPES:
            raise ValueError(f"unknown R2 sync mode: {mode}")
        prefixes = R2_SCOPES[mode]["download"]
    else:
        prefixes = ("data/",)

    downloaded_keys = set()

    for prefix in prefixes:
        response = s3.list_objects_v2(Bucket=BUCKET, Prefix=prefix)

        for obj in response.get("Contents", []):
            key = obj["Key"]

            if key.endswith("/"):
                continue

            downloaded_keys.add(key)

    download_tasks = []

    for key in downloaded_keys:
        relative_key = key.removeprefix("data/")
        local_path = os.path.join(DATA_DIR, *relative_key.split("/"))
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        download_tasks.append((key, local_path))

    def download_file(task):
        key, local_path = task
        s3.download_file(BUCKET, key, local_path)

        relative_path = os.path.relpath(local_path, DATA_DIR).replace("\\", "/")
        R2_BASELINE_HASHES[relative_path] = file_sha256(local_path)

    if download_tasks:
        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(download_file, download_tasks))

    if not downloaded_keys:
        print("[R2] 対象データがありません")

    elapsed = time.monotonic() - download_started
    print(f"[R2] Download Complete count={len(downloaded_keys)} elapsed={elapsed:.2f}s")


def sync_to_r2(mode=None):
    """
    指定モードで更新したDATA_DIRのデータだけをR2(data/)へアップロードする。
    """
    print("[R2] Upload Start")
    upload_started = time.monotonic()

    if mode is not None:
        if mode not in R2_SCOPES:
            raise ValueError(f"unknown R2 sync mode: {mode}")
        targets = R2_SCOPES[mode]["upload"]
    else:
        targets = (None,)

    uploaded_files = set()
    upload_tasks = []

    for target in targets:
        if target is None:
            local_targets = (DATA_DIR,)
        else:
            local_targets = (os.path.join(DATA_DIR, *target.split("/")),)

        for local_target in local_targets:
            if os.path.isfile(local_target):
                relative_path = os.path.relpath(local_target, DATA_DIR).replace("\\", "/")
                files = ((local_target, relative_path),)
            elif os.path.isdir(local_target):
                files = []
                for root, dirs, names in os.walk(local_target):
                    for name in names:
                        local_path = os.path.join(root, name)
                        relative_path = os.path.relpath(local_path, DATA_DIR).replace("\\", "/")
                        files.append((local_path, relative_path))
            else:
                continue

            for local_path, relative_path in files:
                if relative_path in uploaded_files:
                    continue

                current_hash = file_sha256(local_path)
                baseline_hash = R2_BASELINE_HASHES.get(relative_path)

                if baseline_hash is not None and current_hash == baseline_hash:
                    continue

                upload_tasks.append((local_path, f"data/{relative_path}"))
                uploaded_files.add(relative_path)

    def upload_file(task):
        local_path, key = task
        s3.upload_file(local_path, BUCKET, key)

    if upload_tasks:
        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(upload_file, upload_tasks))

    elapsed = time.monotonic() - upload_started
    print(f"[R2] Upload Complete count={len(upload_tasks)} elapsed={elapsed:.2f}s")