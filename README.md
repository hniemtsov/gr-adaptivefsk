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
ctest --test-dir build --output-on-failure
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
