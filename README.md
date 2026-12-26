# CloudKart 1.0.0 — R0 source candidate
For L02/L03 of the CloudKart training framework. Dedicated private lab only; synthetic catalog and orders, no auth/payments or personal information. Do not publicly expose the API, DB or metrics. Use one Gunicorn worker for the initial metrics demo; multiprocess metrics will require a separate configuration later.

## Contents
- `backend/`: Flask API, pinned direct Python requirements (not a full transitive lock).
- `database/schema.sql`: idempotent schema and seed catalog for MySQL 8.0/8.4.
- `frontend/`: React source, exact direct npm dependencies, static build command. Build not included; generate a package-lock on first verified npm install and retain it.
- `.env.example`: configuration template, not a real secret.
- `tests/smoke.py`: HTTP test creates one synthetic order; run only against a lab.

## Lab baseline
Ubuntu 24.04, dedicated EC2 or VM; Nginx already installed in L01. Ubuntu native MySQL 8.0 used for manual stage, 8.4 target for later container stage, migration compatibility to be verified. `mysql`, `python3`, `python3-venv`, `unzip`, `openssl`, `curl` needed. Extract the archive under `/opt` (creates `/opt/cloudkart`), create an unprivileged `cloudkart` OS account, create a MySQL user `cloudkart_app`@`127.0.0.1` with SELECT on products and SELECT/INSERT on orders, set DB_PASSWORD in `/opt/cloudkart/.env` (mode 600, owned by cloudkart). Import schema as MySQL admin. Create virtualenv as cloudkart in `/opt/cloudkart/backend/.venv`, install requirements. From backend directory export configuration from `.env`, run `.venv/bin/gunicorn --bind 127.0.0.1:8000 --workers 1 --access-logfile - app:app`. In another terminal run `python3 /opt/cloudkart/tests/smoke.py`.

Frontend trainer preparation: on an internet-connected Linux machine with Node.js >=18 and npm, run `cd frontend && npm install && npm run build`. The `dist/` directory is static; retain package-lock.json. In L03 serve dist using Nginx and proxy `/api/`, `/healthz`, `/readyz`, `/version` to loopback API; keep `/metrics` private. Do not copy `.env` into webroot. Configure systemd in L03.

## Validation status
Python and JS syntax and package JSON checked in authoring environment; dependencies could not be installed there due to network restrictions. MySQL integration, npm build, live API tests and EC2 deployment are not yet validated. Trainer must run the smoke test before student rollout. No package vulnerability audit has been completed.

## Training environment
Ubuntu 24.04 LTS on AWS EC2.

## Source Code Management
Git and GitHub

## Support
Contact the DevOps team
