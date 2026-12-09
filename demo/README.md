# Demo

career-mode with invented data only: 50 companies (half in English, half in
Spanish), events of every type over the last two weeks and the coming days, and
an invented profile and messages (`demo/profile/`). Nothing of yours is read,
shown or sent.

## On GitHub Pages (static)

```sh
pip install -r demo/requirements.txt
python demo/build_static.py            # writes demo/dist (gitignored)
python -m http.server -d demo/dist 8335
```

Pages serves only files, so `build_static.py` runs the real app once, in its own
process, on the data from `make_demo.py`, and saves what its GET routes return
in `demo/dist/demo-data/`. In the browser, `static/demo-shim.js` (loaded before
the app) answers the page's API requests from those files:

- The demo is read-only: any write gets "This is a read-only demo."
- The data is always made for one fixed day (`REFERENCE_DAY`), so the build
  doesn't depend on the day it runs. The shim moves every event by the days from
  that day to the visitor's today, so the dates always look current.
- There's no live feed, Google Calendar sync or email, and the API docs link
  (`docs`) has nothing behind it.

`.github/workflows/demo.yml` builds and publishes it on every push to `develop`
that changes `demo/` or the workflow, and when it is run by hand (run it by hand
after a change to `public/` or `server/` that the demo should show).

## On your computer (with the server)

```sh
./demo/run-demo.sh         # http://localhost:8334, data made again from today
./demo/run-demo.sh stop
```

It uses its own database, profile and empty `.env` (`demo/data/`, gitignored),
never `data/`, `profile/` or `.env`. `make_demo.py` dates the data from today
and finds no seed that puts every event type in the current week on Mondays
and Tuesdays, so this one fails on those days; the static one doesn't.

`serve.py` and the `Dockerfile` are the older server-based public demo (Cloud
Run).
