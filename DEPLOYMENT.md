# CareerPilot AI — Production Deployment Guide

## Choose your stack (recommended: Vercel + Render + Supabase) — all free tiers

| Layer    | Platform   | What you get |
|----------|------------|--------------|
| Frontend | **Vercel** | React app, free SSL, auto CDN |
| Backend  | **Render** | FastAPI service + auto Postgres |
| Database | **Supabase** (or Render Postgres) | Managed PostgreSQL |

> Render's `render.yaml` in this repo auto-provisions the API **and** a Postgres DB (free plan). You do **not** need Supabase separately if you use the blueprint. Choose ONE database path:
> - **Simplest:** Render Postgres via `render.yaml` (one click, no extra account).
> - **Alternative:** Supabase Postgres — paste `supabase-setup.sql` into the Supabase SQL Editor and copy the connection string.

---

## Path A — Render blueprint (recommended, least steps)

### 1. Push to GitHub
```bash
cd /Users/arjunm/CareerPilot-AI
git init
git add .
git commit -m "CareerPilot AI production-ready"
git remote add origin https://github.com/<your-username>/CareerPilot-AI.git
git push -u origin main
```

### 2. Create on Render
1. Sign in at https://render.com
2. **New → Blueprint**
3. Connect the `CareerPilot-AI` repo
4. Render reads `render.yaml` → creates `careerpilot-backend` (web service) + `careerpilot-db` (Postgres)
5. `SECRET_KEY` is auto-generated. `DATABASE_URL` is wired from the DB.
6. Click **Apply**. Wait for the first deploy (FastAPI auto-creates tables on startup via `init_db()`).
7. Verify: open `https://careerpilot-backend.onrender.com/health` → `{"status": "healthy", ...}`

### 3. Frontend on Vercel
1. Sign in at https://vercel.com
2. **Add New → Project** → import `CareerPilot-AI`
3. **Root Directory:** `frontend`
4. **Framework:** Create React App (auto-detected)
5. **Environment Variables:**
   ```
   REACT_APP_API_URL=https://careerpilot-backend.onrender.com
   DISABLE_ESLINT_PLUGIN=true
   CI=false
   ```
6. Click **Deploy**. Vercel gives you `https://careerpilot-ai.vercel.app` (or similar).

### 4. Allow the frontend origin (CORS)
In Render → `careerpilot-backend` → **Environment**:
- Set `CORS_ORIGINS` to your exact Vercel URL, e.g. `["https://careerpilot-ai.vercel.app"]`
- Also add a trailing-slash-free custom domain here later if you attach one.

Redeploy backend (Render → Manual Deploy → Deploy latest commit) after changing env vars.

### 5. Test end-to-end (live)
- Register a new account on your Vercel URL
- Log in, upload `backend/test_upload.pdf`
- Confirm: View Analysis, Edit Profile, Job Matches (external Apply links), Skill Gap, Career Path, Settings
- Confirm re-upload **replaces** the old resume (backend auto-deletes previous resume + parsed data)

---

## Path B — Supabase database instead of Render Postgres

1. Create project at https://supabase.com → **Settings → Database → Connection string** (URI).
2. SQL Editor → paste and run `supabase-setup.sql` (creates `users`, `resumes`, `sessions` + policies). *(If you use Render Postgres, tables are created by SQLAlchemy `create_all` on boot; the SQL file is only needed for Supabase.)*
3. In Render → backend **Environment** → `DATABASE_URL` = the Supabase URI (use the **pooler** connection string, port 6543, and append `?sslmode=require` if required by your provider).
   - **Driver note:** the app uses the `psycopg2` dialect (`postgresql+psycopg2://...`). If your URI starts with `postgresql://`, the backend normalizes it — keep whichever form your platform provides and verify `/health` passes.
4. Deploy backend and frontend as in Path A, steps 2–5.

---

## Important production notes

- **Free-tier sleep:** Render free web services sleep after ~15 min idle; first request after wake takes ~30–60s. This is normal on the free plan.
- **Secrets:** Never commit `.env`. `SECRET_KEY` is generated/managed by Render. Rotate if leaked.
- **Uploads:** Resumes are written to the service's ephemeral disk (`uploads/`) and parsed data lives in Postgres. For real production, move files to S3/Supabase Storage.
- **CORS:** list exact frontend origins; do not use `*` with credentials.
- **Vercel env at build time:** `REACT_APP_API_URL` is baked into the React bundle at build — changing it requires a **redeploy** of the frontend.

## Rollback
- **Vercel:** Deployments tab → promote previous deployment.
- **Render:** Events tab → rollback to previous deploy.
