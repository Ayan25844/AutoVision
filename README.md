# LAGAAM — Location Adaptive Governor & Accident Avoidance Module (AutoVision)

Lagaam (titled **AutoVision** in the web interface) is a lightweight, zero-dependency software prototype exploring two driver-facing road-safety advisories for Indian road conditions across bikes, cars, and electric vehicles: **braking-performance interval comparison** and **location-based speed-zone advisories**.

> [!IMPORTANT]
> **Research prototype, not a vehicle safety system.** Lagaam relies on manual inputs and optional one-shot browser geolocation. It does not connect to vehicle sensors, live speed-limit maps, or vehicle actuators. Do not use it while driving, for brake diagnosis, as a legal speed-limit source, or for vehicle control.

---

## 1. Theme and Problem

**Theme 2 — Road Safety & Intelligent Vehicle Advisory**

Two recurring hazards on Indian roads—especially across two-wheelers, passenger cars, and EVs—are:

1. **Unnoticed braking degradation:** Brake wear, fluid/pad issues, or altered stopping behaviour often go undetected until a critical stop. Comparing how long a vehicle takes to decelerate across a fixed speed window (e.g., `60 -> 50 km/h`) against a baseline reference can surface changes early, yet drivers rarely have a structured way to log and compare these intervals.
2. **Zone-specific overspeeding:** Speed limits vary by road class, vehicle category, and local authority (e.g., school zones, accident-prone stretches). Without reliable, context-aware advisories that account for GPS/position uncertainty, drivers lack clear feedback when entering restricted zones.

---

## 2. Solution Overview

Lagaam provides a single-view dashboard (`index.html`) backed by a local Python advisory server (`server.py` + `core.py`) that:

- **Compares braking intervals:** Calculates time delta (`delta_s`), percentage change (`delta_percent`), and status (`longer` vs `not_longer`) between an observed deceleration interval and a user-supplied reference, storing up to 100 records from the last 7 days in local SQLite (or browser `localStorage` in standalone mode).
- **Checks speed zones with uncertainty awareness:** Computes Haversine distance from a circular zone centre and classifies the vehicle as `inside`, `outside`, or `uncertain` (when position uncertainty overlaps the zone boundary), reporting `above_limit` only when confidently inside.
- **Offers optional AI explanations:** With explicit user consent, sends only the numeric braking comparison (`start_kmh`, `end_kmh`, `observed_s`, `reference_s`)—never location or reference source—to OpenAI for a brief, non-diagnostic explanation.

**Target users:** Drivers and riders (for offline/parked self-checks), road-safety researchers, and prototype evaluators exploring advisory UX and Intelligent Speed Adaptation (ISA) concepts.

---

## 3. How It Works

### Architecture

Lagaam uses a **dual-mode web architecture** with zero third-party runtime dependencies:

```text
+-------------------------------------------------------------------+
|                        Browser (index.html)                       |
|  - Dark-themed 2-card dashboard + collapsible input lab           |
|  - Standalone fallback: inline JS + localStorage (7-day history)  |
|  - Progressive enhancement (client.js, active on localhost:8000): |
|      * Routes forms to /api/brake and /api/zone                   |
|      * Syncs 7-day history via /api/history (GET / DELETE)        |
|      * One-shot Geolocation API with 15 s auto-expiry             |
|      * Consent-gated OpenAI explanation UI (/api/explain)         |
+---------------------------------+---------------------------------+
                                  | HTTP/JSON (127.0.0.1:8000)
                                  v
+-------------------------------------------------------------------+
|                     Python Server (server.py)                     |
|  - ThreadingHTTPServer (127.0.0.1:8000 default; AUTOVISION_HOST)  |
|  - Host/Origin allowlist, 8 KB body limit, no-store cache headers |
|  - SQLite persistence (autovision.sqlite3, brakes table)          |
|  - Optional HTTPS call to api.openai.com/v1/chat/completions      |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                    Advisory Core (core.py)                        |
|  - number(): strict finite-float validation (rejects bool/NaN)    |
|  - brake_comparison(): speed/time bounds + delta calculations     |
|  - zone_advisory(): Haversine distance + accuracy-aware state     |
+-------------------------------------------------------------------+
```

### Key Software Components

