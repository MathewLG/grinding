from collections import deque

INF = 2147483647


def visualize(v, rooms):
    rows, cols = len(rooms), len(rooms[0])
    show = [["▓" if x == -1 else "∞" if x == INF else x for x in row] for row in rooms]
    v.grid("rooms (▓ wall, ∞ not reached yet)", show)
    G = "rooms (▓ wall, ∞ not reached yet)"
    queue = deque((r, c) for r in range(rows) for c in range(cols) if rooms[r][c] == 0)
    gates = list(queue)
    v.step(at="queue = deque(", say=f"Put all {len(gates)} gate(s) in the queue at distance 0. Expanding from every gate at once, "
           "layer by layer, means the first time a room is reached, it's from its closest gate.",
           marks={G: {g: "hit" for g in gates}})
    budget = [110]
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] == INF:
                rooms[nr][nc] = rooms[r][c] + 1
                show[nr][nc] = rooms[nr][nc]
                queue.append((nr, nc))
                if budget[0] > 0:
                    budget[0] -= 1
                    v.step(at="rooms[nr][nc] = rooms[r][c] + 1", say=f"({nr}, {nc}) is reached for the first time from ({r}, {c}), "
                           f"so its distance is {rooms[r][c]} + 1 = {rooms[nr][nc]}. Rooms already filled keep their (smaller) distance.",
                           marks={G: {(nr, nc): "insert", (r, c): "active"}})
    v.step(at="r, c = queue.popleft()", say="The queue is empty: every reachable room holds its distance to the nearest gate; "
           "rooms no gate can reach stay ∞.")
    return rooms
