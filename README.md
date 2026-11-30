# 🔐 Biometric Blockchain — Fingerprint-Based Secret Sharing

![tests](https://github.com/Vijaysuprith/biometric-blockchain/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/web-Flask-black)
![OpenCV](https://img.shields.io/badge/vision-OpenCV-green)

A security research project that **hides an encrypted secret inside a fingerprint image** and anchors the fingerprint template on a **proof-of-work blockchain**. The secret can only be recovered when the matching fingerprint is presented *and* the blockchain record is intact.

It combines four security ideas in one pipeline:

| Layer | What it does |
|---|---|
| **Biometrics** | Extracts minutiae (ridge endings, bifurcations, crossings) from a fingerprint with OpenCV + scikit-image skeletonisation |
| **Cryptography** | Encrypts the secret with **three chained AES-256-CBC layers**, each with its own key and IV, plus a CRC32 integrity check |
| **Steganography** | Embeds the ciphertext byte-by-byte into minutiae pixel locations, spread across four fingerprint quadrants |
| **Blockchain** | Stores the fingerprint feature vector in a SHA-256, proof-of-work chain — any tampering breaks verification |

---

## 🧭 How it works

```mermaid
flowchart LR
    A[Fingerprint image] --> B[Preprocess<br/>grayscale · threshold · skeleton]
    B --> C[Minutiae extraction]
    C --> D[Feature vector]
    D --> E[(Proof-of-work<br/>blockchain)]
    S[Secret message] --> F[Triple AES-256-CBC<br/>+ CRC32]
    F --> G[Embed bytes at minutiae<br/>across 4 quadrants]
    C --> G
    G --> H[Stego fingerprint image]

    H --> X{Extract}
    V[Verification scan] --> X
    E --> X
    X -->|template matches + chain valid| R[Decrypted secret]
```

**Enrol / encode**
1. The fingerprint is converted to grayscale, thresholded and skeletonised; minutiae are detected.
2. A feature vector (minutiae counts + normalised positions) is mined into a new block (SHA-256, configurable difficulty).
3. The secret is triple-AES encrypted, a CRC32 checksum is appended, and the bytes are written into the RGB channels of minutiae pixels, sorted by distance from the centre and grouped by quadrant.

**Verify / decode**
1. A verification scan is matched against the on-chain template (count + position similarity).
2. The whole chain is re-validated — hashes, proof-of-work and links.
3. Only then are the bytes read back, the checksum checked and the three AES layers peeled off.

### Sample outputs

| Minutiae by quadrant | Points used for embedding |
|---|---|
| ![quadrants](output/1_original_quadrants.png) | ![embedded](output/2_embedded_points.png) |

Analysis scripts are included for image quality (**PSNR / MSE**, `src/psnr_analysis.py`) and a comparison of encryption schemes (3-AES vs AES-SHA vs 2AES-SHA, `src/encryption_analysis.py`). Results are in `output/`.

---

## 🛡️ Blockchain integrity checks

`Blockchain.verify_chain()` validates **every** block, including genesis:

- stored hash == recomputed SHA-256 of the block contents (detects edited data)
- hash meets the proof-of-work target (detects re-hashing without mining)
- indices are sequential and `previous_hash` links to the prior block (detects removed / reordered blocks)

`find_invalid_block()` reports *which* block failed and why, and the chain is checked automatically every time it is loaded from disk.

---

## 🌐 Web application

A Flask + Bootstrap app wraps the pipeline:

- user registration / login (Werkzeug password hashing, HTTP-only session cookies)
- enrol a fingerprint → get its block hash and a per-block **secret key** (HMAC-SHA256 derived, never stored)
- encode a secret into a fingerprint, decode it later with the key + matching fingerprint
- dashboard of enrolled fingerprints and encoded records

Security hardening in the web layer:

- signing key read from the `BIOCHAIN_SECRET_KEY` environment variable (not hard-coded)
- **path-traversal protection** — the API only reads images inside `fingerprints/`, `test_data/` and `output/`
- ownership checks so users can only encode into / decode from their own fingerprints
- constant-time comparison (`hmac.compare_digest`) for secret keys
- the plaintext secret is **never stored** in the database — only in encrypted form inside the image
- debug mode off and bound to `127.0.0.1` by default

See [WEB_README.md](WEB_README.md) for the full walkthrough.

---

## 🚀 Getting started

```bash
git clone https://github.com/Vijaysuprith/biometric-blockchain.git
cd biometric-blockchain
pip install -r requirements.txt
```

**Command line**

```bash
cd src
python main.py embed   --image ../test_data/fingerprint.jpg --message "my secret" --id alice
python main.py extract --embedded output/embedded_data.png --verify ../test_data/fingerprint.jpg --id alice
python main.py verify  --image ../test_data/fingerprint.jpg --id alice
```

**Web app**

```bash
export BIOCHAIN_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python setup_fingerprints.py   # prepares the sample fingerprint set
python start_web.py            # http://localhost:5000
```

**Tests**

```bash
pytest -q tests
```

The suite covers chain tampering / proof-of-work / linkage, save-load round trips, fingerprint matching, triple-AES round trips and the web app's path validation. It runs on every push via GitHub Actions.

---

## 📁 Project structure

```
biometric-blockchain/
├── src/
│   ├── biometric/
│   │   ├── fingerprint.py       # preprocessing + minutiae extraction
│   │   └── secret_sharing.py    # triple AES, quadrant split, embed / extract
│   ├── blockchain/
│   │   ├── block.py             # block, SHA-256 hashing, proof-of-work
│   │   └── chain.py             # chain, integrity validation, template matching
│   ├── main.py                  # BiometricBlockchainSystem + CLI
│   ├── app.py                   # Flask web app
│   ├── psnr_analysis.py         # image-quality analysis
│   ├── encryption_analysis.py   # encryption scheme comparison
│   └── templates/               # web UI
├── tests/                       # pytest suite
├── fingerprints/  test_data/    # sample images
└── output/                      # generated visualisations and results
```

---

## ⚠️ Known limitations (research prototype)

This is an academic prototype, not a production biometric system:

- The AES keys and IVs travel **inside** the embedded payload, so the cryptography protects against casual inspection, not an attacker who knows the scheme. A next step is deriving keys from the fingerprint template or a user passphrase (e.g. via HKDF) so they are never stored with the data.
- Matching uses a simple count + position similarity, not rotation/translation-invariant minutiae matching.
- The blockchain is single-node (no consensus or peer network) and is persisted as a JSON file.
- Raw fingerprint feature vectors are stored on-chain; a production design would store a hash or a cancellable template instead.

## 🔭 Future work

- Key derivation from biometric template / passphrase (remove keys from payload)
- Rotation-invariant minutiae matching and real sensor input
- Multi-node chain with a simple consensus protocol
- Shamir secret sharing across multiple fingerprints
- Error-correcting codes so the payload survives image compression

## 👤 Author

[@Vijaysuprith](https://github.com/Vijaysuprith) on GitHub
