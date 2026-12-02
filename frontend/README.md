# CrashLab frontend

Use Node 22.12+ and the committed npm lockfile.

```sh
cd frontend
npm ci
npm start
```

Open http://127.0.0.1:4200. Angular's development server forwards `/api` to
http://127.0.0.1:8090. To make a production bundle run `npm run build`. The
Compose image serves the bundle and forwards same-origin API and SSE requests
through Nginx.

The browser smoke script uses a real API, PostgreSQL queue, and worker. With
the stack running and Playwright installed, run from the root.

```sh
python frontend/tests/smoke.py
```

Set `CRASHLAB_CHROMIUM` to an installed Chromium binary if using a system browser.
Set `CRASHLAB_WEB_URL` to the test stack URL if its port differs.
