import pytest

from psf_eval.growth_csv import GrowthCSVError, parse_metrics_csv


def parse(path, **overrides):
    args=dict(post_id_column="Post ID",captured_at_column="Captured At",
        age_hours_column="Age Hours",
        metric_columns={"views":"Views","shares":"Shares","avg_watch":"Average Watch"},
        source="creator_export",source_ref_prefix="creator-export-2026-12")
    args.update(overrides)
    return parse_metrics_csv(path,**args)


def test_parses_export_with_explicit_mapping_and_provenance(tmp_path):
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "post-1,2026-12-31T10:00:00+00:00,24,1000,30,18.5\n",encoding="utf-8")
    result=parse(path)
    assert result.rows_read==1
    assert result.snapshots[0].metrics=={"views":1000,"shares":30,"avg_watch":18.5}
    assert result.snapshots[0].source_ref.startswith("creator-export-2026-12:")
    assert result.snapshots[0].snapshot_id.startswith("csv-")


def test_missing_metrics_stay_missing_not_zero(tmp_path):
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "post-1,2026-12-31T10:00:00+00:00,24,1000,,\n",encoding="utf-8")
    result=parse(path)
    assert result.snapshots[0].metrics=={"views":1000}


def test_rejects_missing_column_mapping(tmp_path):
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Views\npost-1,10\n",encoding="utf-8")
    with pytest.raises(GrowthCSVError,match="missing required columns"):
        parse(path)


def test_rejects_invalid_negative_metric(tmp_path):
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "post-1,2026-12-31T10:00:00+00:00,24,-1,0,1\n",encoding="utf-8")
    with pytest.raises(GrowthCSVError,match="non-negative"):
        parse(path)


def test_rejects_malformed_numeric_metric(tmp_path):
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "post-1,2026-12-31T10:00:00+00:00,24,one,0,1\n",encoding="utf-8")
    with pytest.raises(GrowthCSVError,match="numeric"):
        parse(path)


def test_rejects_duplicate_headers_and_extra_columns(tmp_path):
    duplicate=tmp_path/"duplicate.csv"
    duplicate.write_text("Post ID,Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "p,p,2026-12-31T10:00:00+00:00,24,10,1,2\n",encoding="utf-8")
    with pytest.raises(GrowthCSVError,match="duplicate"):
        parse(duplicate)
    extra=tmp_path/"extra.csv"
    extra.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "p,2026-12-31T10:00:00+00:00,24,10,1,2,unexpected\n",encoding="utf-8")
    with pytest.raises(GrowthCSVError,match="extra columns"):
        parse(extra)


def test_rejects_empty_file_and_file_over_limit(tmp_path):
    empty=tmp_path/"empty.csv"; empty.write_text("")
    with pytest.raises(GrowthCSVError,match="empty"):
        parse(empty)
    big=tmp_path/"big.csv"; big.write_text("x"*100)
    with pytest.raises(GrowthCSVError,match="size limit"):
        parse(big,max_bytes=20)


def test_rejects_timezone_naive_capture_time_when_persisted(tmp_path):
    from psf_eval.growth_store import GrowthExperiment, GrowthPlatform, GrowthStoreError, SQLiteGrowthStore
    path=tmp_path/"analytics.csv"
    path.write_text("Post ID,Captured At,Age Hours,Views,Shares,Average Watch\n"
        "post-1,2026-12-31T10:00:00,24,10,1,2\n",encoding="utf-8")
    parsed=parse(path)
    store=SQLiteGrowthStore(tmp_path/"growth.sqlite")
    with pytest.raises(GrowthStoreError,match="timezone"):
        store.record_metrics(parsed.snapshots[0])
