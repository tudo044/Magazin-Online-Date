import zipfile
from pathlib import Path
from urllib.request import urlretrieve

DATASET_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EXCEL_NAME = "online_retail_II.xlsx"


def download_dataset(data_dir=DATA_DIR):
    data_dir.mkdir(exist_ok=True)
    excel_path = data_dir / EXCEL_NAME
    if excel_path.exists():
        print(f"Already present: {excel_path}")
        return excel_path
    zip_path = data_dir / "online_retail_ii.zip"
    print(f"Downloading {DATASET_URL}")
    urlretrieve(DATASET_URL, zip_path)
    extract_excel(zip_path, data_dir)
    zip_path.unlink()
    print(f"Saved: {excel_path}")
    return excel_path


def extract_excel(zip_path, data_dir):
    with zipfile.ZipFile(zip_path) as archive:
        member = next(name for name in archive.namelist() if name.endswith(EXCEL_NAME))
        (data_dir / EXCEL_NAME).write_bytes(archive.read(member))


if __name__ == "__main__":
    download_dataset()
