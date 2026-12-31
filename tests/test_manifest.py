from psf_eval.manifest import validate_clip_manifest

def test_valid_manifest():
    clip = {"clip_id":"c1","source_id":"s1","rights_record_id":"r1","file_path":"/runtime/c1.mp4","start_seconds":2,"end_seconds":18}
    assert validate_clip_manifest({"schema_version":"1.0","clips":[clip]}) == []
def test_duplicate_and_invalid_times():
    clip = {"clip_id":"c","source_id":"s","rights_record_id":"r","file_path":"/tmp/a.mp4","start_seconds":9,"end_seconds":2}
    errors = validate_clip_manifest({"schema_version":"1.0","clips":[clip,dict(clip)]})
    assert any("duplicate clip_id" in e for e in errors)
    assert sum("start_seconds < end_seconds" in e for e in errors) == 2
def test_relative_path_rejected():
    clip = {"clip_id":"c","source_id":"s","rights_record_id":"r","file_path":"videos/a.mp4","start_seconds":0,"end_seconds":10}
    assert any("absolute runtime path" in e for e in validate_clip_manifest({"schema_version":"1.0","clips":[clip]}))
