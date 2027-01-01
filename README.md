# SMS spam classifier

**[Live Demo](https://ishank-sms-classifier.vercel.app/)** · [Database health](https://ishank-sms-classifier.vercel.app/api/health)

The production client calls FastAPI on its own HTTPS origin. It reads the indexed trained model from an immutable SQLite database. The hosted release stores no submissions or predictions. Refresh the database by rebuilding the release when the source changes. No environment credentials are needed.

Install `requirements-api.txt`, run `python prepare_release.py ../server-release` with a new destination, then run `python -m uvicorn main:app` from that directory to preview. Deploy only that directory to the existing Vercel project. The database, client and API ship together.

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work in delivery order

1. Distinguish unsupported text from a valid negative classification.
2. Validate JSON and SQLite scorer parity before Vercel promotion.
3. Measure false positives, unsupported messages and API latency.
4. Collect aggregate corrections without retaining message text.

## Self-hosted service

The Python classifier receives the entered message. Use fictional text only. SQLite stores daily totals for up to 31 days. It does not store individual requests or responses.

Use Python 3.12. Run `python -m pip install -r requirements-api.txt`, then `python -m uvicorn service:app --no-access-log`. Visit [the client](http://127.0.0.1:8000/) and [database health](http://127.0.0.1:8000/api/health). The client uses same-origin API routes. It has no offline fallback.

For hosting, build `Dockerfile.service` and mount a writable persistent volume at `/data` owned by UID 10001. Set `APP_DB` to the database path and `PORT` to the listening port. Use HTTPS, enforce a request body limit and rate limits at the proxy, disable request body logging, and keep separate storage per environment. No credentials belong in client files.

## Legacy browser version and training notes

The former Pages address redirects to the hosted service. Run the older offline client locally from `web/`.

**Local offline edition**

The browser and Streamlit clients evaluate the same TF-IDF logistic regression model. It targets short English SMS messages. Long emails, newer scams, and messages in other languages can produce misleading results. The score measures the model output and does not establish whether a message is safe.

## Run locally

Serve the browser app with `python -m http.server 8000 --directory web` or install the Python dependencies with `python -m pip install -r requirements.txt` and run `streamlit run app.py`. No environment variables are required. Run `python -m unittest test_classifier` to check example predictions and empty inputs. For the API smoke test install `python -m pip install -r requirements-api.txt httpx` and run `python test_service.py`.

## Reproduce the model

Download the [UCI SMS Spam Collection ZIP](https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip) and run `python train.py path/to/archive.zip`. This deduplicates messages, stratifies an 80/20 split, trains on English word features and prints held-out metrics before writing `web/model.json`. Publish only the contents of `web/` on the `gh-pages` branch. The raw corpus is excluded.

Training data adapted from Almeida, T. & Hidalgo, J. (2011), [SMS Spam Collection](https://doi.org/10.24432/C5CC84), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Container release

Run `docker compose --profile activity --profile immutable up --build --wait` with BuildKit. Port 8000 uses a named volume for daily counts only. Port 8001 runs a read-only indexed model with no activity storage. Both run as UID 10001. Use `python check_browser.py http://127.0.0.1:8001` with Playwright and Chrome. Stop with `docker compose --profile activity --profile immutable down`. Add `-v` only to discard a disposable test volume.

Push and pull requests run CI in GitHub Actions. To publish from the default branch, protect the production environment with reviewers, set VERCEL_TOKEN as a secret and VERCEL_ORG_ID and VERCEL_PROJECT_ID as environment variables, then manually dispatch Verify release. This builds a fresh allowlisted directory and checks Vercel preview health before production. Keep the client and SQLite catalog together. If a prediction or health probe fails, use Vercel rollback to restore the previous deployment.
