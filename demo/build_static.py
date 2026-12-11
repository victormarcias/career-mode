#!/usr/bin/env python3
"""Builds the static demo for GitHub Pages: the app's own front end, with the invented
data saved as files.
    python demo/build_static.py [OUT]      OUT defaults to demo/dist
Pages serves files only, so there is no server behind the demo. This script runs the
real app once, in this process, on the invented data (make_demo.py), and saves what its
GET routes answer. In the browser, demo-shim.js answers the page's requests from those
files instead of a server, and refuses every write: the demo is read-only.
The data is always made for the same day (REFERENCE_DAY), so the build gives the same
files on any day. The shim moves every event by the days between that day and the
visitor's today, so the dates always look current.
"""

import datetime as dt
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(HERE))

import cli  # noqa: E402
import make_demo  # noqa: E402
from app.main import create_app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

# A Wednesday: some of the week has happened and some is still ahead (the upcoming
# interviews), and a seed puts every event type in its week. Never today: make_demo
# finds no such seed on Mondays and Tuesdays.
REFERENCE_DAY = dt.date(2026, 1, 14)


def build(out):
    out = Path(out)
    work = Path(tempfile.mkdtemp(prefix="career-mode-demo-"))
    try:
        seed, companies, events = make_demo.make(REFERENCE_DAY)
        make_demo.write(work, companies, events)
        cli.main(["import", str(work), "--db", str(work / "demo.db")])
        app = create_app(
            work / "demo.db", env_path=work / "demo.env", profile_dir=HERE / "profile"
        )
        with TestClient(app, base_url="http://localhost") as client:

            def get(path):
                response = client.get(path)
                response.raise_for_status()
                return response

            data = {
                "referenceDay": REFERENCE_DAY.isoformat(),
                "events": get("/api/events").json(),
                "companies": get("/api/companies").json(),
                "env": get("/api/settings/env").json(),
                "photo": get("/api/settings/photo").json(),
                "version": get("/api/version").json(),
            }
            files = {
                "demo-data/outreach.md": get("/outreach.md").content,
                "demo-data/profile.md": get("/profile.md").content,
                "profile-files/photo": get(
                    "/profile-files/photo"
                ).content,  # Settings shows it as <img src>
            }
    finally:
        shutil.rmtree(work, ignore_errors=True)

    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "public", out)
    shutil.copy(HERE / "static" / "demo-shim.js", out / "demo-shim.js")
    (out / "demo-data").mkdir()
    (out / "demo-data" / "data.json").write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf-8"
    )
    for name, content in files.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (out / ".nojekyll").write_text("")

    # the shim is a classic script, so it runs before the app's module scripts, which
    # are deferred
    index = out / "index.html"
    html = index.read_text(encoding="utf-8")
    anchor = '<script type="module" src="js/main.js"></script>'
    if anchor not in html:
        sys.exit(
            "index.html no longer loads js/main.js as expected: update build_static.py."
        )
    index.write_text(
        html.replace(anchor, '<script src="demo-shim.js"></script>\n  ' + anchor),
        encoding="utf-8",
    )
    print(
        "Static demo (data of %s, seed %d): %d companies, %d events, in %s"
        % (REFERENCE_DAY, seed, len(data["companies"]), len(data["events"]), out)
    )


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else HERE / "dist")
