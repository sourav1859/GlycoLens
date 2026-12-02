"""Expiry cleanup and access-log redaction without storing callback codes."""

import asyncio
from contextlib import asynccontextmanager, suppress
import logging
import os

from backend.app.services.account_deletion import deletion_cleanup_lifespan
from .service import cleanup


class RedactCallback(logging.Filter):
    def filter(self, record):
        if (
            isinstance(record.args, tuple)
            and len(record.args) > 2
            and isinstance(record.args[2], str)
            and "/integrations/dexcom/" in record.args[2]
        ):
            args = list(record.args)
            args[2] = args[2].split("?", 1)[0]
            record.args = tuple(args)
        return True


logging.getLogger("uvicorn.access").addFilter(RedactCallback())


async def periodic():
    while True:
        with suppress(Exception):
            await asyncio.to_thread(cleanup)
        await asyncio.sleep(30)


@asynccontextmanager
async def application_lifespan(app):
    async with deletion_cleanup_lifespan(app):
        task = (
            asyncio.create_task(periodic()) if os.environ.get("GLYCOLENS_DEXCOM_KEY_ID") else None
        )
        try:
            yield
        finally:
            if task:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
