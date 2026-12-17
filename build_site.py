import os
import shutil
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
API_URL_PLACEHOLDER = "__PORTFOLIO_API_URL__"


def main():
    api_url = os.getenv("API_URL", "").strip().rstrip("/")
    parsed_url = urlparse(api_url)
    if parsed_url.scheme != "https" or not parsed_url.netloc:
        raise SystemExit("Set API_URL to the deployed HTTPS backend URL.")

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    if API_URL_PLACEHOLDER not in html:
        raise SystemExit("The API URL placeholder is missing from index.html.")
    (DIST / "index.html").parent.mkdir(parents=True, exist_ok=True)
    (DIST / "index.html").write_text(
        html.replace(API_URL_PLACEHOLDER, api_url),
        encoding="utf-8",
    )
    shutil.copytree(ROOT / "cv", DIST / "cv", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
