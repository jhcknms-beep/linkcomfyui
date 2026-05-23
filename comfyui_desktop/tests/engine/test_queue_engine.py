import pytest
from src.engine.queue_engine import inject_prompt_into_workflow

SAMPLE_WF = {
    "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "old"}},
    "2": {"class_type": "KSampler", "inputs": {"steps": 20}},
}

SAMPLE_WF_DUAL_CLIP = {
    "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "pos"}, "_meta": {"title": "正向"}},
    "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "neg"}, "_meta": {"title": "负向"}},
    "3": {"class_type": "KSampler", "inputs": {"steps": 20}},
}


def test_inject_single_clip():
    r = inject_prompt_into_workflow(SAMPLE_WF, "new pos", "new neg")
    assert r["1"]["inputs"]["text"] == "new pos"


def test_inject_dual_clip():
    r = inject_prompt_into_workflow(SAMPLE_WF_DUAL_CLIP, "new pos", "new neg")
    assert r["1"]["inputs"]["text"] == "new pos"
    assert r["2"]["inputs"]["text"] == "new neg"


def test_inject_no_clip():
    with pytest.raises(ValueError, match="No CLIPTextEncode"):
        inject_prompt_into_workflow({"1": {"class_type": "KSampler"}}, "p", "n")
