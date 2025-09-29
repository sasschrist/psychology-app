import os

def init_sentry() -> None:
    dsn = os.getenv("SENTRY_DSN", "")
    if not dsn:
        return
    try:
        import sentry_sdk
        sentry_sdk.init(
            dsn=dsn,
            traces_sample_rate=float(os.getenv("SENTRY_TRACES", "0.1")),
            environment=os.getenv("APP_ENV", "local"),
        )
    except Exception:
        # Fail open — telemetry should never break the app
        pass

