from pathlib import Path
import hashlib
import pytest

from psf_eval.growth_intelligence import GrowthPlatform
from psf_eval.growth_store import (
    GrowthExperiment, HookVariantRecord, GrowthPostRecord, MetricsSnapshot,
    GrowthStoreError, SQLiteGrowthStore,
)

NOW="2026-12-31T10:00:00+00:00"
MEDIA_HASH=hashlib.sha256(b"video").hexdigest()


def setup(tmp_path):
    return SQLiteGrowthStore(tmp_path/"growth.sqlite")


def experiment():
    return GrowthExperiment("exp-1","Opening test","A clearer opening improves qualified watch time",
        "new creators",GrowthPlatform.YOUTUBE_SHORTS,"talking-head-30s","improve retention",NOW)


def variant(approved_by="editor-1", variant_id="v1", role="control"):
    return HookVariantRecord(variant_id,"exp-1",variant_id,role,
        {"visual":"Show the result immediately","verbal":"Here is the result","on_screen_text":"SEE THE RESULT"},
        "Explain how the result was achieved",82.5,approved_by,NOW)


def post():
    return GrowthPostRecord("post-1","exp-1","v1",GrowthPlatform.YOUTUBE_SHORTS,
        "account-channel-a","yt-post-123",NOW,"talking-head-30s",MEDIA_HASH,"published",NOW)


def snapshot(snapshot_id="snap-1", metrics=None):
    return MetricsSnapshot(snapshot_id,"post-1",NOW,24.0,"creator_export","export://analytics/row-1",
        metrics or {"views":12000,"reach":9000,"shares":320,"saves":140,
                    "average_view_duration_seconds":22.4,"completion_rate":0.68})


def ready_store(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    store.add_variant(variant())
    store.set_experiment_status("exp-1","ready")
    store.set_experiment_status("exp-1","running")
    store.record_post(post())
    return store


def test_persists_experiment_posts_and_metrics_across_restart(tmp_path):
    store=ready_store(tmp_path)
    assert store.record_metrics(snapshot())
    reopened=SQLiteGrowthStore(tmp_path/"growth.sqlite")
    posts=reopened.list_experiment_posts("exp-1")
    metrics=reopened.list_metrics("post-1")
    assert posts[0].platform==GrowthPlatform.YOUTUBE_SHORTS
    assert posts[0].media_sha256==MEDIA_HASH
    assert metrics[0].metrics["views"]==12000
    assert metrics[0].source_ref=="export://analytics/row-1"


def test_post_requires_human_approved_variant(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    store.add_variant(variant(approved_by=None))
    with pytest.raises(GrowthStoreError,match="human approval"):
        store.record_post(post())


def test_post_requires_variant_from_same_experiment(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    store.add_variant(variant())
    invalid=GrowthPostRecord("post-1","other-exp","v1",GrowthPlatform.YOUTUBE_SHORTS,
        "acct","yt-post-invalid",NOW,"talking-head-30s",MEDIA_HASH,"published",NOW)
    with pytest.raises(GrowthStoreError,match="specified experiment"):
        store.record_post(invalid)


def test_post_platform_and_format_must_match_experiment(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    store.add_variant(variant())
    store.set_experiment_status("exp-1","ready")
    store.set_experiment_status("exp-1","running")
    invalid=GrowthPostRecord("post-1","exp-1","v1",GrowthPlatform.TIKTOK,
        "acct","yt-post-invalid",NOW,"talking-head-30s",MEDIA_HASH,"published",NOW)
    with pytest.raises(GrowthStoreError,match="platform and format"):
        store.record_post(invalid)


def test_metrics_snapshots_are_append_only_and_idempotent(tmp_path):
    store=ready_store(tmp_path)
    first=snapshot()
    assert store.record_metrics(first) is True
    assert store.record_metrics(first) is False
    conflicting=snapshot(metrics={"views":1})
    with pytest.raises(GrowthStoreError,match="conflicts"):
        store.record_metrics(conflicting)


def test_metrics_require_source_and_valid_values(tmp_path):
    store=ready_store(tmp_path)
    invalid=MetricsSnapshot("bad","post-1",NOW,24,"","",{"views":-1})
    with pytest.raises(GrowthStoreError):
        store.record_metrics(invalid)
    invalid2=MetricsSnapshot("bad2","post-1",NOW,float("nan"),"api","ref",{"views":1})
    with pytest.raises(GrowthStoreError,match="age_hours"):
        store.record_metrics(invalid2)


def test_metrics_foreign_key_requires_existing_post(tmp_path):
    store=setup(tmp_path)
    with pytest.raises(GrowthStoreError,match="existing post"):
        store.record_metrics(snapshot())


def test_experiment_status_transitions_are_enforced(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    with pytest.raises(GrowthStoreError,match="invalid experiment status"):
        store.set_experiment_status("exp-1","completed")
    store.set_experiment_status("exp-1","ready")
    store.set_experiment_status("exp-1","running")
    store.set_experiment_status("exp-1","completed")
    with pytest.raises(GrowthStoreError,match="invalid experiment status"):
        store.set_experiment_status("exp-1","running")


def test_variant_requires_all_three_hook_layers(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    bad=HookVariantRecord("v1","exp-1","h1","control",
        {"visual":"image","verbal":"line"},"payoff",80,None,NOW)
    with pytest.raises(GrowthStoreError,match="three"):
        store.add_variant(bad)


def test_rejects_timezone_naive_timestamps(tmp_path):
    store=setup(tmp_path)
    bad=GrowthExperiment("exp-1","Test","Hypothesis","audience",
        GrowthPlatform.TIKTOK,"format","objective","2026-12-31T10:00:00")
    with pytest.raises(GrowthStoreError,match="timezone"):
        store.create_experiment(bad)


def test_cannot_add_hook_variant_after_experiment_starts(tmp_path):
    store=ready_store(tmp_path)
    with pytest.raises(GrowthStoreError,match="immutable"):
        store.add_variant(variant(variant_id="late-variant",role="treatment"))


def test_published_post_requires_platform_receipt(tmp_path):
    store=setup(tmp_path)
    store.create_experiment(experiment())
    store.add_variant(variant())
    store.set_experiment_status("exp-1","ready")
    store.set_experiment_status("exp-1","running")
    invalid=GrowthPostRecord("post-1","exp-1","v1",GrowthPlatform.YOUTUBE_SHORTS,
        "account-channel-a",None,NOW,"talking-head-30s",MEDIA_HASH,"published",NOW)
    with pytest.raises(GrowthStoreError,match="platform post reference"):
        store.record_post(invalid)


def test_metrics_only_allowed_after_publication(tmp_path):
    store=ready_store(tmp_path)
    draft=GrowthPostRecord("draft-post","exp-1","v1",GrowthPlatform.YOUTUBE_SHORTS,
        "account-channel-a",None,NOW,"talking-head-30s",MEDIA_HASH,"draft",NOW)
    store.record_post(draft)
    invalid=MetricsSnapshot("draft-snap","draft-post",NOW,24.0,"creator_export",
        "export://draft",{"views":10})
    with pytest.raises(GrowthStoreError,match="published posts"):
        store.record_metrics(invalid)
