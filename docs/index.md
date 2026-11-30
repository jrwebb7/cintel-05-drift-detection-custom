# Detecting drift in a fellowship onboarding portal

James Webb · November 2026

When onboarding traffic doubles, do responses become slower or more likely
to fail? This project compares service measures against a reference period
and tests what happens when traffic and service quality change.

## Data

The [data card](onboarding-portal-data.md) describes 18 synthetic one-hour
windows. The reference, traffic-only, and degraded-service scenarios
have six windows each. The two higher-traffic scenarios have the same
request counts.

## Methods

The [portal pipeline](https://github.com/jrwebb7/cintel-05-drift-detection-custom/blob/main/src/cintel/portal_drift.py)
uses Polars to add up requests, errors, and latency within each period.
It divides each period's total latency and total failures by the total
number of requests. A change flags when it exceeds 10 ms per request
or 0.50 percentage points of error rate in either direction.

## Results

| Scenario | Requests | Errors | Total latency (ms) | Latency (ms/request) | Error rate | Flags |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Reference | 6,100 | 33 | 610,720 | 100.12 | 0.54% | None |
| Traffic only | 12,200 | 66 | 1,221,440 | 100.12 | 0.54% | None |
| Degraded service | 12,200 | 244 | 1,526,440 | 125.12 | 2.00% | Latency and error rate |

![Bar charts showing identical per-request performance for reference and traffic-only scenarios, with higher latency and error rate in degraded service.](images/portal-drift-comparison.png)

The [comparison CSV](https://github.com/jrwebb7/cintel-05-drift-detection-custom/blob/main/artifacts/portal_drift_summary.csv)
records the observed changes and both flags. Two runs produced identical
CSV and chart files. An independent calculation from the source rows
matched the reported rates and flags.

## Interpretation

Doubling traffic alone doubled the raw error count and total latency.
Average latency and the error rate stayed level. At the same higher
traffic volume, the degraded-service case crossed both thresholds, with
25.00 ms more latency per request and a 1.46-point higher error rate.

The comparison uses controlled synthetic data. A production application
would compare equivalent reporting windows and check whether a change
persists before escalating it.
