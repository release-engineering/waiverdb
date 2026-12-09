# SPDX-License-Identifier: GPL-2.0+

from unittest.mock import MagicMock, patch

from waiverdb.tracing import init_tracing


def test_init_tracing_merges_otel_resource_attributes(monkeypatch):
    monkeypatch.setenv("OTEL_RESOURCE_ATTRIBUTES", "deployment.environment.name=dev")
    app = MagicMock()
    app.config = {
        "OTEL_EXPORTER_OTLP_METRICS_ENDPOINT": "http://collector:4318/v1/traces",
        "OTEL_EXPORTER_SERVICE_NAME": "waiverdb",
    }

    with (
        patch("waiverdb.tracing.TracerProvider") as mock_provider,
        patch("waiverdb.tracing.OTLPSpanExporter"),
        patch("waiverdb.tracing.BatchSpanProcessor"),
        patch("waiverdb.tracing.FlaskInstrumentor"),
        patch("waiverdb.tracing.SQLAlchemyInstrumentor"),
        patch("waiverdb.tracing.trace.set_tracer_provider"),
    ):
        init_tracing(app, engine=MagicMock())

    resource = mock_provider.call_args.kwargs["resource"]
    assert resource.attributes["service.name"] == "waiverdb"
    assert resource.attributes["deployment.environment.name"] == "dev"
