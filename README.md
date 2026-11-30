# VIGILANT
Advanced Classical Cryptography & Cryptanalysis Laboratory — Python + Streamlit.

## Features
- Vigenère encryption/decryption with case and punctuation preservation.
- Caesar, Rail Fence, Playfair and 2×2 Hill cipher demonstrations.
- Letter frequency and Index of Coincidence analysis.
- Kasiski examination and Friedman key-length estimate.
- Heuristic Vigenère key-recovery attempt using monogram frequency scoring.
- SQLite operation history, downloadable report and Streamlit dashboard.

## Setup (Windows PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
If activation is blocked, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run tests
```powershell
pytest -q
```

## Important notes
- The Vigenère implementation advances the key only for ASCII alphabetic characters; punctuation and spaces are preserved.
- Playfair combines I/J and normally inserts X between repeated letters or at the end of an odd-length message. It uses Q when X itself needs a filler. Decryption does not automatically remove filler letters because doing so can destroy legitimate text.
- Hill cipher is a 2×2 educational implementation. The matrix determinant must have a modular inverse modulo 26. Output is uppercase alphabetic text and odd-length input is padded with X.
- Vigenère key recovery is heuristic: it starts with English letter frequencies, improves candidates using common English bigrams and trigrams, and ranks the resulting plaintexts. It works best with several hundred letters of English ciphertext and keys within the selected search limit. It can fail on short text, non-English text, unusual writing, or longer/complex keys; scores are rankings, not probabilities.
- Classical ciphers are not secure for real-world confidentiality. Use vetted authenticated encryption (such as AES-GCM through a maintained cryptographic library) for real data.
- The history database stores input/output previews locally in `database/vigilant.db`; do not enter sensitive information.
