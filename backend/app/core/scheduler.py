"""APScheduler setup: hourly hold-sweep and weekly (Monday) payout batch.

Uses a Redis-based advisory lock so that only one worker fires each job in a
multi-worker deployment (design.md: "Scheduling host" decision).
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from redis.asyncio import Redis

from app.core.config import settings
from app.core.db import AsyncSessionLocal
from app.services.ledger import sweep_holds
from app.services.payout import run_weekly_batch

logger = logging.getLogger(__name__)

SWEEP_HOLDS_LOCK_KEY = "lock:scheduler:sweep_holds"
WEEKLY_PAYOUT_LOCK_KEY = "lock:scheduler:weekly_payout"

# Lock TTL: long enough to cover a single job run, short enough that a crashed
# worker doesn't permanently block future runs.
LOCK_TTL_SECONDS = 60 * 30


async def _acquire_lock(redis: Redis, key: str, ttl: int = LOCK_TTL_SECONDS) -> bool:
    """Acquire a Redis lock via `SET key value NX EX ttl`.

    Returns True if this worker acquired the lock (and should run the job),
    False if another worker already holds it.
    """
    acquired = await redis.set(key, "1", nx=True, ex=ttl)
    return bool(acquired)


async def _release_lock(redis: Redis, key: str) -> None:
    await redis.delete(key)


async def run_sweep_holds_job() -> None:
    """Hourly job: release `pending` funds past their 7-day hold (PR3)."""
    redis = Redis.from_url(settings.REDIS_URL)
    try:
        if not await _acquire_lock(redis, SWEEP_HOLDS_LOCK_KEY):
            logger.info("sweep_holds: lock held by another worker, skipping")
            return

        try:
            async with AsyncSessionLocal() as session:
                released = await sweep_holds(session, now=datetime.now(timezone.utc))
                await session.commit()
                logger.info("sweep_holds: released %d ledger entries", len(released))
        finally:
            await _release_lock(redis, SWEEP_HOLDS_LOCK_KEY)
    finally:
        await redis.aclose()


async def run_weekly_payout_job() -> None:
    """Monday job: run the weekly payout batch (payout: Weekly Payout Batch)."""
    redis = Redis.from_url(settings.REDIS_URL)
    try:
        if not await _acquire_lock(redis, WEEKLY_PAYOUT_LOCK_KEY):
            logger.info("weekly_payout: lock held by another worker, skipping")
            return

        try:
            async with AsyncSessionLocal() as session:
                batch = await run_weekly_batch(session, run_date=datetime.now(timezone.utc).date())
                await session.commit()
                logger.info("weekly_payout: batch %s total=%s", batch.id, batch.total)
        finally:
            await _release_lock(redis, WEEKLY_PAYOUT_LOCK_KEY)
    finally:
        await redis.aclose()


def create_scheduler() -> AsyncIOScheduler:
    """Create (but do not start) the application scheduler with both jobs
    registered: hourly `sweep_holds` and Monday `run_weekly_batch`."""
    scheduler = AsyncIOScheduler(timezone="UTC")

    scheduler.add_job(
        run_sweep_holds_job,
        trigger=CronTrigger(minute=0),  # top of every hour
        id="sweep_holds",
        replace_existing=True,
    )

    scheduler.add_job(
        run_weekly_payout_job,
        trigger=CronTrigger(day_of_week="mon", hour=0, minute=0),  # every Monday 00:00 UTC
        id="weekly_payout",
        replace_existing=True,
    )

    return scheduler
