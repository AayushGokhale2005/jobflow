# Make JobFlow work (Cloudflare + WorkOS)

Public link for this session:

**https://vital-name-violations-rounds.trycloudflare.com**

Login page: https://vital-name-violations-rounds.trycloudflare.com/login

## 1. WorkOS Dashboard (required for Google login)

1. Open [WorkOS Dashboard](https://dashboard.workos.com/) → **Applications** → your app → **Redirects**
2. Add this exact redirect URI:

```
https://vital-name-violations-rounds.trycloudflare.com/backend/api/v1/auth/workos/callback
```

3. Enable **Google OAuth** for this environment (Connections / Auth methods)
4. If the OAuth consent app is in Testing, add your Google account as a test user

## 2. Sign in

1. Open https://vital-name-violations-rounds.trycloudflare.com/login
2. Click **Continue with Google**
3. Finish Google consent → you land in JobFlow

Email/password still works if needed:
- `aayush@gmail.com` / `jobflow123`

## 3. Ollama (AI cover letters)

1. Get a key at https://ollama.com/settings/keys
2. In JobFlow → **Settings** → paste the key → Save

## 4. Optional later: Gmail job emails

Needs a Google Cloud OAuth client with Gmail API + redirect:

```
https://vital-name-violations-rounds.trycloudflare.com/backend/api/v1/gmail/callback
```

Then **Emails** → Connect Gmail with Google.

## Notes

- This is a **free Cloudflare Quick Tunnel**. The hostname changes if the tunnel restarts.
- After a new tunnel URL, re-run `./scripts/access-via-cloudflare.sh`, restart the API, and update the WorkOS redirect URI to the new hostname.
- Jobs already sync autonomously (bootstrap on API start + hourly Celery Beat).
