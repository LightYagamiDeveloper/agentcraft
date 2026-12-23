import hashlib
import importlib.util
import pathlib


def _load_sync():
    path = pathlib.Path(__file__).resolve().parents[1] / "sync.py"
    spec = importlib.util.spec_from_file_location("sync_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_digest_bytes_returns_expected_hex():
    mod = _load_sync()
    assert mod.digest_bytes(b"hello") == hashlib.sha256(b"hello").hexdigest()


def test_digest_bytes_python38_compat():
    # Simulate Python 3.8 where hashlib.sha256 does not accept usedforsecurity.
    real_sha256 = hashlib.sha256

    def fake_sha256(data=b"", *args, **kwargs):
        if "usedforsecurity" in kwargs:
            raise TypeError("usedforsecurity")
        return real_sha256(data, *args, **kwargs)

    mod = _load_sync()
    original_version = mod.sys.version_info
    hashlib.sha256 = fake_sha256
    try:
        mod.sys.version_info = (3, 8, 0)
        assert mod.digest_bytes(b"hello") == real_sha256(b"hello").hexdigest()
    finally:
        mod.sys.version_info = original_version
        hashlib.sha256 = real_sha256


if __name__ == "__main__":
    test_digest_bytes_returns_expected_hex()
    test_digest_bytes_python38_compat()
    print("ok")
