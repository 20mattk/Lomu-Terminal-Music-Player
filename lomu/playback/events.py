# === TODO ================================================================== #

# lomu/
# └── playback/
#     ├── __init__.py
#     ├── context.py     # Track scope/eligibility for current playback session
#     ├── queue.py       # Ordering and shuffling of Tracks in the Queue
#     ├── controller.py  # Track playback state (play/next, etc, send to Player)
#     ├── player.py      # Audio playback with VLC and event reporting
#     └── events.py      # Defines events to be reported by the Player

# the player announces events, without knowing who cares or is listening
# the controller will have methods subscribe to certain player events
# player publishes events to the bus
# controller drains events from the bus

# callback: any function handed to other code so it can call it later
# subscriber: a callback registered with an event bus for particular events

# player registers a callback with vlc
# controller registers a subscriber with the event bus

# Structure
# 1. EventType: the VLC event kinds - a list of things which can happen
# 2. PlaybackEvent: the event record with a payload contract written in the
#    module docstring - one thing that did happen ("this track ended")
# 3. EventBus: an inbox, subscriber list, `publish`, and `drain` - the
#    messenger that holds and delivers those events (a normal class)

# =========================================================================== #


import vlc
from enum import Enum, auto
from dataclasses import dataclass
from queue import Queue
from collections.abc import Callable
from collections import defaultdict
from ..library import Track


class EventType(Enum):
    # media-related
    MediaFreed = vlc.EventType.MediaFreed
    MediaStateChanged = vlc.EventType.MediaStateChanged 
    MediaPlayerMediaChanged = vlc.EventType.MediaPlayerMediaChanged 

    # state-related
    MediaPlayerNothingSpecial = vlc.EventType.MediaPlayerNothingSpecial 
    MediaPlayerOpening = vlc.EventType.MediaPlayerOpening 
    MediaPlayerBuffering = vlc.EventType.MediaPlayerBuffering 
    MediaPlayerPlaying = vlc.EventType.MediaPlayerPlaying 
    MediaPlayerPaused = vlc.EventType.MediaPlayerPaused 
    MediaPlayerStopped = vlc.EventType.MediaPlayerStopped 
    MediaPlayerEndReached = vlc.EventType.MediaPlayerEndReached 
    MediaPlayerEncounteredError = vlc.EventType.MediaPlayerEncounteredError 

    # seeking
    MediaPlayerForward = vlc.EventType.MediaPlayerForward 
    MediaPlayerBackward = vlc.EventType.MediaPlayerBackward 

    # volume
    MediaPlayerMuted = vlc.EventType.MediaPlayerMuted 
    MediaPlayerUnmuted = vlc.EventType.MediaPlayerUnmuted 
    MediaPlayerAudioVolume = vlc.EventType.MediaPlayerAudioVolume 
    MediaPlayerAudioDevice = vlc.EventType.MediaPlayerAudioDevice 
    

@dataclass(slots=True, frozen=True)
class PlaybackEvent:
    event_type: EventType
    track: Track | None = None


class EventBus:
    def __init__(self) -> None:
        self.event_bus: Queue[PlaybackEvent] = Queue()
        self.subscribers: defaultdict[EventType, set[Callable]] = (
            defaultdict(set)
        )

    def subscribe(self, event_type: EventType, callback: Callable):
        event_bus[event_type].add(callback)

    def unsubscribe(self):
        raise NotImplementedError

    def publish(self):
        raise NotImplementedError

    def drain(self):
        raise NotImplementedError

