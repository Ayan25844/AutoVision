# AutoVision

AutoVision explores a driver-facing approach to two road-safety concerns: changes in braking performance and overspeeding in location-specific zones. The idea is relevant to bikes and cars, including electric vehicles, with Indian road conditions in mind.

**Research prototype, not a vehicle safety system.** The software uses manual examples. Do not use it while driving, for brake diagnosis, as a legal speed-limit source, or to control a vehicle. It does not detect failure or predict an accident.

## Braking performance

Wear or a fault may change how a vehicle slows under braking. The concept compares the time for the same speed reduction, such as 60 to 50 km/h, with a manufacturer reference and warns when the interval is longer.

The prototype compares a manually entered interval with a user-supplied reference, showing the difference in seconds and percentage and keeping individual records. The example is hypothetical. A longer interval alone does not establish brake failure: brake input, road surface and grade, load, tyres, temperature and regenerative braking can affect it. Seek a qualified inspection.

## Overspeeding in a zone

Limits vary by road, vehicle category and local authority. The concept is to combine position and speed with a reliable local limit, including around schools or accident-prone areas. The prototype compares manually entered speed with a hypothetical circular zone; uncertain boundaries report an unknown zone. These are not legal limits. It gives advice only and does not control vehicle speed or power.

## What is implemented

The dashboard includes manual brake and zone examples. With the local server, the browser calls the advisory API and stores brake records in local SQLite; history can be cleared. Without the server, the page runs as a browser-only demonstration with browser-local history. No vehicle sensors, manufacturer dataset or live map is connected.

An optional OpenAI explanation can be requested after a brake comparison and explicit consent. The server sends computed comparison fields to OpenAI, not the entered location. An LLM can make mistakes and is not a diagnosis. No key is included and no trained accident-risk model or calibrated accident-probability percentage is provided.

## Run the prototype

With Python 3 available, run `python server.py` from the repository folder and open `http://127.0.0.1:8000/` on the same computer. Expand **Enter comparison data**, enter examples and submit them. Stop the server with Ctrl+C. It binds to loopback and creates a local SQLite database; it is not a production deployment.

To enable the optional explanation, configure `OPENAI_API_KEY` in the server process environment before starting it; `OPENAI_MODEL` is optional. Keep credentials out of the repository. The explanation requires network access and may incur provider charges. Without a key, the rest of the demo remains usable.

Alternatively, open `index.html` directly for the browser-only demo. GitHub's file view does not execute the page. The existing Docker and Compose files are legacy placeholders and do not serve this application.

## Checks and next steps

Run `python test_autovision.py` and `node test_client.js` from the repository folder. GitHub Actions runs these smoke checks too. They do not validate real-world performance or the external LLM.

A real system would require vehicle-compatible sensing, trustworthy manufacturer references, validated India-specific limit data, privacy and security design, independent testing across conditions, and applicable regulatory and functional-safety work. A risk model needs representative labelled data, a defined outcome and independent validation. No autonomous speed control should be inferred from this prototype.

## References

India Code's Motor Vehicles Act, 1988, section 112, describes speed-limit powers; applicable central, state and local notifications and signs must be checked. The European Commission's Intelligent Speed Assistance overview explains advisory and other approaches. See the research links in the simulation; they are not a source of live Indian limits.


## Device position input

When running the local application, the speed-zone form offers an optional one-shot device position request. The browser asks for permission; a fresh fix supplies coordinates, accuracy and, only if the device reports it, speed. If speed is unavailable, enter it separately. Readings expire and may be inaccurate; this is not a vehicle sensor interface. The zone and limit remain user-entered examples, not current legal limits, and no automatic speed control occurs. Do not operate the interface while driving.
## Synthetic ML exercise

Run python3 synthetic_ml_demo.py from the repository folder. This standalone exercise fits a toy model to random numbers labeled by an invented rule and reports accuracy on a synthetic holdout. It is not connected to the dashboard and does not train, validate, or calibrate a brake-fault or accident-risk model.

## Data research

UCI APS Failure at Scania Trucks: https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks. CC BY 4.0. It labels a specific truck air-pressure-system component failure versus other failures. It is not a healthy-car or bike braking dataset and has no crash outcomes.

Mendeley Data, Experimental Sensor Data from Vehicles for Dynamic Vehicle Modeling: https://data.mendeley.com/datasets/x7n6jnh36/3. It describes vehicle speed and motion measurements from three vehicles in Hungary. Its description does not list brake-input, brake-fault or crash labels. Neither source can calibrate the requested risk percentage. Representative labeled data and independent validation remain necessary.
