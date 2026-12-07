from io import StringIO

import pytest

import flask


def test_suppressed_exception_logging():
    class SuppressedFlask(flask.Flask):
        def log_exception(self, ctx, exc_info):
            pass

    out = StringIO()
    app = SuppressedFlask(__name__)

    @app.route("/")
    def index():
        raise Exception("test")

    rv = app.test_client().get("/", errors_stream=out)
    assert rv.status_code == 500
    assert b"Internal Server Error" in rv.data
    assert not out.getvalue()


def test_deprecated_ctx_signature_warns_and_still_works():
    calls = []

    with pytest.warns(DeprecationWarning, match="log_exception"):

        class OldSignatureFlask(flask.Flask):
            def log_exception(self, exc_info):
                calls.append(exc_info)

    app = OldSignatureFlask(__name__)

    @app.route("/")
    def index():
        raise Exception("test")

    rv = app.test_client().get("/")
    assert rv.status_code == 500
    assert len(calls) == 1
