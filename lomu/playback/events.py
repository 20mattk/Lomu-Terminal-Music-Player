# === TODO ================================================================== #

# the player announces events, without knowing who cares or is listening
# the controller will have methods subscribe to certain player events
# player publishes events to the bus
# controller drains events from the bus

# callback: any function handed to other code so it can call it later
# subscriber: a callback registered with an event bus for particular events

# player registers a callback with vlc
# controller registers a subscriber with the event bus

# =========================================================================== #


import vlc
from dataclasses import dataclass
from queue import Queue, Empty
from collections.abc import Callable
from collections import defaultdict
from ..library import Track


@dataclass(slots=True, frozen=True)
class PlaybackEvent:
    event_type: vlc.EventType
    track: Track | None = None


class EventBus:
    def __init__(self) -> None:
        self._pending: Queue[PlaybackEvent] = Queue()
        self._subscribers: defaultdict[vlc.EventType, list[Callable]] = (
            defaultdict(list)
        )

    def subscribe(self, event_type: vlc.EventType, callback: Callable) -> None:
        if callback not in self._subscribers[event_type]:
            self._subscribers[event_type].append(callback)

    def unsubscribe(
        self,
        event_type: vlc.EventType,
        callback: Callable
    ) -> None:
        callbacks: list[Callable] | None = self._subscribers.get(event_type)
        if callbacks is None or callback not in callbacks:
            return
        callbacks.remove(callback)
        if not callbacks:
            del self._subscribers[event_type]

    def publish(self, event: PlaybackEvent) -> None:
        self._pending.put(event)

    def drain(self) -> None:
        while True:
            try:
                event: PlaybackEvent = self._pending.get_nowait()
            except Empty:
                break
            to_call: list[Callable] = list(
                self._subscribers.get(event.event_type, [])
            )
            for subscriber in to_call:
                try:
                    subscriber(event)
                except Exception as e:
                    pass
                    # print(f"Could not call {subscriber}: {e}")
