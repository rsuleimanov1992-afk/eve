from core.action import NoOp
from core.actuator import MockActuator
from core.runtime import Runtime
from core.source import SanderlingSource

class EchoPack:
    def tick(self, gs):
        if gs.station_window:
            return [NoOp(reason="docked")]
        if gs.ship_ui:
            mt = gs.ship_ui.indication.maneuver_type if gs.ship_ui.indication else None
            return [NoOp(reason=f"in_space maneuver={mt}")]
        return [NoOp(reason="unknown")]

src = SanderlingSource(pid=600)
act = MockActuator()
rt = Runtime(src, EchoPack(), act, tick_ms=500, verbose=True)

rt.run_n(5)
print("---")
for a in act.log:
    print(" ", a)