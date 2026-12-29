# Thermal Receipt Generator: Decimal vs Gole

A Python-based thermal receipt generation and measurement project comparing Decimal and Gole number representations for 58mm and 80mm receipt layouts.

Developed as a starter implementation for the eSetu Solutions assignment.

## Features

- Generate Decimal and Gole thermal receipt images.
- Support 58mm and 80mm receipt widths.
- Support standard and compact layouts.
- Convert Gole numbers using the official Gole Node.js package.
- Calculate billing amounts using Python Decimal.
- Measure receipt length in millimetres.
- Generate CSV benchmark reports.
- Perform billing reconciliation checks.

## Requirements

- Python 3.10+
- Node.js 20+ and npm
- Pillow
- pytest
- Licensed GoleStandard PUA font.

## Installation (Windows)

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
pip install -e .
```

Install Node.js dependencies:

```powershell
npm install
```

Place the licensed font at:

`assets/GoleStandard_PUA.ttf`

If Python or Node.js is not available through PATH, use their full executable paths.

## Generate a Receipt

```powershell
python -m receipt_gen.cli generate data/bills/bill_01.json --output output/single
```

## Run Benchmarks

Standard benchmark:

```powershell
python -m receipt_gen.cli benchmark --bills data/bills --output output/benchmark --results output/benchmark_results.csv
```

Compact benchmark:

```powershell
python -m receipt_gen.cli benchmark --bills data/bills --output output/compact --results output/compact_results.csv --compact
```

## Measurement Method

Receipt length is calculated using:

`Length (mm) = Height (pixels) / DPI × 25.4`

The rendering resolution is 203 DPI.

Assumed printable widths:

- 58mm: 384 dots
- 80mm: 576 dots

These widths should be verified against the actual printer specifications.

## Benchmark Results

The project uses 20 synthetic shopping bills.

Each benchmark generates 40 measurement rows:

- 20 bills
- 2 receipt widths
- Decimal and Gole comparisons

The initial and updated standard and compact benchmarks produced 160 measurement rows in total.

**Observed result:** Average paper-length saving was 0% in all four benchmark runs.

This means the tested layouts produced equal vertical receipt heights for Decimal and Gole. Gole representation may reduce horizontal character usage, but this dataset did not demonstrate a reduction in paper length.

These are software-rendered measurements, not physical printer tests.

## Testing

Run the existing automated tests:

```powershell
python -m pytest
```

Latest recorded test result: 4 passed.

## Design Decisions

- Monetary calculations use Python Decimal.
- Monetary rounding uses ROUND_HALF_UP.
- Gole conversion uses the official `@gole-number-system/gole-core` npm package.
- No handwritten Gole symbol mapping is used.
- Only item quantity and rate are represented in Gole mode.
- Identifiers, tax amounts and totals remain in Decimal representation.
- Receipt measurements are obtained from generated PNG images.

## Licence

Gole Number System™ by eSetu Solutions Pvt. Ltd.

Website: https://www.esetu.in

The Gole font must be obtained under the applicable Community Licence:

https://www.esetu.in/gole-number-system/licence

The third-party font is not covered by this repository's MIT licence. Do not redistribute it unless permitted by its licence.