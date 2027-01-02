# Championship pilot security and publication

Use non-sensitive material. This prototype has no accounts or per-user authorization.
Treat session IDs as private. Avoid shared browser profiles and private or signed URLs.
The privacy notice above the source controls describes storage and external processing.

## Public repository

[PUBLIC_FILES.txt](../PUBLIC_FILES.txt) lists individual paths for a minimal public
snapshot. It includes the existing public founder attribution and repository link.
Review the exact staged diff and secret scan before publication. Include the listed application modules,
test fixtures and scripts together. Keep raw evaluation logs private.
Keep databases, sidecars, local credentials and submission preparation outside the
snapshot. Git ignores apply to untracked files. The list does not remove other
already tracked project documents, change Git history or restrict what a push sends.
Review tracked documentation, skills and history separately before making any
existing private repository public. Preserve the stash and private working files.
Never serve the project root as a static directory.

## Network policy

The championship runs with no application environment variables or linked
groups. Leave BAKULI_ALLOW_URL_IMPORT unset. POST /api/materials/url rejects
valid requests with 403 before URL parsing by the downloader, DNS or network
access. Both manual import and discovery page saving are unavailable.
Discovery sends a query to the fixed arXiv endpoint and allows saving returned
summaries. External links open in the browser. The gate applies to server-side
page import. Only an operator setting BAKULI_ALLOW_URL_IMPORT=1 reopens it.
Do not enable it without verified egress restrictions.

### Dormant page downloader and search safeguards

The URL and discovery page import paths share the same download code. It accepts
public HTTP on port 80 and HTTPS on 443. It rejects credentials, mixed public and
non-public DNS answers, non-public addresses, transition ranges and HTTPS downgrades.
Each of up to three redirects gets a fresh check. The client connects to a validated
numeric address, retains the original Host and TLS certificate name, and ignores
environment proxies. It tries at most two addresses per hop. The download deadline
is 20 seconds including DNS, with a 4-second connection and 8-second I/O timeout.
HTML and plain text are supported. Compression-only sites, alternate ports, large
pages or sites that block direct fetching may require a text upload instead.

Search queries go to fixed arXiv or Brave HTTPS endpoints with redirects disabled
and a 15-second deadline. Both study downloads and search responses request identity
encoding, reject compressed responses and allow at most 5,000,000 bytes.
The application cannot determine whether an operator routes a public address to
internal infrastructure. Enforce outbound network rules for private ranges, metadata,
internal services and sensitive public addresses. The default backend gate stays closed until those guarantees are verified. Direct study downloads
do not use a required corporate proxy. Verify these controls on the intended host.

## Capacity and manual settings

| Scope | Pilot setting |
| --- | --- |
| All POSTs | 40 per client address and 120 total in a rolling minute per process. Four simultaneous requests per process. |
| Rejection | 429 with a 60-second retry interval for rate limits, 503 with 5 seconds for capacity, 413 for oversized bodies, 408 for a body read over 30 seconds. |
| Upload | 5,000,000 file bytes plus 65,536 bytes of multipart overhead. Up to 500 pages, 12 megapixels per image and 200,000 extracted characters. OCR subprocess timeout of 30 seconds. |
| JSON bodies | 2,500,000 bytes for restore, 160,000 for recall answers, 32,768 for other POSTs. Existing question and answer field limits still apply. |
| AI and MCP | Each explanation or quiz model request has a 45-second deadline. Recall has 60 seconds. MCP has 30 seconds per call. A complete activity can involve multiple calls. |

- Use a single event loop per worker. Workers and replicas have independent counters
  that reset on restart. The middleware only uses the ASGI client address. Configure
  trusted proxy addresses explicitly. Shared addresses can exhaust the same allowance.
  Enforce distributed quotas, connection limits, TLS and body limits at the gateway.
- Give the pilot separate provider credentials in the host's secret manager. Set
  provider quotas, usage alerts and spending caps where supported. Rate limits do
  not impose a currency ceiling. Leave optional paid services unset until configured.
