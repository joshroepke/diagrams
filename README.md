# diagrams as code

Generate architecture diagrams from Python using
[diagrams](https://diagrams.mingrammer.com/).

## Prerequisites

- Python 3.9+
- [Graphviz](https://graphviz.org/download/) (provides the `dot` binary)

```bash
brew install graphviz
```

## Setup

Create a project virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Or use the Makefile:

```bash
make install
```

## Render a diagram

With the environment active:

```bash
source .venv/bin/activate
python src/aws_platform.py
```

Or without activating:

```bash
make render
```

The PNG is written next to the source file (`src/aws_platform.png`).

## Add a new diagram

1. Create a new script under `src/`, for example `src/my_platform.py`.
2. Make the output path cwd-independent:

   ```python
   from pathlib import Path

   from diagrams import Diagram

   filename = str(Path(__file__).with_suffix(""))

   with Diagram("My Platform", show=False, filename=filename):
       ...
   ```

3. Render it:

   ```bash
   .venv/bin/python src/my_platform.py
   ```

`show=False` prevents the image from opening automatically. Open the generated
PNG with your image viewer, or on macOS:

```bash
open src/aws_platform.png
```

## Project layout

- `src/` — diagram scripts and rendered PNGs
- `requirements.txt` — pinned Python dependencies
- `.venv/` — local virtual environment (gitignored)
- `Makefile` — `install`, `render`, and `clean` shortcuts

## Troubleshooting

- `failed to execute PosixPath('dot')` — Graphviz is not installed or `dot` is
  not on your `PATH`. Install it with `brew install graphviz`.
- `ModuleNotFoundError: No module named 'diagrams'` — activate the virtual
  environment and run `pip install -r requirements.txt`.
