def visualize(v, people, limit):
    people.sort()
    v.array("people", people)
    l, r = 0, len(people) - 1
    boats = 0
    v.step(at="people.sort()", say=f"Sorted: {people}. The lightest are on the left, the heaviest on the right. Each boat holds at most 2 people and {limit} kg.",
           pointers={"people": {"l": l, "r": r}}, vars={"limit": limit})
    done = {}
    while l <= r:
        p = {"people": {"l": l, "r": r}}
        if l < r and people[l] + people[r] <= limit:
            v.step(at="l += 1  # the lightest rides along",
                   say=f"{people[r]} + {people[l]} = {people[l] + people[r]} ≤ {limit}: the heaviest ({people[r]}) shares a boat with the lightest ({people[l]}).",
                   pointers=p, marks={"people": {**done, l: "match", r: "match"}}, vars={"boats": boats + 1})
            done[l] = "done"
            l += 1
        elif l < r:
            v.step(at="r -= 1  # the heaviest always leaves",
                   say=f"{people[r]} + {people[l]} = {people[l] + people[r]} > {limit}: if {people[r]} can't share with the lightest, they can't share with anyone. Alone.",
                   pointers=p, marks={"people": {**done, r: "miss"}}, vars={"boats": boats + 1})
        else:
            v.step(at="r -= 1  # the heaviest always leaves", say=f"Only {people[r]} is left: one more boat.",
                   pointers=p, marks={"people": {**done, r: "active"}}, vars={"boats": boats + 1})
        done[r] = "done"
        r -= 1
        boats += 1
    v.step(at="return boats", say=f"Everyone is rescued with {boats} boats.", marks={"people": done}, vars={"boats": boats})
    return boats
