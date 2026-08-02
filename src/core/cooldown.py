from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Self

# Timezone required
tz = UTC


class CoolDown:
    _created: datetime
    _expires: datetime | None = None
    _duration: int | None = None

    def __init__(
        self,
        start: datetime | None = None,
        end: datetime | None = None,
        duration: int | None = None,
    ) -> None:
        self._created = start or datetime.now(tz=tz)
        if end is not None:
            self._expires = end
            self._duration = int((self._expires - self._created).total_seconds())
        else:
            self._duration = duration
            if duration is not None:
                self._expires = self._created + timedelta(seconds=duration)

    @property
    def created(self) -> datetime:
        return self._created

    @property
    def expires(self) -> datetime | None:
        return self._expires

    @expires.setter
    def expires(self, value: datetime | None) -> None:
        if value is None:
            self._expires = None
            self._duration = None
        else:
            self._expires = max(value, self._created)
            assert self._expires is not None
            self._duration = int((self._expires - self._created).total_seconds())

    @property
    def duration(self) -> int | None:
        return self._duration

    def is_active(self) -> bool:
        now = datetime.now(tz=tz)
        if self.expires is not None:
            return self.created <= now < self.expires
        else:
            return self.created <= now

    def is_expired(self) -> bool:
        now = datetime.now(tz=tz)
        if self.expires is not None:
            return now >= self.expires
        return False

    def add_seconds(self, duration: float) -> Self:
        if self.duration is not None:
            duration = int(duration)
            self._duration += duration
            self._expires += timedelta(seconds=duration)
        return self

    def stop(self) -> Self:
        now = datetime.now(tz=tz)
        self._expires = now
        self._duration = int((now - self._created).total_seconds())
        return self

    def __eq__(self, other: Self) -> bool:
        return self._expires == other._expires

    def __lt__(self, other: Self) -> bool:
        if self._expires is None:
            return False
        if other._expires is None:
            return True
        return self._expires < other._expires

    def __add__(self, other: float) -> Self:
        self.add_seconds(other)
        return self


@dataclass
class CoolDownContainer:
    cooldowns: dict[str, CoolDown] = field(default_factory=dict, init=False, repr=False)

    def has_active_cooldown(self, scope: str) -> bool:
        if scope in self.cooldowns:
            if self.cooldowns[scope].is_expired():
                del self.cooldowns[scope]
                return False
            return self.cooldowns[scope].is_active()
        return False

    def add_cooldown(
        self,
        scope: str,
        seconds: float | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> Self:
        if seconds is None and end is None:
            self.cooldowns[scope] = CoolDown()
        elif self.has_active_cooldown(scope):
            if start is not None:
                self.cooldowns[scope].expires = end
            elif seconds and seconds > 0:
                self.cooldowns[scope] += seconds
        elif start is not None:
            self.cooldowns[scope] = CoolDown(start=start, end=end)
        elif seconds and seconds > 0:
            self.cooldowns[scope] = CoolDown(duration=int(seconds))
        return self

    def remove_cooldown(self, scope: str) -> Self:
        if self.has_active_cooldown(scope):
            self.cooldowns[scope].stop()
        return self
