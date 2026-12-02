# Pothole Image Processing — Sequential vs. Parallel Processing Benchmark

A Python project that measures the real speed-up gained by processing a folder of **613 road pothole photographs** concurrently instead of one-by-one, and visualizes the result in a desktop GUI.

The project was originally developed in **2024** by **Chedi Haj Ahmed** as a practical exercise in parallel processing (threads), image pipelines with Pillow, Tkinter GUI programming, and structured data reporting with pandas/Excel.

> **The same 613-image workload, executed one-by-one and across a thread pool, timed, compared, and exported to a spreadsheet.**

> **Status:** this is a completed student/portfolio project, published for reference. The core benchmarking logic works and is reproducible (see [Measured results](#measured-results)). Some rough edges documented under [Known issues](#known-issues) are intentionally left as they were in the original 2024 version.

---

## Table of contents

- [Why this project exists](#why-this-project-exists)
- [What it does](#what-it-does)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Dataset](#dataset)
- [Installation](#installation)
- [Usage](#usage)
- [Measured results](#measured-results)
- [How the parallelism works](#how-the-parallelism-works)
- [The Excel report](#the-excel-report)
- [The GUI](#the-gui)
- [Known issues](#known-issues)
- [Possible improvements](#possible-improvements)
- [Author](#author)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Why this project exists

**Sequential vs. parallel processing** is the central question of this project. Image folders are a classic case where a naive loop leaves performance on the table:

- every image is read from disk, decoded, resized and re-encoded — a mix of **disk I/O** and **native C code**;
- both of those release the **GIL**, so Python **threads** (not just processes) can genuinely run in parallel;
- on a multi-core machine that translates into a near-linear reduction in wall-clock time.

This project isolates that effect: the *exact same* workload is executed twice — once sequentially, once with a thread pool — and the elapsed times are compared, displayed, and exported to a spreadsheet.

---

## What it does

1. **Scans** a directory for `.png` / `.jpg` / `.jpeg` files.
2. **Processes** each image: open → decode → resize to a fixed target size → save to an output folder.
3. **Runs the workload twice**:
   - `Sequential` — a plain `for` loop on the calling thread.
   - `Parallel` — a `concurrent.futures.ThreadPoolExecutor` with one task per image.
4. **Compares** the two elapsed times and reports the difference and the speed-up factor.
5. **Exports** a per-image report (original size, processed size, pixel means, processing type) to an Excel workbook.

---

## Tech stack

| Layer | Library | Purpose |
|---|---|---|
| Imaging | **Pillow** 12.x | JPEG decode, resize, encode |
| Concurrency | **concurrent.futures** | Thread pool for the parallel run |
| GUI | **tkinter** (stdlib) | Side-by-side sequential / parallel visualization |
| Numerics | **numpy** | Normalisation and pixel-mean statistics |
| Reporting | **pandas** + **openpyxl** | Excel report generation |
| Packaging | **venv** / `pip` | Isolated environment |

---

## Project structure

```
resize/
├── all_in_one.py            # Headless: runs sequential + parallel, prints timings
├── all_in_one_panel.py      # GUI with elapsed-time + difference labels
├── image_processing_gui.py  # GUI with side-by-side image canvases
├── comparison.py            # Runs both variants and prints the delta
├── sequential.py            # Sequential implementation (baseline)
├── paralell_threading.py    # Thread-pool implementation (note: original filename typo)
├── test.py                  # Full pipeline: resize → normalise → stats → Excel report
├── hello.py                 # Scratch file from early development
├── requirements.txt         # Python dependencies
├── image_processing_info.xlsx  # Generated report (613 sequential + 613 parallel rows)
└── Pothole_Image_Data/
    ├── 1.jpg … 619.jpg      # 613 source photographs
    └── processed_images/    # Generated 128×128 outputs
```

The scripts are deliberately kept as **standalone, readable programs** rather than a packaged library — each one can be run on its own to observe a single technique in isolation:

| Script | Run it when you want to see |
|---|---|
| `sequential.py` | the naive baseline |
| `paralell_threading.py` | the thread-pool version |
| `comparison.py` | both, plus the computed difference |
| `all_in_one.py` | everything in a single headless script |
| `image_processing_gui.py` | visual proof that both pipelines produce identical output |
| `all_in_one_panel.py` | the same with explicit timing panels |
| `test.py` | the complete pipeline including the Excel report |

---

## Dataset

The **Pothole_Image_Data** folder contains road-surface defect photographs captured for road-quality inspection work.

| Property | Value |
|---|---|
| Images | **613** JPEG files |
| Total size | ~**150 MB** |
| Resolutions | mixed — 800×600, 1024×768, 1280×720, 640×360, 640×480, 400×300, … |
| Colour modes | 609 RGB, 3 CMYK, 1 grayscale |
| EXIF metadata | 205 files carry EXIF (2 with a non-default orientation tag) |

The heterogeneous resolution and colour-mode mix is intentional and useful: it exercises the pipeline with realistic, non-uniform input rather than a uniform synthetic set.

---

## Installation

```bash
# clone
git clone https://github.com/shady2501/sequential-vs-parallel-processing-benchmark.git
cd sequential-vs-parallel-processing-benchmark

# create an isolated environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# install dependencies
pip install -r requirements.txt
```

`requirements.txt`:

```txt
pillow>=10.0
numpy>=1.24
pandas>=2.0
openpyxl>=3.1
```

> **Note:** `openpyxl` is required by `test.py` for the Excel export. Without it, `pandas.to_excel()` raises `ModuleNotFoundError`.

---

## Usage

Every script resolves the dataset location from the `image_path` constant near the top of the file. Point it at your copy of the dataset:

```python
image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
processed_path = os.path.join(image_path, "processed_images")
```

> **Heads-up:** this path is hardcoded to the original development machine. On any other machine (or in a fresh clone) it will not exist, and the scripts will create an empty folder and report `0.00 seconds` instead of processing the bundled `Pothole_Image_Data/` folder. See [Known issues](#known-issues) item 1 for the fix.

Then run whichever stage you want:

```bash
# baseline only
python sequential.py

# thread pool only
python paralell_threading.py

# both, plus the difference
python comparison.py

# everything headless
python all_in_one.py

# full pipeline including the Excel report
python test.py

# GUIs
python image_processing_gui.py
python all_in_one_panel.py
```

### Expected console output

```text
---------------------------------Sequential processing---------------------------------------------
Sequential processing time: 9.95 seconds
---------------------------------Sequential processing---------------------------------------------
---------------------------------Parallel processing-----------------------------------------------
Parallel processing time: 3.37 seconds
---------------------------------Parallel processing-----------------------------------------------
Time difference: 6.58 seconds
```

---

## Measured results

Benchmarked on a **16-logical-core** machine (Python 3.13, Pillow 12.3) over the full 613-image dataset:

| Workload | Sequential | Parallel | Speed-up |
|---|---:|---:|---:|
| Resize only (no disk write) | 5.15 s | 0.89 s | **5.8×** |
| Resize only, parallel run first | 6.31 s | 0.98 s | **6.4×** |
| Resize + JPEG encode | 7.29 s | 1.08 s | **6.7×** |
| Full `test.py` workload (adds numpy means) | 6.71 s | 1.79 s | **3.7×** |

**How to read these numbers**

- The speed-up is real and repeatable — reversing the run order reproduces the same ratio, so the result is not an artefact of measurement order.
- The ratio is *not* the core count. 16 cores would suggest ~16×, but the workload is a mix of parallel and serial phases: directory listing, thread scheduling, and the final sequential write of the report are inherently serial.
- The speed-up drops from ~6× to ~3.7× once the numpy statistics are added, because that extra work is more Python-bound and holds the GIL for longer.
- Practical ceiling is roughly **6–7×** for this dataset on this hardware.

---

## How the parallelism works

### Sequential

```python
for image_path in image_paths:
    process_image(image_path, processed_path)
```

### Parallel

```python
with ThreadPoolExecutor() as executor:
    futures = [executor.submit(process_image, p, processed_path) for p in image_paths]
    for future in futures:
        try:
            future.result()      # surface worker exceptions
        except Exception as e:
            print(f"Error in thread: {e}")
```

### Why threads work here

`Pillow`'s JPEG decoder, resampler and encoder run as native C code inside `libjpeg` / `zlib`, and those routines **release the GIL** for the duration of each call. The same is true of the blocking file reads and writes. This means a thread pool is not merely hiding latency — multiple images are genuinely being decoded and rescaled on different CPU cores at the same time.

That is precisely why threads are a better fit than multiprocessing for this workload: the heavy lifting happens in C, and the data volume per image is small enough that the cost of pickling images between processes would outweigh the benefit.

The pool size defaults to `ThreadPoolExecutor`'s `min(32, os.cpu_count() + 4)`; on this 16-core machine that is 16 workers.

### Why the outputs are identical

Both paths call the **same** `process_image()` function and write to the same target format, so the sequential and parallel outputs are byte-for-byte equivalent. The GUI exists to make that visually verifiable side by side.

---

## The Excel report

`test.py` produces `image_processing_info.xlsx` with one row per image per strategy:

| Column | Meaning |
|---|---|
| `Image Path` | absolute path of the source image |
| `Original Size` | source resolution, e.g. `(1024, 768)` |
| `Processed Size` | target resolution, e.g. `(128, 128)` |
| `Original Mean` | mean pixel value of the source image |
| `Processed Mean` | mean pixel value of the resized + normalised image |
| `Processing Type` | `Sequential` or `Parallel` |

A final **`Total`** row carries the summary:

```text
Sequential: 9.95 s, Parallel: 3.37 s
```

The current file contains **613 Sequential rows + 613 Parallel rows + header + total = 1 228 rows** (1 227 data rows + 1 header).

The `Processed Mean` column is computed on the array after normalisation to the `[0, 1]` range (`np.array(img_resized) / 255.0`), which makes it directly comparable with the means of other normalised images.

---

## The GUI

Two Tkinter front-ends are included:

- **`image_processing_gui.py`** — two 400×400 canvases. The left one fills as the sequential loop advances; the right one fills as the thread pool completes work. Below them, live sequential / parallel timings and the computed difference.
- **`all_in_one_panel.py`** — a more instrumented variant with dedicated labels for each elapsed time and the difference, plus a start button that disables itself while a run is in progress.

Both are useful for the same reason: watching the two panels fill at visibly different rates makes the abstract benchmark result tangible.

---

## Known issues

These are properties of the original 2024 code and are listed here for transparency rather than hidden:

1. **Hardcoded absolute paths.** Every script points at a fixed `C:\Users\CHEDI\Desktop\resize\...` location. On a different machine the dataset must be re-pointed manually in each file. The dataset path is currently *not* resolved relative to the script, so **a fresh clone of this repository processes zero images** and reports `0.00 seconds` — the failure is silent rather than loud. The dataset itself *is* included in this repository under `Pothole_Image_Data/`, so the fix is to point `image_path` at that folder.
2. **Folder creation happens at import time.** Importing a module creates the `processed_images` directory as a side effect, which is surprising behaviour for a library-style import.
3. **Tkinter calls from worker threads.** The GUI scripts construct `ImageTk.PhotoImage` objects and update widgets from inside worker threads. Tkinter is not thread-safe, so this can intermittently produce Tcl errors or a crash.
4. **Canvas items are never cleared.** Each processed image adds a new canvas item without deleting the previous one, so a full run leaves hundreds of stacked images on the canvas.
5. **The GUI panel displays the source image,** not the resized result, in one of the two variants.
6. **Warm-cache bias.** Where sequential and parallel runs are executed one after the other in the same process, the second run benefits from an already-warm filesystem cache and therefore looks slightly faster than it is.
7. **Inconsistent target size.** The `100×100` scripts and the `128×128` report script do not agree on the output resolution.
8. **Mixed mean scales.** In `test.py`, `Original Mean` is computed on the raw 0–255 array while `Processed Mean` is computed on the normalised 0–1 array, so the two columns are not directly comparable as written.
9. **An open image handle in `test.py`.** `preprocess_image()` returns a still-open `Image` object that is never closed.
10. **`hello.py`** is a leftover scratch file from early development and serves no purpose.
11. **No automated tests.** `test.py` is a pipeline script, not a test suite — it contains no assertions.
12. **A stale lock file** (`.~lock.image_processing_info.xlsx#`) sits next to the workbook because it was open in an office editor at the time of archiving.
13. **`test.py` overwrites the committed report.** Running it rewrites `image_processing_info.xlsx` in place with the results of the current run. Because the hardcoded path yields an empty dataset, a fresh clone overwrites the committed 1 228-row report with an empty one. Close the workbook in your spreadsheet editor before running it, and keep a copy if you want to preserve the original.

---

## Possible improvements

A natural next iteration, in rough priority order:

- **Resolve paths relative to the script** (`Path(__file__).parent`) and add a small CLI (`--src`, `--dst`, `--size`) so the project is location-independent.
- **Separate the output directories** for the sequential and parallel runs so the two strategies never write the same file concurrently, and so their outputs can be compared directly.
- **Move all Tkinter work to the main thread** using a `queue.Queue` drained by `root.after(...)`, and clear the canvas before each update.
- **Benchmark more rigorously:** alternate the run order, repeat each configuration several times, report the median and standard deviation, and use `time.perf_counter()`.
- **Add a `ProcessPoolExecutor` baseline** to show where the GIL becomes the limiting factor.
- **Factor the shared logic** (`resize_image`, `iter_images`, `run_sequential`, `run_parallel`, `report_to_excel`) into a single `core.py` and leave the scripts as thin wrappers.
- **Add a `pytest` suite** covering image discovery, resize dimensions, sequential/parallel output equivalence, and report generation.

---

## Author

**Chedi Haj Ahmed** — GitHub: [@shady2501](https://github.com/shady2501)

Developed this project in 2024 to study and demonstrate parallel processing in Python applied to a real image-processing workload.

---

## License

Released under the **MIT License** — see [`LICENSE`](LICENSE).

The Pothole_Image_Data photographs are included for demonstration purposes; if you reuse them, please check the licensing terms of the original road-inspection dataset.

---

## Acknowledgements

Original project developed in 2024 as part of a parallel-computing and Python-automation study. Feedback and pull requests are welcome.

---

<sub>Built with Python · Pillow · NumPy · pandas · Tkinter</sub>
