"""Upload the design-study dataset to Hugging Face."""

from __future__ import annotations

from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parent
TOKEN = Path.home() / ".cache" / "huggingface" / "token"
REPO = "punyajain/inspection-robots"


def main() -> None:
    token = TOKEN.read_text(encoding="utf-8").strip()
    api = HfApi(token=token)
    api.create_repo(REPO, repo_type="dataset", exist_ok=True, private=False)
    uploads = [
        (ROOT / "huggingface" / "README.md", "README.md"),
        (ROOT / "papers" / "inspection-robots-design-study.pdf", "inspection-robots-design-study.pdf"),
        (ROOT / "papers" / "manufacturing-route.pdf", "manufacturing-route.pdf"),
        (ROOT / "papers" / "engineering-calculations.pdf", "engineering-calculations.pdf"),
        (ROOT / "papers" / "operations-and-validation.pdf", "operations-and-validation.pdf"),
        (ROOT / "Inspection-Robot-Challenges.md", "Inspection-Robot-Challenges.md"),
        (ROOT / "Inspection-Robot-Expansion.md", "Inspection-Robot-Expansion.md"),
        (ROOT / "software" / "examples" / "survey.json", "simulated-survey.json"),
        (ROOT / "cad" / "out" / "manifest.json", "manifest.json"),
        (Path(r"D:\Inspection-Robots-Complete.zip"), "Inspection-Robots-Complete.zip"),
    ]
    for src, dest in uploads:
        api.upload_file(
            path_or_fileobj=str(src),
            path_in_repo=dest,
            repo_id=REPO,
            repo_type="dataset",
        )
        print("uploaded", dest)
    print("https://huggingface.co/datasets/" + REPO)


if __name__ == "__main__":
    main()
