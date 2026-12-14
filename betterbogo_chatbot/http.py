import logging

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from psycopg_pool import ConnectionPool

from betterbogo_chatbot.ask import load
from betterbogo_chatbot.config import port, require_database_url


def serve() -> None:
    listen_port = port()
    database_url = require_database_url()
    hotlines = load("data/hotlines.toml")
    logging.info(
        "hotline card loaded count=%s; the ask route is not served yet",
        len(hotlines.lines),
    )

    pool = ConnectionPool(
        database_url,
        min_size=1,
        max_size=5,
        open=False,
    )
    pool.open(wait=True, timeout=10)

    app = FastAPI()

    @app.middleware("http")
    async def log_request(request, call_next):
        response = await call_next(request)
        logging.info("%s %s %s", request.method, request.url.path, response.status_code)
        return response

    @app.get("/health")
    def health():
        try:
            with pool.connection() as conn:
                conn.execute("SELECT 1")
        except Exception:
            logging.exception("postgres health check failed")
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return {"status": "ok"}

    logging.info("listening on 0.0.0.0:%s", listen_port)
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=listen_port,
            log_config=None,
            access_log=False,
        )
    finally:
        pool.close()
