import vlc
from dataclasses import dataclass
from queue import Queue, Empty
from collections.abc import Callable
from collections import defaultdict
from ..library import Track


@dataclass(slots=True, frozen=True)
class PlaybackEvent:
    """
    Represents the playback event payload that is published by the player.

    Attributes:
        event_type (vlc.EventType): The event type of the published event.
        track (Track | None): Track object assosicated with the playback event.
    """
    event_type: vlc.EventType
    track: Track | None = None


class EventBus:
    """
    A bus to track the order of playback events and the subscribers who listen
    to them.

    Playback events are ordered in a queue.
    Subscribers are organized into a dictionary by the event type they sub to.

    The player publishes PlaybackEvents to the EventBus queue, without knowing
    who is registered to listen for them.

    The controller will subscribe chosen methods to certain PlayerEvents, and
    will drain PlaybackEvents from the EventBus queue to trigger callbacks.
    """
    def __init__(self) -> None:
        self._pending: Queue[PlaybackEvent] = Queue()
        self._subscribers: defaultdict[int, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: vlc.EventType, callback: Callable) -> None:
        """
        Register a callback function to listen for a specific type of event.

        Arguments:
            event_type (vlc.EventType): The type of VLC event to listen to.
            callback (Callable): The callback function to call when triggered.

        Returns:
            (None)
        """
        if callback not in self._subscribers[event_type.value]:
            self._subscribers[event_type.value].append(callback)

    def unsubscribe(
        self,
        event_type: vlc.EventType,
        callback: Callable
    ) -> None:
        """
        Remove a callback function from listening for a specific event type.

        Arguments:
            event_type (vlc.EventType): The type of VLC event to un-listen to.
            callback (Callable): The callback function to stop listening.
        """
        callbacks: list[Callable] | None = self._subscribers.get(
            event_type.value
        )
        if callbacks is None or callback not in callbacks:
            return
        callbacks.remove(callback)
        if not callbacks:
            del self._subscribers[event_type.value]

    def publish(self, event: PlaybackEvent) -> None:
        """
        Publish a playback event to the EventBus queue (to be drained later).

        Arguments:
            event (PlaybackEvent): The PlaybackEvent to put in the queue.
        """
        self._pending.put(event)

    def drain(self) -> None:
        """
        Drain the next PlaybackEvent from the EventBus queue.
        Call all callbacks that are registered subscribers to that event type.
        """
        while True:
            try:
                event: PlaybackEvent = self._pending.get_nowait()
            except Empty:
                break
            to_call: list[Callable] = list(
                self._subscribers.get(event.event_type.value, [])
            )
            for subscriber in to_call:
                try:
                    subscriber(event)
                except Exception as e:
                    pass
                    # print(f"Could not call {subscriber}: {e}")
