"""Compare service performance in simulated onboarding portal windows.

Customization author: James Webb
Date: 2026-11
"""

from pathlib import Path
from typing import Final

from datafun_toolkit.logger import get_logger
from matplotlib.figure import Figure
import polars as pl

from cintel.utils_system import load_system_metrics

DATA_FILE: Final = Path("data/onboarding_portal_metrics.csv")
SUMMARY_FILE: Final = Path("artifacts/portal_drift_summary.csv")
CHART_FILE: Final = Path("docs/images/portal-drift-comparison.png")
LATENCY_THRESHOLD_MS: Final = 10.0
ERROR_RATE_THRESHOLD_PP: Final = 0.5

LOG = get_logger("PORTAL", level="INFO")


def summarize_periods(metrics: pl.DataFrame) -> pl.DataFrame:
    """Compare request-weighted latency and error rates against the reference."""
    measures = pl.col("requests", "errors", "total_latency_ms")
    invalid_windows = metrics.filter(
        pl.col("period").is_null()
        | pl.any_horizontal(measures.is_null() | measures.lt(0))
        | (pl.col("errors") > pl.col("requests"))
        | ((pl.col("requests") == 0) & (pl.col("total_latency_ms") > 0))
    )
    if invalid_windows.height:
        raise ValueError("Every window needs a period and valid request metrics.")

    totals = metrics.group_by("period", maintain_order=True).agg(
        pl.len().alias("windows"),
        pl.col("requests").sum().alias("total_requests"),
        pl.col("errors").sum().alias("total_errors"),
        pl.col("total_latency_ms").sum(),
    )
    if totals.filter(pl.col("total_requests") == 0).height:
        raise ValueError("Each period needs more than zero requests for comparison.")

    rates = totals.with_columns(
        (pl.col("total_latency_ms") / pl.col("total_requests")).alias(
            "mean_latency_ms_per_request"
        ),
        (100 * pl.col("total_errors") / pl.col("total_requests")).alias(
            "error_rate_pct"
        ),
    )
    reference = rates.filter(pl.col("period") == "reference")
    if reference.is_empty():
        raise ValueError("A reference period is required.")

    reference_latency = reference.item(0, "mean_latency_ms_per_request")
    reference_error_rate = reference.item(0, "error_rate_pct")
    comparisons = rates.with_columns(
        (pl.col("mean_latency_ms_per_request") - reference_latency).alias(
            "latency_change_ms"
        ),
        (pl.col("error_rate_pct") - reference_error_rate).alias("error_rate_change_pp"),
    )
    return comparisons.with_columns(
        (pl.col("latency_change_ms").abs() > LATENCY_THRESHOLD_MS).alias(
            "latency_drift"
        ),
        (pl.col("error_rate_change_pp").abs() > ERROR_RATE_THRESHOLD_PP).alias(
            "error_rate_drift"
        ),
    )


def save_comparison_chart(summary: pl.DataFrame, path: Path) -> None:
    """Save a figure with request-weighted latency and error rates for each period."""
    labels = [period.replace("_", " ").capitalize() for period in summary["period"]]
    figure = Figure(figsize=(9, 3.5), layout="constrained")
    figure.suptitle("Fellowship onboarding portal performance", fontweight="bold")
    axes = figure.subplots(ncols=2, sharey=True)
    panels = (
        ("mean_latency_ms_per_request", "Latency (ms per request)", "{:.2f}"),
        ("error_rate_pct", "Error rate (% of requests)", "{:.2f}%"),
    )
    for axis, (column, label, value_format) in zip(axes, panels, strict=True):
        values = summary[column].to_list()
        bars = axis.barh(
            labels, values, height=0.56, color=["#36658d", "#4c7587", "#994125"]
        )
        axis.bar_label(bars, fmt=value_format, padding=5)
        axis.set_xlabel(label)
        axis.set_xlim(0, 1.26 * max(1, max(values)))
        axis.set_axisbelow(True)
        axis.grid(axis="x", alpha=0.25)
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.tick_params(axis="y", length=0)
    axes[0].invert_yaxis()
    figure.savefig(path, dpi=160)


def main() -> None:
    """Read the simulated data and write the comparison CSV and chart."""
    summary = summarize_periods(load_system_metrics(DATA_FILE))
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    CHART_FILE.parent.mkdir(parents=True, exist_ok=True)
    save_comparison_chart(summary, CHART_FILE)
    summary.write_csv(SUMMARY_FILE, float_precision=2)
    LOG.info("Wrote %s and %s", SUMMARY_FILE, CHART_FILE)


if __name__ == "__main__":
    main()
