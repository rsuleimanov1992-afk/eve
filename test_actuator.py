from core.action import ClickAt, NoOp, KeyPress, VK
from core.actuator import MockActuator

act = MockActuator()
act.execute([ClickAt(x=100, y=200), NoOp(reason="wait"), KeyPress(vk=VK.F1)])
print("log:", act.log)
print("count:", len(act.log))
print("last:", act.last_n(1))