# arkr.link

Short, memorable links for Arokrit Labs

### Local Preview

Plain HTML and CSS with Apache redirects configured in `.htaccess`.
The 404 page mirrors the arokrit.org 404, including the light/dark theme
toggle in `theme.js`.

Run `python3 preview.py` and open http://localhost:8000/.
The local preview serves the static front page and 404 page; redirects require
Apache/Hostinger and are not emulated by `preview.py`.

### Deployment

Push to `main` with `[deploy]` in the latest commit message, or run **Deploy
arkr.link** manually with `DEPLOY`. Set repository secrets `DEPLOY_HOST`,
`DEPLOY_PORT`, `DEPLOY_USER`, `DEPLOY_WEB_ROOT` (arkr.link's `public_html`),
`DEPLOY_SSH_KEY`, and `DEPLOY_KNOWN_HOSTS`. Verified deployments clean sibling
`.static-release-*` directories after five minutes; manual cleanup is also
available in Actions.
