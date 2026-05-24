import pytest
from src.engine.queue_engine import inject_prompt_into_workflow, convert_to_api_format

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


def test_inject_skips_non_dict_values():
    """Workflows may contain non-dict metadata like version strings or node lists."""
    wf = {
        "version": "0.4",
        "nodes": [{"id": 1}],
        "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "old"}},
        "2": {"class_type": "KSampler", "inputs": {"steps": 20}},
    }
    r = inject_prompt_into_workflow(wf, "new prompt", "neg")
    assert r["1"]["inputs"]["text"] == "new prompt"


def test_inject_skips_non_dict_with_dual_clip():
    wf = {
        "version": "0.4",
        "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "pos"}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "neg"}},
        "3": {"class_type": "KSampler", "inputs": {"steps": 20}},
    }
    r = inject_prompt_into_workflow(wf, "new pos", "new neg")
    assert r["1"]["inputs"]["text"] == "new pos"
    assert r["2"]["inputs"]["text"] == "new neg"


def test_convert_new_format_to_api():
    """New UI export format should be converted to old API format."""
    wf = {
        "version": 0.4,
        "nodes": [
            {
                "id": 64, "type": "CLIPTextEncode", "mode": 4,
                "inputs": [
                    {"name": "clip", "type": "CLIP", "link": 81},
                    {"name": "text", "type": "STRING", "widget": {"name": "text"}, "link": None},
                ],
                "widgets_values": ["a beautiful landscape"],
            },
            {
                "id": 39, "type": "CLIPLoader", "mode": 4,
                "inputs": [
                    {"name": "clip_name", "type": "COMBO", "widget": {"name": "clip_name"}, "link": None},
                ],
                "widgets_values": ["qwen.safetensors"],
            },
            {
                "id": 44, "type": "KSampler", "mode": 4,
                "inputs": [
                    {"name": "model", "type": "MODEL", "link": 40},
                    {"name": "positive", "type": "CONDITIONING", "link": 84},
                    {"name": "seed", "type": "INT", "widget": {"name": "seed"}, "link": None},
                ],
                "widgets_values": [12345],
            },
        ],
        "links": [
            [1, 81, 0, 64, 0, "CLIP"],
            [2, 40, 0, 44, 0, "MODEL"],
            [3, 84, 0, 44, 1, "CONDITIONING"],
        ],
    }
    result = convert_to_api_format(wf)
    assert "64" in result
    assert result["64"]["class_type"] == "CLIPTextEncode"
    assert result["64"]["inputs"]["text"] == "a beautiful landscape"
    assert result["64"]["inputs"]["clip"] == ["81", 0]
    assert result["39"]["inputs"]["clip_name"] == "qwen.safetensors"
    assert result["44"]["inputs"]["model"] == ["40", 0]
    assert result["44"]["inputs"]["positive"] == ["84", 0]
    assert result["44"]["inputs"]["seed"] == 12345


def test_convert_old_format_passthrough():
    """Old API format should pass through unchanged."""
    wf = {
        "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "hello"}},
        "2": {"class_type": "KSampler", "inputs": {"steps": 20}},
    }
    result = convert_to_api_format(wf)
    assert result["1"]["class_type"] == "CLIPTextEncode"
    assert result["1"]["inputs"]["text"] == "hello"


def test_inject_after_convert():
    """inject_prompt_into_workflow should work on converted workflow."""
    wf = {
        "version": 0.4,
        "nodes": [
            {
                "id": 64, "type": "CLIPTextEncode",
                "inputs": [
                    {"name": "clip", "type": "CLIP", "link": None},
                    {"name": "text", "type": "STRING", "widget": {"name": "text"}, "link": None},
                ],
                "widgets_values": ["old prompt"],
            },
            {
                "id": 75, "type": "CLIPTextEncode",
                "inputs": [
                    {"name": "clip", "type": "CLIP", "link": None},
                    {"name": "text", "type": "STRING", "widget": {"name": "text"}, "link": None},
                ],
                "widgets_values": ["old neg"],
            },
            {
                "id": 44, "type": "KSampler",
                "inputs": [{"name": "seed", "type": "INT", "widget": {"name": "seed"}, "link": None}],
                "widgets_values": [42],
            },
        ],
        "links": [],
    }
    api_wf = convert_to_api_format(wf)
    result = inject_prompt_into_workflow(api_wf, "new prompt", "new neg")
    assert result["64"]["inputs"]["text"] == "new prompt"
    assert result["75"]["inputs"]["text"] == "new neg"
