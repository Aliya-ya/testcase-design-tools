from allpairspy import AllPairs

parameters = [
    ["Win10", "Win11", "macOS", "Linux"],
    ["Chrome", "Firefox", "Edge", "Safari"],
    ["典型", "自定义"]
]

print("PAIRWISE:")
for i, pairs in enumerate(AllPairs(parameters)):
    print("{:2d}: {}".format(i, pairs))
