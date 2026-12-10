def visualize(v, nums):
    n = len(nums)
    v.array("nums", nums)
    out = v.array("out", [1] * n)
    prefix = 1
    v.step(at="out = [1] * n",
           say="The product of everything except nums[i] = (product of everything to its LEFT) × (product of everything "
               "to its RIGHT). First pass: left products. Second pass: multiply in the right products.",
           vars={"prefix": prefix})
    for i in range(n):
        out[i] = prefix
        left = f"nums[0..{i - 1}]" if i else "nothing (empty product = 1)"
        v.step(at="out[i] = prefix",
               say=f"out[{i}] = product of {left} = {prefix}.",
               pointers={"nums": {"i": i}, "out": {"i": i}}, ranges={"nums": [0, i - 1]} if i else None,
               marks={"out": {i: "insert"}}, vars={"i": i, "prefix": prefix})
        prefix *= nums[i]
        v.step(at="prefix *= nums[i]",
               say=f"Fold nums[{i}] = {nums[i]} into the running left product: prefix = {prefix}.",
               pointers={"nums": {"i": i}}, ranges={"nums": [0, i]}, vars={"i": i, "prefix": prefix})
    suffix = 1
    v.step(at="suffix = 1", say="Now sweep from the right with a running product of everything to the right of i.",
           vars={"suffix": suffix})
    for i in range(n - 1, -1, -1):
        before = out[i]
        out[i] *= suffix
        right = f"nums[{i + 1}..{n - 1}]" if i < n - 1 else "nothing (1)"
        v.step(at="out[i] *= suffix",
               say=f"out[{i}] = left product {before} × right product of {right} = {suffix} → {out[i]}. "
                   f"That's the product of everything except nums[{i}].",
               pointers={"nums": {"i": i}, "out": {"i": i}},
               ranges={"nums": [i + 1, n - 1]} if i < n - 1 else None,
               marks={"out": {i: "done"}}, vars={"i": i, "suffix": suffix})
        suffix *= nums[i]
        v.step(at="suffix *= nums[i]", say=f"Fold nums[{i}] = {nums[i]} into the right product: suffix = {suffix}.",
               pointers={"nums": {"i": i}}, ranges={"nums": [i, n - 1]}, vars={"i": i, "suffix": suffix})
    v.step(at="return out", say=f"Every out[i] now combines its left and right products: {list(out)}. No division used.",
           marks={"out": {j: "match" for j in range(n)}})
    return list(out)
