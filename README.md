# Adaptive FSK for GNU Radio

`adaptivefsk` is a C++ GNU Radio out-of-tree module. Its first block,
`adaptive_fsk_ff`, is a synchronous block with one float input and one float
output. It copies each sample unchanged. Adaptive detection is a later milestone.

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
LD_LIBRARY_PATH="$PWD/build/lib:$LD_LIBRARY_PATH" ctest --test-dir build --output-on-failure
cmake --install build
```

The automated test runs two finite flowgraphs with the build-tree binding.
It checks exact output equality for a known input vector and verifies that
empty input produces empty output.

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
   `std::copy_n(in, noutput_items, out);` line inside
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

1. Click the editor gutter on the `self.check_passthrough((0.0, ...))` line in
   `test_known_samples()` in `python/adaptivefsk/qa_adaptive_fsk_ff.py`. In
   `lib/adaptive_fsk_ff_impl.cc`, click the gutter on the `std::copy_n` line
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

Launch Companion from the sourced shell and open the example.

```bash
gnuradio-companion examples/adaptive_fsk_passthrough.grc
```

In the block tree, look under **Adaptive FSK** for **Adaptive FSK Detector**.
The example connects a finite float Vector Source to the detector and then to
a float Vector Sink. Click **Run**. The graph finishes on its own and prints
`Output samples = (0.0, 1.5, -2.25, 3.125, -0.5)` in the execution pane.
Companion writes the generated Python file next to the flowgraph if you
generate it there.

You can also compile and run the same example from the terminal.

```bash
mkdir -p build/grc-examples
grcc --run --output build/grc-examples examples/adaptive_fsk_passthrough.grc
```

The installed copy of the example is at
`$GR_PREFIX/share/gnuradio/examples/adaptivefsk/adaptive_fsk_passthrough.grc`.
