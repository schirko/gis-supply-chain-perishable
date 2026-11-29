# Disaster recovery: rebuild this project from scratch

**Last updated:** 2026-11-28 (Milestone 4, step 2 in progress)
**Last test restore:** not yet done (see "Prove it works" at the end)

This is the runbook for recreating the Perishable Inventory Optimizer from nothing: the local project folder, the Python environment, the data, every result, the public project page, and later the Streamlit app on the VPS. Follow the sections in order. Each step says what "done" looks like, so you can tell whether it worked.

**Keep this file current.** Any change to the items in "When to update this file" (at the end) updates this file in the same commit.

---

## 1. Scope

**In scope:** everything this project owns: the repository contents, the Python environment, the downloaded data, the generated results, the project page under `schirko.com/scott/gis-supply-chain/perishable/`, and, from Milestone 6, the deployed Streamlit app.

**Out of scope (assumed to survive, not rebuilt here):**
- The provider accounts and services themselves: OVHcloud (the VPS), Coolify, Neon and GitHub.
- The portfolio site `schirko.com/scott` (the Schirko project). It has its own guide in `Schirko/docs/Beginning-End-Development-Guide.md`. This project only publishes files into one folder of it.
- Your PC and its tools (Windows, PyCharm, Git), and your local backups.

**Security note:** this repository is public. Never put passwords, API keys, server IP addresses, SSH keys or database connection strings in this file or anywhere else in the repo. This file only lists the *names* of secrets and where they are kept.

---

## 2. What makes up the project

| Component | Where it lives | Backed up by | How to get it back |
|---|---|---|---|
| Code, notebooks (with saved outputs), docs, reference tables | GitHub `schirko/gis-supply-chain-perishable`, branch `master` | GitHub + your local backups | Clone (step 3.1) |
| Local project folder | `B:\Development\Python\gis-supply-chain-perishable` | Your local backups | Restore, or clone |
| Python environment (`.venv`) | Project folder (git-ignored) | Nothing; it is rebuilt | Step 3.2 |
| Kaggle data (`data/raw/store-sales-time-series-forecasting/`) | Project folder (git-ignored) | Your local backups | Restore, or download (step 3.3) |
| Natural Earth province boundaries (`data/external/`) | Project folder (git-ignored) | Your local backups | Restore, or download (step 3.3) |
| `data/raw/perishable food supply chain.xlsx` | Project folder (git-ignored) | Your local backups only | Restore only (source unknown, not used by any notebook) |
| Generated results (`data/processed/*.csv`) | Project folder (git-ignored) | Your local backups | Rerun the notebooks (step 3.5) |
| Settings (`.env`) | Project folder (git-ignored) | Nothing; it is recreated | Copy `.env.example` (step 3.4) |
| Project plan (Claude doc) | claude.ai artifact `15319a10-a679-4c1f-b9b9-c40583dd09da` | A Markdown copy in `docs/project_plan.md` | Read the copy; re-export after each milestone (section 7) |
| Public project page | `Schirko/scott/gis-supply-chain/perishable/` in the Schirko repo | Schirko repo on GitHub | Rebuild and publish (step 3.6) |
| Streamlit app on the VPS | Coolify on the OVHcloud VPS | Not built yet | Section 5 (filled in at Milestone 6) |

**Fastest recovery:** restore the whole project folder from your local backup, then run step 3.2 (the `.venv` usually breaks when moved or restored to a new path), step 3.4 and the checks in step 3.3. Use the full rebuild below only if the backup is missing or damaged.

---

## 3. Full rebuild

Run all commands in the PyCharm terminal (PowerShell), from the project folder unless the step says otherwise.

### 3.1 Get the code

```powershell
cd B:\Development\Python
git clone https://github.com/schirko/gis-supply-chain-perishable.git
cd gis-supply-chain-perishable
```

**Done when:** the folder has `notebooks/`, `src/`, `docs/`, `data/reference/` and `requirements.txt`.

### 3.2 Rebuild the Python environment

The Python version is recorded in `.python-version` and the exact package versions in `requirements-lock.txt`. Install that Python version first (python.org installer), then:

```powershell
py -3.14 -m venv .venv          # use the version in .python-version
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-lock.txt
```

If `requirements-lock.txt` fails to install (for example, a package version is no longer available for that Python), use `pip install -r requirements.txt` instead and expect small differences in the results (check step 3.5).

In PyCharm, go to Settings → Project → Python Interpreter and choose `.venv\Scripts\python.exe`. Use the same interpreter as the kernel for the notebooks.

**Done when:** `python -c "import pandas, geopandas, sklearn, plotly, nbconvert"` prints nothing.

