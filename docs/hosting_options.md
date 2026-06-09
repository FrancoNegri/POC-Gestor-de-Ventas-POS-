# Hosting Options

## Recommended Setup (Free)

**Streamlit Community Cloud + Google Sheets — $0/month**

- Set the app to **Private** in the Streamlit dashboard
- Whitelist only the bakery owner's email — anyone else gets blocked
- Use Google Sheets as the data store via `gspread` (replaces SQLite)
- Keep the Google Sheet restricted (not publicly shared)

### Trade-offs vs SQLite

| | SQLite | Google Sheets |
|---|---|---|
| Speed | Instant | ~1–2s per read/write (API call) |
| Data limit | Effectively unlimited | 10M cells per sheet |
| Concurrent writes | Fine | Can conflict with simultaneous users |
| Backup | Manual | Google handles it, full history |
| Edit data directly | Need a DB viewer | Anyone can open the Sheet |

---

## Other Options

### Railway / Render — ~$5–10/month
- SQLite persists on a mounted volume
- Always-on, easy deploys from Git
- Railway free tier gives $5 credit/month (may cover light usage)

### VPS (Hetzner, DigitalOcean) — $4–6/month
- Full control, Docker Compose works out of the box
- Lowest long-term cost with most flexibility

---

## Notes

- No VPN support on Streamlit Community Cloud free tier, but private app + email whitelist gives equivalent protection for a small bakery
- The app is very lightweight (single Python process, no background workers) — 256MB RAM is enough under normal usage
- Refactoring from SQLite to Google Sheets is moderate effort: replace SQLAlchemy layer with `gspread` calls, store service account key as a Streamlit secret
