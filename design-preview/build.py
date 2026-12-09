"""Build a local comparison page without overwriting the live homepage."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "content" / "template.html"
OUTPUT = ROOT / "design-preview.html"
PREVIEW_ASSETS = (
    '    <link rel="stylesheet" href="design-preview/switcher.css">\n'
    '    <script src="design-preview/switcher.js"></script>\n'
)


def main():
    # The existing compiler writes index.html to its working directory.
    with TemporaryDirectory(prefix="homepage-preview-") as build:
        workspace = Path(build)
        (workspace / "content").symlink_to(ROOT / "content", target_is_directory=True)
        subprocess.run(
            [sys.executable, str(ROOT / "compile_page.py"), str(TEMPLATE)],
            cwd=workspace,
            check=True,
        )
        html = (workspace / "index.html").read_text(encoding="utf-8")
        OUTPUT.write_text(html.replace("  </head>", PREVIEW_ASSETS + "  </head>", 1), encoding="utf-8")
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    main()
