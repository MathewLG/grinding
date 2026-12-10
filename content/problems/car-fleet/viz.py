def visualize(v, target, position, speed):
    cars = sorted(zip(position, speed), reverse=True)
    v.array("cars (position, speed)", [list(c) for c in cars])
    stack = []
    shown = v.stack("fleet times", [])
    v.step(at="cars = sorted(zip(position, speed), reverse=True)",
           say=f"Sort cars by position, closest to the target ({target}) first. A car can only be blocked by cars ahead of it.")
    for i, (pos, spd) in enumerate(cars):
        time = (target - pos) / spd
        t = round(time, 3)
        if not stack or time > stack[-1]:
            ahead = "" if not stack else f" The fleet ahead arrives at {round(stack[-1], 3)}, earlier, so this car never catches it."
            stack.append(time)
            shown.append(t)
            v.step(at="stack.append(time)",
                   say=f"Car at {pos} (speed {spd}) alone would arrive at ({target} − {pos}) / {spd} = {t}.{ahead} It leads a new fleet.",
                   pointers={"cars (position, speed)": {"car": i}},
                   marks={"cars (position, speed)": {i: "push"}, "fleet times": {len(stack) - 1: "push"}},
                   vars={"time": t, "fleets": len(stack)})
        else:
            v.step(at="if not stack or time > stack[-1]",
                   say=f"Car at {pos} (speed {spd}) alone would arrive at {t}, no later than the fleet ahead ({round(stack[-1], 3)}). "
                       "It catches up before the target, slows down, and joins that fleet.",
                   pointers={"cars (position, speed)": {"car": i}},
                   marks={"cars (position, speed)": {i: "skip"}, "fleet times": {len(stack) - 1: "hit"}},
                   vars={"time": t, "fleets": len(stack)})
    v.step(at="return len(stack)", say=f"Each entry on the stack is one fleet: {len(stack)}.")
    return len(stack)
