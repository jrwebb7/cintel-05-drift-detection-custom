# Fellowship Onboarding Portal Drift Detection

[![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-blue?logo=python)](pyproject.toml)
[![CI](https://github.com/jrwebb7/cintel-05-drift-detection-custom/actions/workflows/ci-python-zensical.yml/badge.svg)](https://github.com/jrwebb7/cintel-05-drift-detection-custom/actions/workflows/ci-python-zensical.yml)
[![Documentation](https://img.shields.io/badge/docs-site-blue?logo=github)](https://jrwebb7.github.io/cintel-05-drift-detection-custom/)

James Webb · November 2026

Can an onboarding portal handle twice as many requests while keeping
response time and reliability steady? This project compares latency per
request and the percentage of requests that fail across three simulated
service scenarios.

## Findings

The reference period had 6,100 requests. Both higher-traffic scenarios
had 12,200. In the traffic-only case, the portal averaged 100.12 ms per
request and a 0.54% error rate, the same values as the reference. At
the same 12,200 requests, the degraded-service case reached 125.12 ms
per request and a 2.00% error rate, crossing both comparison thresholds.

![Chart comparing latency and error rates for reference, traffic-only, and degraded-service scenarios.](docs/images/portal-drift-comparison.png)

[Published report](https://jrwebb7.github.io/cintel-05-drift-detection-custom/) ·
[Data card](docs/onboarding-portal-data.md) ·
[Comparison CSV](artifacts/portal_drift_summary.csv)

## Run the Project

Install [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/)
in a terminal, then run these commands. The project pins Python 3.14
and records dependency versions in `uv.lock`.

```shell
git clone https://github.com/jrwebb7/cintel-05-drift-detection-custom.git
cd cintel-05-drift-detection-custom
uv python install
uv sync --locked
uv run --locked python -m cintel.portal_drift
```

Run the final command from the repository root. It reads
[18 synthetic service windows](data/onboarding_portal_metrics.csv) and
generates [the comparison CSV](artifacts/portal_drift_summary.csv) and
[the report figure](docs/images/portal-drift-comparison.png).

## Original example and threshold experiment

Run the original example inputs with the updated 2,000 ms total-latency
threshold.

```shell
uv run --locked python -m cintel.drift_detector
```

The [baseline commit](https://github.com/jrwebb7/cintel-05-drift-detection-custom/commit/d0292201dbc664f9b1119bc16bfb19e27edbdee2)
records the run with the original 1,000 ms threshold. The
[threshold experiment](docs/index.md#custom-modifications) explains
what changed when the cutoff increased. The example's interactive
threshold sliders are available with `uv run --locked marimo run src/cintel/app.py`.

## Verify and build

```shell
uv run --locked python -m pytest
uvx prek run --all-files
uv run --locked python -m zensical build
```

The tests exercise the example pipeline and verify the custom comparison
with unequal request volumes across windows. The Zensical build writes the
documentation to `site/`, and [GitHub Actions](https://github.com/jrwebb7/cintel-05-drift-detection-custom/actions)
publishes it to GitHub Pages.

## Attribution

Adapted from [Denise Case's Continuous Intelligence example](https://github.com/denisecase/cintel-05-drift-detection)
using the [Professional Python Workflow Guide](https://denisecase.github.io/pro-analytics-02/).
See the [MIT license](LICENSE), [citation information](CITATION.cff),
and [AI use note](AI_USE.md).
