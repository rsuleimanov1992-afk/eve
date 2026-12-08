from core.action import ClickAt, NoOp
from core.actuator import MockActuator
from core.runtime import Runtime
from core.source import MockSource

class StubPack:
    """Простой пакет: если в доке — клик Undock, иначе NoOp."""
    def tick(self, gs):
        if gs.station_window and gs.station_window.undock_button:
            return [ClickAt.at(gs.station_window.undock_button.total_display_region, reason="undock")]
        return [NoOp(reason="waiting")]

src = MockSource.from_file(r"samples\docked.json")
act = MockActuator()
rt = Runtime(src, StubPack(), act, tick_ms=10, verbose=False)

rt.run_n(3)

print("ticks:", rt.total_ticks)
print("actions:", act.log)
print("last_gs has station:", rt.last_gs.station_window is not None)