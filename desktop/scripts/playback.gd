extends RefCounted
## Documentary playback state, not elapsed physical time.

var chapters: Array = []
var index: int = 0
var position: float = 0.0
var playing: bool = false

func load_content() -> bool:
	var file := FileAccess.open("res://content/chapters.json", FileAccess.READ)
	if file == null:
		return false
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not parsed is Dictionary or parsed.get("schema_version") != 1:
		return false
	var records: Variant = parsed.get("chapters")
	if not records is Array or records.is_empty():
		return false
	var ids: Array = []
	for record in records:
		if not record is Dictionary:
			return false
		for key in ["id", "title", "kind", "body"]:
			if not record.get(key) is String or record[key].is_empty():
				return false
		if record["id"] in ids:
			return false
		ids.append(record["id"])
		var duration: Variant = record.get("duration_seconds")
		if not (duration is float or duration is int) or duration <= 0 or duration > 120:
			return false
	chapters = records
	select(0)
	return true

func select(chapter: int) -> void:
	index = clampi(chapter, 0, chapters.size() - 1)
	position = 0.0
	playing = false

func duration() -> float:
	return float(chapters[index]["duration_seconds"])

func seek(seconds: float) -> void:
	position = clampf(seconds, 0.0, duration())

func tick(delta: float) -> void:
	if not playing or delta <= 0:
		return
	position += delta
	while position >= duration():
		if index == chapters.size() - 1:
			position = duration()
			playing = false
			return
		position -= duration()
		index += 1
