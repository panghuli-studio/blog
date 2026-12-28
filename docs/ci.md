# Continuous integration

Pull-request updates cancel obsolete validation runs. Runs on integration branches
and release operations finish normally. The required `check` job runs `make check`, syntax
checks and `npm run build` on PRs and manual dispatch. Browser tests run only
during local development with `npm test`. Public repository jobs use standard GitHub-hosted runners;
private jobs keep their organization runner configuration.

Upstream version checks run weekly and remain available by manual dispatch.
