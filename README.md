# Adaptive FSK for GNU Radio

`adaptivefsk` is a C++ GNU Radio out-of-tree module. Its first block,
`adaptive_fsk_ff`, is a synchronous two-tone FSK detector with one float input
and eight float outputs. It estimates the signal, the current mode, and the
two tone frequencies from the observed samples.

## Block parameters

In GNU Radio Companion, find **Adaptive FSK Detector** under **Adaptive FSK**.
Configure the block before starting the flowgraph.

| Parameter | Default | Meaning |
| --- | --- | --- |
| Sample rate | 10,000 samples/s | Sample rate of the input. The detector uses it to convert between Hz and recurrence coefficients. |
| Transition matrix | Diagonal `89/90`, off-diagonal `1/180` | Full 3×3 matrix with previous mode in each row and current mode in each column. Both axes use tone 1, tone 2, silence. Entries must be finite and in `[0, 1]`, and each row must sum to 1 within `1e-12`. |
| Observation noise standard deviation | `0.10` | Standard deviation in input amplitude units. The observation variance is its square. |
| Initial tone 1 frequency `f1` | 1,320 Hz | Center of the tone 1 prior, converted to recurrence coefficient `a1 = 2 cos(2π f1 / sample_rate)`. |
| Initial tone 2 frequency `f2` | 2,480 Hz | Center of the tone 2 prior, converted to recurrence coefficient `a2` by the same formula. |
| Initial covariance `K` | `[[0.0144, 0], [0, 0.0144]]` | Finite, symmetric positive-definite 2×2 Gaussian prior covariance of the recurrence coefficients `(a1, a2)`. |
| Tone search bands | `[[500, 1950], [2050, 3800]]` Hz | Ordered, disjoint bands strictly between zero and Nyquist. Each initial frequency must lie strictly inside its own band. Adjust bands and initial frequencies together when changing sample rate. |
| Grid points per tone | `65` | Number of frequency hypotheses on each axis. The minimum is 5. |
| Refinement sample indices | `[270, 540, 1080, 1620]` | Positive, one-based sample indices at which the detector considers narrowing either band. Use `[]` for a fixed grid. |

All settings are construction-time parameters. To apply a change, stop the
flowgraph, update the block properties, and run it again. Every start restores
the original prior. During a run, the detector carries its state across
scheduler calls. The two tone states start a new segment with mean
`(0.5, -0.5)` and covariance `I₂`. Initial mode probabilities are uniform.
Silence is modeled as zero signal plus observation noise.

## Streams and state levels

Feed one stream of finite, real-valued float samples into the **Observed
signal** input. Each output produces one float for the same input sample.
Connect every output, using a Null Sink for any streams you do not display.

| Port | Output |
| --- | --- |
| 0 | Filtered signal, the posterior mean of the clean signal. |
| 1 | Posterior probability of tone 1, Python mode 0 and physical bit 1. |
| 2 | Posterior probability of tone 2, Python mode 1 and physical bit 0. |
| 3 | Posterior probability of silence, Python mode 2. |
| 4 | Detected state level. Tone 1 is `+1`, tone 2 is `-1`, and silence is `0`. The largest posterior wins, with ties resolved in mode order. |
| 5 | Estimated tone 1 frequency `f1` in Hz. |
| 6 | Estimated tone 2 frequency `f2` in Hz. |
| 7 | Original observed sample, aligned with the estimates for plotting. |

## Algorithm correspondence

