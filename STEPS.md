# Make JobFlow work (Cloudflare + WorkOS) — updated

Public link for this session (new code: search + Apply wizard):

**https://cathedral-desired-questionnaire-bibliographic.trycloudflare.com**

- Login: https://cathedral-desired-questionnaire-bibliographic.trycloudflare.com/login  
- Search: https://cathedral-desired-questionnaire-bibliographic.trycloudflare.com/search  

## 1. Update WorkOS redirect (required — URL changed)

WorkOS Dashboard → Applications → Redirects → add:

```
https://cathedral-desired-questionnaire-bibliographic.trycloudflare.com/backend/api/v1/auth/workos/callback
```

(You can remove the old `vital-name-…` redirect.)

## 2. Use the app

1. Open the login link → **Continue with Google** (or `aayush@gmail.com` / `jobflow123`)
2. **Settings** → paste Ollama Cloud API key
3. **Search** for a role → **Apply**
4. Pick/upload resume → generate cover letter → approve → open job form → **I submitted**

## Notes

Quick Tunnel hostnames change when the tunnel restarts. After a new tunnel, update the WorkOS redirect URI again.
