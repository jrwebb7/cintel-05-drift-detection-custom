import polars as pl

from cintel.portal_drift import summarize_periods


def test_request_weighted_metrics_distinguish_traffic_from_slower_service() -> None:
    metrics = pl.DataFrame(
        {
            "period": [
                "reference",
                "reference",
                "traffic_only",
                "traffic_only",
                "degraded_service",
                "degraded_service",
            ],
            "requests": [20, 80, 40, 160, 40, 160],
            "errors": [0, 4, 0, 8, 4, 12],
            "total_latency_ms": [1000, 8000, 2000, 16000, 3000, 20000],
        }
    )

    reference, traffic_only, degraded_service = summarize_periods(metrics).to_dicts()

    assert reference["mean_latency_ms_per_request"] == 90.0
    assert reference["error_rate_pct"] == 4.0
    assert traffic_only["total_latency_ms"] == 2 * reference["total_latency_ms"]
    assert traffic_only["latency_change_ms"] == 0.0
    assert traffic_only["error_rate_change_pp"] == 0.0
    assert traffic_only["latency_drift"] is False
    assert traffic_only["error_rate_drift"] is False
    assert degraded_service["latency_change_ms"] == 25.0
    assert degraded_service["error_rate_change_pp"] == 4.0
    assert degraded_service["latency_drift"] is True
    assert degraded_service["error_rate_drift"] is True
