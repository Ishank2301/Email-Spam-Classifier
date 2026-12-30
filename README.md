# SMS spam classifier

## Server deployment

The Python classifier receives the entered message. Use fictional text only. SQLite stores daily totals for up to 31 days. It does not store individual requests or responses.

Use Python 3.12. Run `python -m pip install -r requirements-api.txt`, then `python -m uvicorn service:app --no-access-log`. Visit [the client](http://127.0.0.1:8000/) and [database health](http://127.0.0.1:8000/api/health). The client uses same-origin API routes. It has no offline fallback.

For hosting, build `Dockerfile.service` and mount a writable persistent volume at `/data` owned by UID 10001. Set `APP_DB` to the database path and `PORT` to the listening port. Use HTTPS, enforce a request body limit and rate limits at the proxy, disable request body logging, and keep separate storage per environment. No credentials belong in client files.

## Legacy browser version and training notes

The previous Pages link below serves the static version. It is separate from the server build.

**[Live Demo](https://ishank2301.github.io/Email-Spam-Classifier/)**

The browser and Streamlit clients evaluate the same TF-IDF logistic regression model. It targets short English SMS messages. Long emails, newer scams, and messages in other languages can produce misleading results. The score measures the model output and does not establish whether a message is safe.

## Run locally

Serve the browser app with `python -m http.server 8000 --directory web` or install the Python dependencies with `python -m pip install -r requirements.txt` and run `streamlit run app.py`. No environment variables are required. Run `python -m unittest` to check example predictions and empty inputs.

## Reproduce the model

Download the [UCI SMS Spam Collection ZIP](https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip) and run `python train.py path/to/archive.zip`. This deduplicates messages, stratifies an 80/20 split, trains on English word features and prints held-out metrics before writing `web/model.json`. Publish only the contents of `web/` on the `gh-pages` branch. The raw corpus is excluded.

Training data adapted from Almeida, T. & Hidalgo, J. (2011), [SMS Spam Collection](https://doi.org/10.24432/C5CC84), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
