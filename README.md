# CTF set

Nine challenges on one site. Static pages in `public/`, a flag checker and the live PortalLogin target in `api/`, and the pwn server in `pwn-server/`.

No flags are stored in this repo. The real flags live only in Vercel environment variables (`FLAG_WEB01`, `FLAG_CRYPTO01`, `FLAG_FORENSICS01`, `FLAG_PWN01`, `FLAG_MISC01`, `FLAG_OSINT01` ... `FLAG_OSINT04`).

## 1. Push to GitHub

```bash
git init
git add .
git status
git commit -m "CTF set"
git branch -M main
git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
git push -u origin main
```

Run `git status` before committing and check that no writeup, `.env`, or answer file is listed.

## 2. Deploy on Vercel

1. Vercel dashboard > Add New > Project > import the repo.
2. Framework Preset: **Other**. Leave the build command empty. Deploy.

## 3. Add the flags

Project > Settings > Environment Variables. Paste your whole `.env` block into the first field, then save. Redeploy once (Deployments > ... > Redeploy), because env vars only apply to new deployments.

## 4. Put the pwn challenge online

Vercel cannot host raw TCP, so `pwn-server/` runs somewhere else (a VPS, Fly.io, Railway). On any machine with Docker:

```bash
cd pwn-server
docker build -t pwn01 .
docker run -d --name pwn01 --restart unless-stopped \
  --memory 128m --pids-limit 64 --cpus 0.5 \
  -p 1337:1337 -e FLAG='flag{YOUR_REAL_PWN_FLAG}' pwn01
```

Then:

1. Set the same flag as `FLAG_PWN01` in Vercel.
2. Put your server address in `public/config.js` (`pwnHost`), commit, and push.
3. Check it from another machine: `nc YOUR_HOST 1337`

## 5. Final check

Open the live site, solve each challenge once yourself, and make sure every flag shows "Correct".