### 3.3 Get the data and prove it is the same data

**Kaggle "Store Sales - Time Series Forecasting"** (Corporación Favorita). Full steps are in `data/raw/README.md`:
1. Sign in to Kaggle and accept the competition rules at https://www.kaggle.com/competitions/store-sales-time-series-forecasting
2. Download the data from the Data tab and unzip it into `data/raw/store-sales-time-series-forecasting/`.

**Natural Earth Admin 1, 1:10m, version 5.1.1.** Full steps are in `data/external/README.md`:
1. Download https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip
2. Unzip it into `data/external/ne_10m_admin_1_states_provinces/`.

Then check every file against the recorded checksums:

```powershell
python -m src.verify_data
```

**Done when:** it prints `All files match.`

If a file says `CHANGED`, the source has published a different version. Natural Earth updates its files from time to time. Restore the file from your local backup if you can. If you can't, carry on with the new file, note it in the decision log, and expect results to differ in step 3.5. The spreadsheet `perishable food supply chain.xlsx` exists only in your backups. Nothing uses it, so a `MISSING` line for it alone is not a problem.

### 3.4 Settings

```powershell
Copy-Item .env.example .env
```

`.env` holds one setting, `SITE_DIR`: the folder inside the Schirko project where the public page is built. It is not a secret. The Schirko project must be at `B:\Development\Python\Schirko` (restore it, or clone `schirko/Schirko`, following its own guide). If it lives somewhere else, edit `SITE_DIR` to match.

### 3.5 Recreate every result (run the notebooks in order)

Open each notebook in PyCharm, choose Run All, and save (Ctrl+S). Each one reads files made by the ones before it, so the order matters:

| Notebook | Reads | Writes |
|---|---|---|
| `01_data_audit` | `data/raw/` | nothing (audit only) |
| `02_gis_foundation` | `stores.csv`, `data/external/`, `data/reference/city_coordinates.csv` | `data/reference/*.csv`, `docs/figures/*.html` |
| `03_demand_by_warehouse` | `train.csv`, `data/reference/store_warehouse.csv` | `data/processed/perishable_daily_by_warehouse.csv`, `perishable_daily_open.csv` |
| `04_forecast_bread` | the two files above, `holidays_events.csv` | `data/processed/bread_daily.csv`, `results_b.csv`, `results_c.csv` |
| `05_forecast_ranges` | `results_c.csv` | `data/processed/forecast_ranges_test.csv`, `ratio_percentiles.csv` |
| `06_stocking_rule` | `results_c.csv` | `data/processed/stocking_multipliers.csv`, `stocking_recommendations_test.csv` |

**Notebook 02 needs the internet.** It asks OpenStreetMap (Nominatim) for a few city coordinates while it corrects wrong matches, and those answers can change over time. The committed files in `data/reference/` are the trusted versions. After running 02, check `git status`. If any file in `data/reference/` changed, compare it with `git diff`. Keep the committed version (`git checkout -- data/reference/`) unless the change is a real correction you want to record in the decision log.

**Check the results.** A rebuilt project should reproduce these numbers. The forecast model is deterministic (`random_state=0`, no early stopping), so with the locked package versions they should match exactly. With newer packages, small differences in the last decimal place are acceptable.

| Notebook | Number to check | Expected |
|---|---|---|
| 01 | Product families / calendar days / missing Christmas days / blank oil prices | 33 / 1,688 / 4 / 43 |
| 02 | Store cities / stores / stores per warehouse (Quito, Guayaquil, Cuenca, Santo Domingo) / farthest store | 22 / 54 / 25, 16, 7, 6 / 164.6 km |
| 03 | Rows in the daily table / closed or not-yet-open store-days excluded / share of units (Quito, Guayaquil, Cuenca, Santo Domingo) | 60,624 / 7,330 / 64.5%, 20.3%, 9.7%, 5.5% |
| 04 | Bread rows / train, validation, test days / test WAPE (seasonal naive, median of 8, model) | 3,815 / 844, 56, 56 / 7.80%, 6.92%, 3.74% |
| 05 | 10th and 90th percentile ratio / share of test days inside the 80% range | 0.899 and 1.095 / 90.6% |
| 06 | Stock multiplier at a 2× cost ratio | 1.033 |

### 3.6 Rebuild and publish the project page

```powershell
.\.venv\Scripts\Activate.ps1
python -m src.build_site
```

This writes into `SITE_DIR` only. It never touches the portfolio's `scott/index.html` (decision log entry 12). Then publish from the Schirko project:

```powershell
cd B:\Development\Python\Schirko
git pull
git add scott/gis-supply-chain
git commit -m "Rebuild perishable project page"
git push
```

