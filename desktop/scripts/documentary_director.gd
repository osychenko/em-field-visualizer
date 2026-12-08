extends RefCounted
## Fixed documentary camera choreography for the introductory Earth tour.
## All positions are artistic view coordinates, not physical measurements.

const TRACKS := [
	[Vector3(0.40, 0.20, 4.2), Vector3(0.95, 0.35, 3.6)],
	[Vector3(0.95, 0.35, 3.6), Vector3(1.45, 0.15, 2.9)],
	[Vector3(1.45, 0.15, 2.9), Vector3(2.05, 0.40, 4.5)],
	[Vector3(2.05, 0.40, 4.5), Vector3(2.05, 0.40, 4.5)],
	[Vector3(2.05, 0.40, 4.5), Vector3(2.40, 0.28, 4.2)],
	[Vector3(0.20, 0.10, 4.2), Vector3(0.20, 0.10, 2.7)]
]
const CAPTIONS := [
	["A planetary perspective", "A thin luminous atmosphere"],
	["Changing the viewing scale", "A closer view is not a microscopic simulation"],
	["Observe, explain, distinguish", "Illustrations are not measurements"],
	["A high-altitude nuclear event: historical context", "Energy release is represented by a symbolic title"],
	["Gamma radiation is invisible to the human eye", "The rings are a graphic symbol, not wavefronts"],
	["From the planetary view to a compressed diagram", "Atmosphere and microscopic interactions: distinct scales"]
]

func pose(index: int, fraction: float) -> Vector3:
	var t := clampf(fraction, 0.0, 1.0)
	if index == 5:
		t = clampf(t / 0.31, 0.0, 1.0)
	var eased := t*t*(3.0-2.0*t)
	var start: Vector3 = TRACKS[index][0]
	var finish: Vector3 = TRACKS[index][1]
	return start.lerp(finish, eased)

func caption(index: int, fraction: float) -> String:
	return CAPTIONS[index][0 if fraction < 0.5 else 1]
