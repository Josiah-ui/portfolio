# Portfolio site and contact API

The portfolio is a static website. Its Flask API sends contact-form messages
to `CONTACT_EMAIL` using SMTP; no SQL database is required. SMTP credentials
must only be configured as backend environment variables and must never be
added to the site or committed to Git.

## Run locally

Create a local `.env` from the example, enter your settings, then start the
backend and website in two PowerShell terminals:

```powershell
Copy-Item .env.example .env
notepad .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

In the second terminal:

```powershell
.\.venv\Scripts\python.exe -m http.server 5500 --bind 127.0.0.1
```

Open `http://127.0.0.1:5500/`. Keep both terminals running. `index.html` uses
the local API automatically on localhost. Set `SITE_ORIGIN` in `.env` to the
exact website origin, `http://127.0.0.1:5500`.

For Gmail SMTP, use `smtp.gmail.com`, port `587`, and `starttls`. Enable
Google 2-Step Verification and create an App Password; put that in
`SMTP_PASSWORD` rather than your regular Gmail password. Use the sending
Gmail address for both `SMTP_USERNAME` and `MAIL_FROM`.

## Deploy to Netlify and Render

The project includes `netlify.toml` and `render.yaml` deployment configuration.
The Netlify build copies only `index.html` and `cv/` into `dist/`; it does not
publish backend code or `.env`.

1. Create a dedicated GitHub repository for this project and push the contents
   of this folder. Do not push the parent `C:\Users\PC` repository or `.env`.
2. In Render, create a new Blueprint from the dedicated repository and apply
   `render.yaml`. Set the prompted `SMTP_USERNAME`, `SMTP_PASSWORD`, `MAIL_FROM`,
   and `SITE_ORIGIN` values in Render's environment settings. Initially,
   `SITE_ORIGIN` can be set after Netlify gives you the site's URL.
3. After the Render API deploys, copy its public HTTPS service URL.
4. In Netlify, import the same GitHub repository. Set the environment variable
   `API_URL` to the Render URL (base URL only, no `/api` suffix), then deploy.
5. Copy the public Netlify URL and set Render's `SITE_ORIGIN` to that exact
   origin, then redeploy the Render service.

Render's health check is `/api/health`. Netlify requires `API_URL` at build
time; the build will fail rather than publish a site with an unconfigured
backend address. The Render API uses `waitress` and reads the platform's
`PORT` value.

## Contact endpoint

- `201`: The email was accepted by the SMTP server.
- `400`: The submitted name, email, or message is invalid.
- `502`: SMTP delivery failed.
- `503`: Required SMTP settings are missing or invalid.

Use the local tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```