| File | Role |
| :--- | :--- |
| [`core.py`](core.py) | Pure-Python (`math`) validation and advisory calculations (`brake_comparison`, `zone_advisory`). |
| [`server.py`](server.py) | `ThreadingHTTPServer` (binds to `AUTOVISION_HOST`, defaulting to `127.0.0.1:8000`), SQLite storage (`AUTOVISION_DB`), origin/host checks, and optional OpenAI `/api/explain` proxy. |
| [`index.html`](index.html) | Self-contained responsive dashboard, safety notices, manual forms, and browser-only `localStorage` fallback. |
| [`client.js`](client.js) | Localhost-only progressive enhancement: API integration, one-shot `navigator.geolocation` capture (auto-expires after 15 s), and consent-gated AI explanation widget. |
| [`synthetic_ml_demo.py`](synthetic_ml_demo.py) | Isolated 1D logistic regression exercise on synthetic random data (not connected to the dashboard). |
| [`test_autovision.py`](test_autovision.py) | Python unit tests for `core.py` and HTTP integration tests against `server.py` with a temporary SQLite DB. |
| [`test_client.js`](test_client.js) | Node.js `vm` smoke tests for `client.js` covering form submission, AI consent/payload privacy, history deletion, and geolocation expiry/race conditions. |
| [`Dockerfile`](Dockerfile) / [`compose.yaml`](compose.yaml) | `python:3.12-slim` container image and Compose service exposing `server.py` on port `8000` with `AUTOVISION_HOST=0.0.0.0`. |