**Done when:** https://schirko.com/scott/gis-supply-chain/perishable/ shows the page, with the back bar to the portfolio at the top and every notebook listed. If the portfolio card for this project is missing from `schirko.com/scott`, that card belongs to the Schirko project. Restore it from that project's history; don't edit it from here.

---

## 4. Working agreements (so a new Claude session can pick up the work)

These rules live in the Claude project's instructions and memory. If those are lost, give a new session this section:

- Primary Claude does the thinking. Use helper agents only when Scott says so.
- Every analysis step is documented in the notebook as code → result → explanation, under the headings "What we are looking for", "How we got here (the process)", "How to read it", "What it means", "What's next and why", and "Assumptions and limits". Explanations are written after the results are read together.
- Never use the Kaggle competition's own test file. The test set is the last 56 days of `train.csv`.
- Give git and Python commands as one or two PowerShell blocks, with the venv activated on the first line. Give notebook steps for PyCharm.
- Never write the Schirko `scott/index.html`, `styles.css` or `backbar.css`. Publish only into `scott/gis-supply-chain/perishable/` and the card screenshot in `scott/images/screenshots/`. Pages use the shared back bar.
- Update the decision log, the process notes, the README, the plan doc and this file as the project changes.

---

## 5. Streamlit app on the VPS (filled in at Milestone 6)

The app does not exist yet. When it is deployed, this section must record everything needed to redeploy it on a fresh Coolify server. Write names only, never secret values.

- [ ] **Source:** repository, branch, and the path of the app file (expected `app.py`).
- [ ] **How Coolify builds it:** build pack (Nixpacks or Dockerfile), the Python version, and the install command.
- [ ] **Start command and port:** expected `streamlit run app.py --server.port 8501 --server.address 0.0.0.0`, with the container port set to 8501.
- [ ] **Data the app needs:** the files in `data/processed/` are git-ignored, so a server that clones the repo will not have them. Milestone 5 must choose, and record here, one of two options: commit small app-ready files (for example `data/app/stocking_multipliers.csv`), or build them during deployment.
- [ ] **Environment variables:** names only, and where their values are kept (your password manager).
- [ ] **Domain and DNS:** the public address, the DNS record type and target (written as "the VPS", not its IP address), and the HTTPS certificate setup in Coolify.
- [ ] **Health check:** the URL to open and what it should show.
- [ ] **Database:** none planned. If the app later uses Neon, record the database name, how to recreate its tables, and where the connection string is kept.
- [ ] **Redeploy steps and the time they took on the last test.**

---

## 6. Known gaps and risks

- **Kaggle could remove the competition data, or change its terms.** Your local backup is the only other copy, and the checksums prove a restored copy is the same data. Keep that backup.
- **`perishable food supply chain.xlsx` has an unknown source** and exists only in your backups. It is not used, so losing it does not stop a rebuild.
- **The plan doc lives on claude.ai.** The repository holds a Markdown copy (`docs/project_plan.md`). Refresh it after every milestone.
- **Notebook 02 depends on a live web service** (OpenStreetMap). The committed reference files remove the need for it, as long as they are kept.
- **Package versions:** the lock file pins them. A future Python may not install the locked versions, in which case use the unpinned `requirements.txt` and check the numbers in step 3.5.

---

## 7. When to update this file

Update this file in the same commit as any of these changes:

- A new notebook, or a new file in `data/processed/` → add it to the table in 3.5, with its check number.
- A new package → regenerate the lock file (`pip freeze > requirements-lock.txt`).
- A new downloaded data file → add its checksum to `data/CHECKSUMS.txt` and its steps to that folder's README.
- A new setting in `.env.example` → explain it in 3.4.
- Any deployment change (Coolify settings, domain, environment variable names) → section 5.
- A milestone completed → export the plan doc again to `docs/project_plan.md`, and update "Last updated" at the top.
- A test restore done → update "Last test restore" at the top, with any problems found and fixed.

### Prove it works

At least once per milestone, and before sharing the project with an employer, do a test restore. Clone into a scratch folder (for example `B:\Development\Python\_restore_test`), follow sections 3.1 to 3.5 there, and compare the numbers in 3.5. Use `data/` from the backup, or a fresh download, to test that path too. Then delete the scratch folder. A recovery guide that has never been tested should not be relied on.

### Change log

| Date | Change |
|---|---|
| 2026-11-28 | First version: inventory, full rebuild steps, checksums (`data/CHECKSUMS.txt`, `python -m src.verify_data`), check numbers for notebooks 01 to 06, VPS section reserved for Milestone 6. |
