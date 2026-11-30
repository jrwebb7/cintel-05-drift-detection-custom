# Detecting drift in a fellowship onboarding portal

James Webb · November 2026

Can double the onboarding traffic explain an increase in errors and
total response time? Two simulated scenarios at the same higher
traffic volume show how latency per request and the error rate help
identify changes that warrant investigation.

[Project repository](https://github.com/jrwebb7/cintel-05-drift-detection-custom) ·
[Course example](https://github.com/denisecase/cintel-05-drift-detection)

## Data

The [data card](onboarding-portal-data.md) describes 18 synthetic one-hour service
windows. There are six windows each for the reference, traffic-only, and
degraded-service scenarios. Each row records requests, failed requests,
and the sum of response times for one hour. Both higher-traffic scenarios
use the same number of requests per window.

## Techniques Applied

The [portal pipeline](https://github.com/jrwebb7/cintel-05-drift-detection-custom/blob/main/src/cintel/portal_drift.py)
reuses the example's CSV reader and its pattern of comparing summary
statistics against a reference, applying thresholds, and saving an
artifact. Polars aggregates the service windows and calculates the
flags. Matplotlib draws the comparison chart from the same results.
The [README](https://github.com/jrwebb7/cintel-05-drift-detection-custom#run-the-project)
has setup and run commands.

## Custom Modifications

In the original example, the 1,835 ms increase in mean total latency
exceeded the 1,000 ms cutoff. I predicted the latency flag would clear at
a 2,000 ms cutoff. I changed that one threshold and reran the same data.

| Total-latency threshold | Observed increase | Latency flag |
| ---: | ---: | --- |
| 1,000 ms | 1,835 ms | True |
| 2,000 ms | 1,835 ms | False |

The request and error-count flags were true in both runs.
The [experiment commit](https://github.com/jrwebb7/cintel-05-drift-detection-custom/commit/408e7953e4f37a90fbc48cb5b8d9ef155c174063)
shows the one-line threshold change and the resulting CSV updates.

For the portal analysis, I added latency per request and error rate to
the period summary, along with the raw counts and total latency. I kept
request volume matched between the two simulated higher-traffic cases
so the results could show how the measures respond to slower responses
and more frequent failures.

## Methods and Settings

The pipeline sums the measurements across the six hours in each period.
Dividing pooled totals by the number of requests gives each request
equal weight across hours with different traffic.

| Metric | Calculation | Flag when the absolute change exceeds |
| --- | --- | --- |
| Mean latency per request | Total latency ÷ total requests | 10 ms per request |
| Error rate | 100 × total errors ÷ total requests | 0.50 percentage points |

The cutoffs illustrate practical tolerances. A 10 ms increase is about
10% of the reference response time. A 0.50-point increase corresponds to
five more failures per 1,000 requests. The pipeline compares values
before rounding them for display.

## Verification

Two runs produced byte-identical CSV and chart files. A calculation
directly from the CSV rows reproduced the plotted values and flags.
For example, the degraded-service case had 244 errors in 12,200
requests, which gives an error rate of 2.00%. The regression test checks
request-weighted metrics and both flag decisions on a small example
with unequal request volumes across windows.

## Results

| Scenario | Requests | Errors | Total latency (ms) | Latency (ms/request) | Error rate | Flags |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Reference | 6,100 | 33 | 610,720 | 100.12 | 0.54% | None |
| Traffic only | 12,200 | 66 | 1,221,440 | 100.12 | 0.54% | None |
| Degraded service | 12,200 | 244 | 1,526,440 | 125.12 | 2.00% | Latency and error rate |

![Bar charts showing identical per-request performance in reference and traffic-only periods, with 125.12 ms per request and a 2.00% error rate in degraded service.](images/portal-drift-comparison.png)

The [comparison CSV](https://github.com/jrwebb7/cintel-05-drift-detection-custom/blob/main/artifacts/portal_drift_summary.csv)
records the changes from reference and the two flags.

## Observations

In the traffic-only case, requests, errors, and total latency all doubled
relative to the reference. The per-request measures held steady. In the
degraded-service case, latency rose by 25.00 ms per request and the error
rate rose by 1.46 percentage points relative to the reference.

## Interpretation and Insights

Larger raw totals can follow from a busier portal. The per-request
measures make it possible to monitor response times and reliability
alongside volume. In the degraded-service scenario, both measures
crossed their thresholds at the same traffic volume as the traffic-only
case. That pattern would justify examining errors and slow requests.

## Limitations

The scenarios are designed examples with six observations each. The
flags describe differences in these comparisons. Estimating persistence,
statistical uncertainty, and false-alarm rates would require more
observations. Understanding the slowest requests would require individual
response times.

## Next Steps

With real monitoring data, compare similar times and request types,
check whether changes persist across several windows, and use historical
variation and service targets to calibrate both thresholds. Request-level
measurements would also support tracking the 95th percentile of response time.