*(Note: No custom hardware circuit is implemented in this repository; positioning relies on manual entry or the browser's `Geolocation` API.)*

---

## 4. Setup and Run

### Prerequisites

- **Python 3** (standard library only; no `pip install` required)
- **Node.js** (optional, only for running `test_client.js`)

### Run the Local Application

1. From the repository root, start the server:
   ```bash
   python server.py
   ```
   *(Use `python3 server.py` on Linux/macOS.)*
2. Open `http://127.0.0.1:8000/` in a browser on the same machine.
3. Expand **Enter comparison data**, enter braking or speed-zone values, and submit. Press `Ctrl+C` to stop the server.

### Run with Docker Compose

1. Build and start the container in the background:
   ```bash
   docker compose up -d --build
   ```
2. Open `http://localhost:8000/` in your browser.
3. To stop the container:
   ```bash
   docker compose down
   ```

### Optional: Enable AI Explanations

Set `OPENAI_API_KEY` (and optionally `OPENAI_MODEL`, which defaults to `gpt-4o-mini`) in your environment before starting `server.py`:

```bash
export OPENAI_API_KEY="your-key-here"
python server.py
```

*(On PowerShell: `$env:OPENAI_API_KEY="your-key-here"; python server.py`.)* Never commit API keys to the repository.

### Browser-Only Mode (No Server)

Open [`index.html`](index.html) directly in a browser. The page runs using inline JavaScript and `localStorage` without SQLite persistence, `/api/explain`, or the `Get device position` button.

### Run the Standalone Synthetic ML Exercise

```bash
python synthetic_ml_demo.py
```

---

## 5. Data or Components

### Software & Runtime Components

Lagaam is a **100% pure software prototype** built with zero external package dependencies (no hardware BOM or paid cloud infrastructure required to run locally; optional OpenAI API usage incurs standard provider token charges for `gpt-4o-mini` at `max_tokens: 120`).

### External Dataset Research

No vehicle sensor dataset is bundled in the repository. Two public datasets were evaluated for future modeling and found **insufficient** to calibrate car/bike brake-fault or accident-risk percentages:

1. **UCI APS Failure at Scania Trucks** ([link](https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks), CC BY 4.0): Labels heavy-truck Air Pressure System (APS) component failures vs. non-APS failures; does not represent passenger cars or two-wheelers and contains no crash outcomes.
2. **Mendeley Experimental Sensor Data from Vehicles for Dynamic Vehicle Modeling** ([link](https://data.mendeley.com/datasets/x7n6jnh36/3)): Contains speed and motion measurements from three vehicles in Hungary, without brake-input, brake-fault, or crash labels.

### Reference Regulatory Links

- [European Commission: Intelligent Speed Adaptation (ISA)](https://road-safety.transport.ec.europa.eu/european-road-safety-observatory/statistics-and-analysis-archive/esafety/esafety-measures-known-safety-effects/intelligent-speed-adaptation-isa_en)
- [India Code: Motor Vehicles Act, 1988, Section 112](https://www.indiacode.nic.in/)

---

## 6. Results

### Automated Checks

The repository includes CI checks in [`.github/workflows/checks.yml`](.github/workflows/checks.yml) (`ubuntu-latest`) running three scripts:

| Check | Command | What It Verifies |
| :--- | :--- | :--- |
| Backend & Core | `python3 test_autovision.py` | `brake_comparison` & `zone_advisory` math/bounds (`ValueError` on invalid, `bool`, or `NaN` inputs), `POST /api/brake`, `GET /api/history`, `403` on untrusted `Origin`, `400` on invalid speed order. |
| Frontend Client | `node test_client.js` | Mocked DOM/`fetch` verification of form handlers, AI consent gate & payload privacy (location excluded), `DELETE /api/history`, and geolocation capture, staleness (`> 15 s`), and timer expiry. |
| Synthetic ML | `python3 synthetic_ml_demo.py` | Trains 1D logistic regression (500 gradient-descent steps, `lr=0.5`) on 400 synthetic samples (`x in [-1, 1]`, label `x > 0`) and asserts `> 80%` accuracy on 200 synthetic holdout samples. |

### Known Limitations & Where It Fails

- **Manual & uncalibrated inputs:** Defaults (`60 -> 50 km/h`, `1.4 s vs 1.0 s`, Delhi `28.6139, 77.209`, `40 km/h`) are hypothetical. No CAN/OBD-II, wheel-speed, or brake-pedal pressure sensors are connected.
- **Time alone cannot diagnose brakes:** Deceleration duration depends on brake-lever/pedal force, road surface, grade, vehicle load, tyre condition, temperature, and EV regenerative braking.
- **Simplified geofencing:** `zone_advisory` models a single circular radius using Haversine distance (`R = 6,371,000 m`) without road-network map matching, vehicle-category rules, or live Indian traffic-sign databases.
- **Geolocation constraints:** Browser `getCurrentPosition` may be unavailable, denied, or omit `coords.speed`; captured readings expire after 15 seconds.
- **No vehicle actuation:** No ISA speed-limiting or EV battery-power cutoff is implemented.

---

## 7. Demo and Pitch Links

- **Pitch Deck:** [Lagaam Presentation (Google Slides)](https://docs.google.com/presentation/d/1WDECqi_ertNnCh_VtLf3n3nAFrf_W7PY/edit?usp=sharing&ouid=109416161331906516380&rtpof=true&sd=true)
- **Demo Video:** [Lagaam Demo Video (Google Drive)](https://drive.google.com/file/d/1DUQV5HlN3oZIxygSdLNvoNvgeOtIIwJo/view?usp=drivesdk)

---

## 8. Team — Blindspot

| Member | Expertise | Work & Contributions |
| :--- | :--- | :--- |
| **Annesha Chakraborty** | AI/ML, Python, model evaluation, NLP/RAG; sensor-based robotics and smart irrigation | Implemented the Python advisory math and input validation (`core.py`), evaluated public vehicle datasets (UCI APS Failure & Mendeley Dynamic Vehicle Modeling), and built the standalone 1D logistic regression evaluation (`synthetic_ml_demo.py`). |
| **Debayan Paul** | System design, architecture, backend and software integration | Designed the dual-mode architecture, built the `ThreadingHTTPServer` backend, SQLite persistence, and origin/host security controls (`server.py`), and configured Docker/Compose and CI checks (`.github/workflows/checks.yml`). |
| **Ayan Chatterjee** | Software development and design, data analytics and AI integration | Built the AutoVision dashboard (`index.html`), progressive-enhancement client (`client.js`) with 7-day history and 15 s geolocation capture, consent-gated OpenAI `/api/explain` integration, and automated test suites (`test_autovision.py`, `test_client.js`). |
| **Nikita Bose** | Core hardware, electronics integration and prototype assembly | Defined the vehicle hardware and sensor-integration roadmap (CAN/OBD-II, wheel-speed sensing, and ISA/EV actuator concepts), physical prototype framing, and hardware-to-software validation criteria. |
