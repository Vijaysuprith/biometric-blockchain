"""Tests for the triple-AES layer used before embedding data in a fingerprint."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from biometric.secret_sharing import SecretSharingFingerprint  # noqa: E402


@pytest.fixture
def ssf():
    return SecretSharingFingerprint()


@pytest.mark.parametrize("message", ["hello", "", "unicode ✓ ಕನ್ನಡ", "x" * 500])
def test_triple_aes_round_trip(ssf, message):
    metadata = ssf.triple_encrypt(message)
    assert ssf.triple_decrypt(metadata) == message


def test_each_layer_uses_unique_key_and_iv(ssf):
    assert len(set(ssf.keys)) == 3
    assert len(set(ssf.ivs)) == 3
    assert all(len(k) == 32 for k in ssf.keys)  # AES-256
    assert all(len(iv) == 16 for iv in ssf.ivs)


def test_ciphertext_does_not_contain_plaintext(ssf):
    metadata = ssf.triple_encrypt("top-secret-message")
    assert "top-secret-message" not in metadata["data"]
