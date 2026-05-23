import pytest
from src.engine.task_item import TaskItem, TaskStatus


def test_task_item_creation():
    item = TaskItem(prompt="a cat", negative_prompt="bad", workflow_path="w.json", output_dir="/out")
    assert item.prompt == "a cat"
    assert item.negative_prompt == "bad"
    assert item.workflow_path == "w.json"
    assert item.output_dir == "/out"
    assert item.status == TaskStatus.PENDING
    assert item.image_count == 1
    assert item.image_size == (512, 512)
    assert item.parameter_overrides == {}
    assert item.filename_pattern == "{date}/{prompt_20}_{index}"


def test_prompt_summary_long():
    item = TaskItem(prompt="a" * 50, workflow_path="w.json", output_dir="/out")
    s = item.prompt_summary()
    assert len(s) <= 43 and s.endswith("...")


def test_prompt_summary_short():
    item = TaskItem(prompt="hello", workflow_path="w.json", output_dir="/out")
    assert item.prompt_summary() == "hello"


def test_to_dict_and_from_dict():
    item = TaskItem(prompt="cat", negative_prompt="bad", workflow_path="w.json",
                    output_dir="/out", image_count=3, image_size=(1024, 768),
                    filename_pattern="{index}", parameter_overrides={"steps": 30})
    item.status = TaskStatus.FAILED
    item.error_message = "err"
    d = item.to_dict()
    assert d["image_size"] == [1024, 768]
    assert d["status"] == "failed"

    restored = TaskItem.from_dict(d)
    assert restored.prompt == "cat"
    assert restored.image_size == (1024, 768)
    assert restored.status == TaskStatus.FAILED
    assert restored.error_message == "err"
