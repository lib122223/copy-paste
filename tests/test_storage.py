import sys
import os
import json
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import storage


def setup_function():
    if os.path.exists(storage.DB_PATH):
        os.remove(storage.DB_PATH)
    storage.init_db()


def test_init_db():
    assert os.path.exists(storage.DB_PATH)
    assert storage.get_setting("retention_days") == "3"


def test_add_text():
    tid = storage.add_text("hello world", "test_app")
    assert tid > 0
    last = storage.last_record()
    assert last["type"] == "text"
    assert last["content"] == "hello world"


def test_add_image():
    png_byte = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
    tid = storage.add_image(png_byte, "paint")
    assert tid > 0
    last = storage.last_record()
    assert last["type"] == "image"
    assert os.path.exists(last["image_path"])
    os.remove(last["image_path"])


def test_query_list_order():
    storage.add_text("first")
    time.sleep(0.1)
    storage.add_text("second")
    items = storage.query_list()
    assert items[0]["content"] == "second"
    assert items[1]["content"] == "first"


def test_pin_and_unpin():
    tid = storage.add_text("pin me")
    storage.pin_item(tid, True)
    storage.add_text("normal")
    items = storage.query_list()
    assert items[0]["id"] == tid
    assert items[0]["pinned"] == 1


def test_search():
    storage.add_text("apple pie")
    storage.add_text("banana bread")
    storage.add_text("cherry pie")
    results = storage.query_list(search="pie")
    assert len(results) == 2


def test_delete_text():
    tid = storage.add_text("delete me")
    storage.delete_item(tid)
    assert storage.last_record() is None or storage.last_record()["id"] != tid


def test_delete_image_removes_file():
    tid = storage.add_image(b'\x89PNG\r\n\x1a\n' + b'\x00' * 100)
    path = storage.last_record()["image_path"]
    storage.delete_item(tid)
    assert not os.path.exists(path)


def test_count():
    storage.add_text("a")
    storage.add_text("b")
    assert storage.get_count() == 2


def test_settings():
    storage.set_setting("retention_days", "5")
    assert storage.get_setting("retention_days") == "5"
    storage.set_setting("retention_days", "3")


def test_blacklist():
    storage.set_blacklist(["notepad.exe", "password_manager.exe"])
    bl = storage.get_blacklist()
    assert "notepad.exe" in bl
    assert len(bl) == 2
    storage.set_blacklist([])


def test_cleanup_expired():
    storage.set_setting("retention_days", "0")
    storage.add_text("old item")
    storage.cleanup_expired()
    assert storage.get_count() == 0
    storage.set_setting("retention_days", "3")


def test_cleanup_does_not_remove_pinned():
    storage.set_setting("retention_days", "0")
    tid = storage.add_text("pinned item")
    storage.pin_item(tid, True)
    storage.cleanup_expired()
    assert storage.get_count() == 1
    storage.set_setting("retention_days", "3")


if __name__ == "__main__":
    tests = [
        test_init_db, test_add_text, test_add_image, test_query_list_order,
        test_pin_and_unpin, test_search, test_delete_text, test_delete_image_removes_file,
        test_count, test_settings, test_blacklist, test_cleanup_expired,
        test_cleanup_does_not_remove_pinned,
    ]
    passed = 0
    for t in tests:
        setup_function()
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} passed")
