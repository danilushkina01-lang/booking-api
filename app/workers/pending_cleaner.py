import asyncio

class PendingCleaner:
    def __init__(self):
        self._task = None
        self._stopping = asyncio.Event()

    async def start(self):
        self._task = asyncio.create_task(self._run())

    async def stop(self):
        self._stopping.set()
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _run(self):
        while not self._stopping.is_set():
            try:
                await self._cancel_expired()
            except Exception:
                pass  # логируйте
            await asyncio.sleep(30)

    async def _cancel_expired(self):
        async with SessionLocal() as session:
            async with session.begin():
                cutoff = datetime.now(timezone.utc) - timedelta(minutes=15)
                await session.execute(
                    update(Booking)
                    .where(Booking.status == BookingStatus.pending, Booking.created_at < cutoff)
                    .values(status=BookingStatus.cancelled)
                )
