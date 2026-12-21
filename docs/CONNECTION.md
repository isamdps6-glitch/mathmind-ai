# Server wake-up and reconnection

The production frontend is a public Render static site. Visitors can open its
URL from LinkedIn without a Render account or an open dashboard. The free API
can sleep after 15 minutes without inbound traffic; waking may take about a
minute. See [Render's free-service documentation](https://render.com/docs/free#spinning-down-on-idle).

The first visit checks the anonymous `/api/health` endpoint before restoring a
session or displaying the account form. A slow connection shows a branded,
accessible waiting screen. Health requests have 10-second abort timeouts and
three-second delays between attempts, within a 90-second overall window.
Offline or prolonged failures show a retry control. Returning online also
starts a fresh check. The message says the server *may* be waking, because
network or service failures can have other causes.

Later API actions reuse health checks for 30 seconds. Concurrent requests share
one check. During reconnection, existing pages remain mounted, answers stay on
screen, and test deadlines continue to run. No live failure enables demo data.

Only safe GET/HEAD reads may be replayed once after a network failure or HTTP
502/503/504, following a fresh health check. POST, PUT, PATCH and DELETE are
never replayed: a failed response does not prove the original write failed.
Authentication, validation and rate-limit failures are returned normally. The
health probe carries no student credential, identifiers or answer payloads.

This improves the waiting experience; it does not eliminate Render's cold
start, provide an uptime guarantee, ping the server continuously or change
hosting charges. The production database, environment and model configuration
remain unchanged.

Run `npm run test:connection` for recovery, timeout, concurrency, offline,
cancelled-action and duplicate-write safeguards. CI runs these alongside the
backend matrix, frontend production build and staging Docker build.

[Deployed verification receipt](CONNECTION_VERIFICATION.json) records the tested
application revision, deployments and browser checks.
