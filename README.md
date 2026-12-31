# arkr.link

Short, memorable links for Arokrit Labs. Redirects are configured in `.htaccess`;
unknown paths redirect to the 404 page on arokrit.org.

### Preview

Run `python3 preview.py` and open http://localhost:8000/. Apache redirects are
not emulated locally.

After changing `styles.css`, update its version query in `index.html` to bypass
browser caches.

### Deployment

Push to `main` with `[deploy]` in the latest commit message, or run **Deploy
arkr.link** manually with `DEPLOY`. Required secrets: `DEPLOY_HOST`, `DEPLOY_PORT`,
`DEPLOY_USER`, `DEPLOY_WEB_ROOT` (arkr.link's `public_html`), `DEPLOY_SSH_KEY`,
and `DEPLOY_KNOWN_HOSTS`. Old releases are cleaned five minutes after verification;
manual cleanup is also available in Actions.
