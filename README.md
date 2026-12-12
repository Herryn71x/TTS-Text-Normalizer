# Vaani TN — Hindi/Hinglish Text Normalizer for TTS

A lightweight, rule-based Python text normalizer that converts written Hindi/Hinglish banking and collections text into speakable Devanagari words while preserving surrounding English text.

## Features & Scope

- **Indian Cardinal Numbers (`0` to `99 crore`)**: Non-compositional lookup table for `0–99` and Indian place-value grouping (`सौ`, `हज़ार`, `लाख`, `करोड़`), supporting Indian comma grouping (`2,50,000`).
- **Indian Currency**: `₹`, `Rs.`, `Rs`, and `INR` amounts, paise (`₹2,500.50` -> `दो हज़ार पाँच सौ रुपये पचास पैसे`), singular/plural (`रुपया`/`रुपये`), and `lakh`/`crore` forms (`₹1.5 lakh` -> `1.5 लाख रुपये`).
- **Dates, Times & Fractions**:
  - Full dates (`15/08/2026` -> `पंद्रह अगस्त दो हज़ार छब्बीस`) validated with `datetime.date`.
  - Context-cued `D/M` dates (`due on 5/1` -> `due on पाँच जनवरी`); non-cued `a/b` read as fractions (`1/2` -> `एक बटा दो`).
  - Times (`10:30 AM` -> `सुबह दस बजकर तीस मिनट`, `5:00 PM.` -> `शाम पाँच बजे.`, 24-hour `14:30` -> `चौदह बजकर तीस मिनट`).
- **Percentages & Decimals**: Pure Hindi output (`12.5%` -> `बारह दशमलव पाँच प्रतिशत`, `3.14` -> `तीन दशमलव एक चार`), ignoring version strings (`v2.5`) and IP addresses (`1.2.3.4`).
- **Entity Protection**: Phone numbers (`+91 9876543210`, `1800-123-4567`), OTPs (`OTP is 3240`), and account/card/UTR numbers (`A/c XXXX1234`) are matched before cardinal expansion and locked unchanged so `3240` is not read as `तीन हज़ार दो सौ चालीस`.
- **Banking Abbreviations**: Expands acronyms (`EMI` -> `ई एम आई`, `KYC` -> `के वाई सी`, `UPI` -> `यू पी आई`, `OTP` -> `ओ टी पी`, `PIN` -> `पिन`, `PAN` -> `पैन`), with an `expand_abbreviations` toggle.

## Architecture & Rule Precedence

`src/vaani_tn/engine.py` uses **span protection** (`_Segment`). Once a higher-priority rule claims a span, that span is locked (`normalized=True`) so downstream rules cannot overwrite or re-parse it (for example, `1.5` inside `1.5 लाख रुपये` is never touched by the `decimals` rule, and invalid cued dates like `due on 31/02` are locked so `fractions` does not convert `31/02`).

Pipeline order in `src/vaani_tn/pipeline.py`:
1. `currency`
2. `dates_full` (`DD/MM/YYYY`, `DD-MM-YYYY`)
3. `dates_cued` (`on 5/1`, `due on 5/1`)
4. `times`
5. `percentages`
6. `decimals`
7. `fractions`
8. `phone`, `otp`, `account` (digits locked unchanged; cue prefix left unlocked for abbreviations)
9. `numbers` (`0` to `99,99,99,999`)
10. `abbreviations` (optional via `expand_abbreviations=True`)

## Project Structure

```text
Vaani/
├── src/vaani_tn/
│   ├── __init__.py
│   ├── engine.py           # Span-protected rule runner & TraceEvent
│   ├── pipeline.py         # Ordered pipeline & normalize() API
│   ├── numbers.py          # 0–99 crore Indian cardinal numbers
│   ├── currency.py         # ₹ / Rs. / INR, paise, lakh/crore
│   ├── dates_times.py      # Dates, times, fractions
│   ├── decimals_pct.py     # Decimals & percentages
│   ├── entities.py         # Phone, OTP, account number protection
│   └── abbreviations.py    # Banking acronym expansion
├── tests/
│   ├── conftest.py         # Category pass-rate summary reporter
│   └── test_*.py           # 112 unit & end-to-end test cases
├── app.py                  # Gradio demo with rule trace table
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Setup & Usage

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Python API

```python
from vaani_tn import normalize, normalize_with_trace

print(normalize("EMI ₹2,500 due on 5/1"))
# ई एम आई दो हज़ार पाँच सौ रुपये due on पाँच जनवरी

print(normalize("EMI ₹2,500 due on 5/1", expand_abbreviations=False))
# EMI दो हज़ार पाँच सौ रुपये due on पाँच जनवरी

text, trace = normalize_with_trace("Your OTP is 3240 for ₹1.5 lakh")
```

### Run Tests

```powershell
pytest -q
```

### Run Gradio Demo

```powershell
python app.py
```

## Examples

| Input | Output (`expand_abbreviations=True`) |
| --- | --- |
| `EMI ₹2,500 due on 5/1` | `ई एम आई दो हज़ार पाँच सौ रुपये due on पाँच जनवरी` |
| `Dear customer, EMI ₹12,500 due on 15/08/2026 before 5:00 PM.` | `Dear customer, ई एम आई बारह हज़ार पाँच सौ रुपये due on पंद्रह अगस्त दो हज़ार छब्बीस before शाम पाँच बजे.` |
| `Loan ₹1.5 lakh at 12.5% for 2 years` | `Loan 1.5 लाख रुपये at बारह दशमलव पाँच प्रतिशत for दो years` |
| `OTP 654321 valid till 11:45 PM, call 1800-123-4567` | `ओ टी पी 654321 valid till रात ग्यारह बजकर पैंतालीस मिनट, call 1800-123-4567` |
| `Pay 1/2 of ₹1,000 by 5/1` | `Pay एक बटा दो of एक हज़ार रुपये by पाँच जनवरी` |

## Test Results

Latest test run (`pytest -q`):
- **112 / 112 passed** in `0.38s` across 7 test suites (`numbers`, `currency`, `dates_times`, `decimals_pct`, `entities`, `abbreviations`, `pipeline`).

## Known Limitations

- **Context-dependent ambiguity**: `D/M` without a date cue word (e.g. `"5/1"` alone) is read as a fraction (`पाँच बटा एक`) rather than a date; ambiguous sentences without cues require a learned classifier/tagger rather than pure regex.
- **Number upper bound**: Integers above `99,99,99,999` (`99 crore`) are left unchanged (`arab`/`kharab` not yet implemented).
- **Scaled decimal currency**: Forms like `₹1.5 lakh` keep `1.5` in digits (`1.5 लाख रुपये`) by design; downstream TTS would need to handle `1.5` or speak it as `एक दशमलव पाँच` / colloquial `डेढ़`.
- **Protected entity digits**: Phone numbers, OTPs, and account numbers are kept as digits (`3240`, `+91 9876543210`) rather than expanded into Devanagari digit words.
- **Out-of-scope constructs**: Negative numbers, ordinals (`1st`, `2nd`), numeric ranges (`10-20`), Roman numerals, and colloquial Hindi fractions (`डेढ़`, `सवा`, `ढाई`) are not currently normalized.
- **English words**: Non-acronym English words remain in Latin script unchanged, assuming a bilingual downstream TTS/G2P front-end.