The detector in `lib/adaptive_fsk_detector.cc` implements the joint frequency
grid from `~/dev/pyimp/2fsk/adaptive_fsk.py`. The
[English theory notes](docs/adaptive_signal_recognition_gaussian_reset.md)
describe the two Gaussian branches and the
[grid-based signal moments](docs/adaptive_signal_recognition_gaussian_reset.md#grid-based-signal-moments)
used to estimate the filtered signal and its uncertainty.

| Python reference | C++ detector |
| --- | --- |
| `AdaptiveFSK.__init__`, `frequency_to_a` | `initialize_grid()` creates the prior on the Hz grid with the coefficient Jacobian and trapezoidal weights. |
| `gaussian_observation_update` | `observe()` computes the log likelihood and Joseph covariance update. |
| `AdaptiveFSK.update` | `update_grid()` combines the continuation and independent restart branches, handles silence, and updates the joint frequency weights in log space. |
| `run_filter`, `proposed_refined_bounds` | `update()` uses the same tail cutoffs and replays the received prefix from the original prior when a band narrows. |
| `AdaptiveFSK.estimate`, `a_to_frequency`, `save_plots` | `estimate()` integrates state and mode probabilities over the grid, converts the posterior mean coefficients to Hz, and maps the maximum-posterior mode to a state level. |

The supplied full transition matrix is used directly. The full `K` enters the
same Gaussian prior through its quadratic form. With the default diagonal
matrix this is the Python reference's `parameter_std = 0.12` prior. The seven
estimates and original observation reproduce the main estimated and observed
traces in `overview.png`. Posterior coefficient covariance and uncertainty
remain available through the C++ detector and its Python binding. They have no
stream ports.

Grid cost grows with the square of the points per tone. At each refinement
the replay adds processing latency, and observations are retained through the
last checkpoint. Use a fixed grid for constant observation memory. Use an
optimized build for the example or sustained streaming. Real-time throughput
depends on the grid and CPU.

## Environment

On Ubuntu, use the source-built GNU Radio under `~/gnuradio/install`. The
verified build reports `v3.11.0.0git-1181-g5358e35e` and uses Python 3.12.
Source the existing development script in every new shell that will configure,
build, test, install, or run the module.

```bash
cd ~/dev/gr-adaptivefsk
source ~/gnuradio/dev-env.sh

command -v gnuradio-config-info gr_modtool gnuradio-companion
gnuradio-config-info --version
gnuradio-config-info --prefix
python3 -c 'import gnuradio; from gnuradio import gr; print(gnuradio.__file__); print(gr.version())'
```

The script sets `GR_PREFIX` and `QWT_PREFIX` and configures `PATH`,
`PYTHONPATH`, `LD_LIBRARY_PATH`, `PKG_CONFIG_PATH`, and `CMAKE_PREFIX_PATH`.
Check that the tools, reported prefix, and GNU Radio Python package come from
`~/gnuradio/install` before building.

## Build, test, and install

```bash
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_INSTALL_PREFIX="$GR_PREFIX" \
  -DGnuradio_DIR="$GR_PREFIX/lib/cmake/gnuradio"
cmake --build build --parallel
ctest --test-dir build --output-on-failure
cmake --install build
```

The GNU Radio QA suite uses the build-tree library and bindings. It compares
all streams with deterministic float32 observations passed to both
implementations. It also checks the internal posterior means, covariance and
uncertainty, refinement, graph restart, chunk sizes, empty input, and invalid
parameters. It requires NumPy, SciPy, and the Python reference at the path
above. Set `ADAPTIVEFSK_REFERENCE_PY` to use a different location.

Check the installed Python binding and GRC block definition in the same
sourced shell.

```bash
python3 -c 'from gnuradio import adaptivefsk; print(adaptivefsk.__file__); print(adaptivefsk.adaptive_fsk_ff())'
ls "$GR_PREFIX/share/gnuradio/grc/blocks/adaptivefsk_adaptive_fsk_ff.block.yml"
```

## Build and debug in VS Code

Open this repository folder in VS Code with the **CMake Tools** and **C/C++**
extensions enabled. The project kit sources `/home/gnem/gnuradio/dev-env.sh`,
uses the existing GCC toolchain and Unix Makefiles, and selects the custom GNU
Radio installation. **Debug** and **RelWithDebInfo** share `build/`. Changing
variants reconfigures that directory. **Debug** builds the block without
optimization so GDB can stop on individual source lines.

1. Run **CMake: Select a Kit** and choose **GNU Radio development (GCC)**.
   Run **CMake: Select Variant** and choose **Debug** for breakpoints. Choose
   **RelWithDebInfo** when you want an optimized build with debug symbols.
2. Run **CMake: Configure**, then **CMake: Set Build Target** and choose
   `adaptivefsk_python` or `all`. Run **CMake: Build**.
3. In `lib/adaptive_fsk_ff_impl.cc`, set a breakpoint on the
   `d_detector.update(in[i]);` line inside
   `adaptive_fsk_ff_impl::work()`.
4. In **Run and Debug**, select **Debug work() via Python QA** and press
   **F5**. The launch builds the Python binding and its C++ library dependency,
   then runs the QA script under GDB. It uses the same build-tree Python
   package as CTest, so C++ edits only need a rebuild.
5. Once execution pauses, enter this command in the **Debug Console**.

   ```text
   -exec info sharedlibrary
   ```

6. Find the `libgnuradio-adaptivefsk` row. Confirm the path begins with
   `/home/gnem/dev/gr-adaptivefsk/build/lib/`.

### Use Python and C++ breakpoints in the same run

Enable the **Python Debugger** extension (`ms-python.debugpy`) and keep the
CMake build variant set to **Debug**. The mixed launch uses the extension's
bundled `debugpy` and the same build-tree binding as the native launch.
It runs `TestAdaptiveFskFf.test_refinement_and_reset`. Change the test name
after the port in `.vscode/launch.json` to select a different test, or remove
that argument to run the suite.

1. Click the editor gutter on the `config = detector_config(...)` line in
   `test_refinement_and_reset()` in `python/adaptivefsk/qa_adaptive_fsk_ff.py`. In
   `lib/adaptive_fsk_ff_impl.cc`, click the gutter on the `d_detector.update(in[i])` line
   inside `work()`.
2. In **Run and Debug**, launch **Debug Python and C++ QA (start GDB)**. The
   build task runs first. Wait for
   `Waiting for the Python debugger on 127.0.0.1:5678` in the Terminal.
3. Select **Debug Python and C++ QA (attach Python)** in the same dropdown
   and click its green start button while the GDB session is running.
4. At the Python breakpoint, continue the Python session. The QA script starts
   the flowgraph and GDB stops at the C++ breakpoint.
5. With the GDB session selected in **Call Stack**, run
   `-exec info sharedlibrary` in the **Debug Console**. Confirm
   `libgnuradio-adaptivefsk` is loaded from this project's `build/lib/`.
   Continue GDB to let the test finish.

## Try the example in GNU Radio Companion

After installing, launch Companion from the sourced shell and open the example.

```bash
gnuradio-companion examples/adaptive_fsk_detector.grc
```

Restart Companion after reinstalling so it reads the updated block definition.
In flowgraphs saved with the original pass-through block, connect unused
outputs to a Null Sink. Use port 7 to display the original input and port 0 to
display the filtered signal.

Click **Run**. The example repeats the reference simulation's seeded
24-segment near-90-sample sequence with 1,200 Hz and 2,600 Hz tones, independent
phase per tone segment, pauses, and Gaussian noise. It uses 33 grid points per
tone to reduce processing load. Four Qt GUI Time Sinks show observed and
filtered signals, mode probabilities, the detected state level, and the two
estimated frequencies.

The finite `adaptive_fsk_passthrough.grc` example prints the observed
port's five known samples and sends all seven estimates to a Null Sink. To
compile either example without opening Companion, use `grcc` from the
sourced shell.

```bash
mkdir -p build/grc-examples
grcc --output build/grc-examples examples/adaptive_fsk_detector.grc
```

The installed examples are under
`$GR_PREFIX/share/gnuradio/examples/adaptivefsk/`.
