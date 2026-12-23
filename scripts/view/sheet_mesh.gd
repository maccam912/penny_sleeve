class_name SheetMesh
extends RefCounted
## A flat grid with UVs from 0 to 1. The shaders give it its size and shape.

static var _made := {}


static func grid(columns: int, rows: int) -> ArrayMesh:
	var key := Vector2i(columns, rows)
	if _made.has(key):
		return _made[key]
	var points := PackedVector2Array()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	for y in rows + 1:
		for x in columns + 1:
			var uv := Vector2(float(x) / columns, float(y) / rows)
			uvs.append(uv)
			points.append((uv - Vector2(0.5, 0.5)) * 800.0)
	for y in rows:
		for x in columns:
			var a := y * (columns + 1) + x
			index.append_array([a, a + 1, a + columns + 1, a + 1, a + columns + 2, a + columns + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	_made[key] = mesh
	return mesh


static func node(columns: int, rows: int, material: ShaderMaterial) -> MeshInstance2D:
	var made := MeshInstance2D.new()
	made.mesh = grid(columns, rows)
	made.material = material
	return made