- Default MCP transport is local stdio. Only set AURA_MCP_URL to a protected,
  operator-controlled HTTPS service with its own limits. The FastAPI middleware
  cannot limit direct requests to a separately exposed MCP server. Keep Ollama private.
  BAKULI_RECALL_MODEL selects a model on the application host's loopback interface.
- Limit host memory, CPU, disk and request duration. Parsing a compact PDF or HTML
  page can consume much more memory than its file size. Offloading extraction
  keeps the event loop available but does not isolate the parser or forcibly
  terminate it. Monitor storage growth. SQLite expiry is lazy, not scheduled erasure.
- Restrict access to logs, disable verbose HTTP client logging and avoid retaining
  search terms, document URLs or learner input. Review provider retention policies.
- Before enabling public traffic, run the tests on the deployment Python version
  and rehearse approved public pages, uploads and the full study flow on staging.
  Check Tesseract availability for image OCR. Recheck TLS name handling after HTTP
  dependency upgrades. No database migration or new package is required.

## Release gate for Render

The [local baseline](PHASE2_EVALUATION.md) includes 27/27 security and privacy
checks. Hosted configuration and the current build still require verification.

| Checked into the project | Check in hosting or provider settings |
| --- | --- |
| .python-version selects 3.13. Python 3.13.16 passed locally. | Verify effective patch and any PYTHON_VERSION override in build logs. |
| render.yaml requests a free Python web service, pip install -r requirements.txt and uvicorn bakuli.app:app --host 0.0.0.0 --port $PORT | Confirm actual service, linked repository, branch, build, startup and auto-deploy policy before pushing. |
| GET /api/health returns 200 with process status | Set the health path. Separately verify SQLite, stdio MCP subprocesses, OCR and any approved provider. |
| Uvicorn defaults to loopback proxy trust in the pinned version | Verify the actual peer chain and trusted header handling. Restrict FORWARDED_ALLOW_IPS to verified immediate proxies and trusted intermediaries. Never guess ranges or trust every sender. Use two distinct networks to verify separate counters in staging. |
| AURA_DATA_PATH defaults to data/mimi.sqlite3 | Free storage is ephemeral. Restart, redeploy or spin-down can lose sessions earlier than 24 hours. Use non-sensitive pilot data only. |
| Local MCP uses the running Python interpreter | Leave AURA_MCP_URL unset. Confirm process spawning and memory capacity. BRAVE_SEARCH_API_KEY is read inside the tool process and the default stdio environment does not forward it. Expect arXiv and curated fallback. |
| Optional OPENAI_API_KEY and AURA_MODEL, default gpt-4o-mini | Leave keys and model overrides unset. No inference services for this release. Defer model evaluation until after submission. |
| Public web validation and per-process limits | Verify network egress policy or block URL imports at an enforced boundary. Confirm no direct origin bypass. Neither gateway enforcement nor per-service firewall availability is established here. |

A shared proxy address can pool learners into one quota. Excessive trust can
let untrusted headers defeat per-client limits. The release blueprint supplies
no explicit trusted proxy ranges, currency limit, distributed quota or network
firewall. The controlled evaluation's output caps do not apply to pilot traffic.

See [Render Python versions](https://render.com/docs/python-version),
[free service limits](https://render.com/docs/free),
[health checks](https://render.com/docs/health-checks),
[deployments](https://render.com/docs/deploys) and
[OpenAI project limits](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform).


## Jury deployment decision

The founder confirms a Free web service with automatic deployment off, no
direct variables and no linked groups. The service dashboard determines the
actual repository and branch. A blueprint in the public repository is not a
deployment instruction. Keep the existing start command and default loopback
proxy trust. Trusted Render ingress addresses and outbound deny rules are
unverified. Do not trust all forwarded headers. Assume requests may share a
client quota even though a process-wide ceiling remains. Use one worker and
check rate-limit responses during a small jury rehearsal. Do not claim unique
per-learner quotas. Check the workspace's included hours, build and bandwidth
allowances and billing settings before release. No paid inference does not
guarantee that hosting overages are impossible. Keep URL import disabled,
use only synthetic or non-sensitive data and pause access on unexpected traffic.
