# Onboarding portal data card

James Webb · November 2026

The [portal metrics CSV](https://github.com/jrwebb7/cintel-05-drift-detection-custom/blob/main/data/onboarding_portal_metrics.csv)
contains 18 synthetic one-hour service windows. The records represent
simulated aggregate web traffic and include no individual or institutional data.

| Column | Meaning |
| --- | --- |
| `period` | Scenario label, with six windows in each of three periods |
| `window` | Simulated hour number within the period |
| `requests` | Number of requests handled, including failed requests |
| `errors` | Number of failed requests |
| `total_latency_ms` | Sum of response times in milliseconds across the requests in that window |

The reference has varying request counts, failure counts, and response times.
The traffic-only case doubles each reference window's requests, errors, and
total latency to hold the per-request measures steady. The degraded-service
case keeps traffic-only volume, adds 25 ms of latency per request, and sets the
number of failures to approximately two per 100 requests in each window.

The paired scenarios show how each metric responds to known changes under
controlled conditions. Real service data would include natural variation
across time, request types, and traffic patterns.
