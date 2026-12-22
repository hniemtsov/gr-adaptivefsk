#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Adaptive 2-FSK demodulator
# Author: Hennadii Niemtsov
# GNU Radio version: 3.10.9.2

from PyQt5 import Qt
from gnuradio import qtgui
from gnuradio import adaptivefsk
from gnuradio import analog
from gnuradio import blocks
import pmt
from gnuradio import filter
from gnuradio.filter import firdes
from gnuradio import gr
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import sip



class IQfromFile2(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Adaptive 2-FSK demodulator", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Adaptive 2-FSK demodulator")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("GNU Radio", "IQfromFile2")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)

        ##################################################
        # Variables
        ##################################################
        self.samp_rate = samp_rate = 2e6

        ##################################################
        # Blocks
        ##################################################

        self.state_level = qtgui.time_sink_f(
            1024, #size
            samp_rate, #samp_rate
            'Detected state', #name
            1, #number of inputs
            None # parent
        )
        self.state_level.set_update_time(0.10)
        self.state_level.set_y_axis(-1.2, 1.2)

        self.state_level.set_y_label('State level', "")

        self.state_level.enable_tags(True)
        self.state_level.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.state_level.enable_autoscale(False)
        self.state_level.enable_grid(False)
        self.state_level.enable_axis_labels(True)
        self.state_level.enable_control_panel(False)
        self.state_level.enable_stem_plot(False)


        labels = ["Bit 1 (+1),\nsilence (0),\nbit 0 (-1)", 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.state_level.set_line_label(i, "Data {0}".format(i))
            else:
                self.state_level.set_line_label(i, labels[i])
            self.state_level.set_line_width(i, widths[i])
            self.state_level.set_line_color(i, colors[i])
            self.state_level.set_line_style(i, styles[i])
            self.state_level.set_line_marker(i, markers[i])
            self.state_level.set_line_alpha(i, alphas[i])

        self._state_level_win = sip.wrapinstance(self.state_level.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._state_level_win, 1, 0, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.signals = qtgui.time_sink_f(
            1024, #size
            samp_rate, #samp_rate
            'Observed and filtered signals', #name
            1, #number of inputs
            None # parent
        )
        self.signals.set_update_time(0.10)
        self.signals.set_y_axis(-1.5, 1.5)

        self.signals.set_y_label('Amplitude', "")

        self.signals.enable_tags(True)
        self.signals.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.signals.enable_autoscale(False)
        self.signals.enable_grid(False)
        self.signals.enable_axis_labels(True)
        self.signals.enable_control_panel(False)
        self.signals.enable_stem_plot(False)


        labels = ['Observed signal', 'Filtered signal', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.signals.set_line_label(i, "Data {0}".format(i))
            else:
                self.signals.set_line_label(i, labels[i])
            self.signals.set_line_width(i, widths[i])
            self.signals.set_line_color(i, colors[i])
            self.signals.set_line_style(i, styles[i])
            self.signals.set_line_marker(i, markers[i])
            self.signals.set_line_alpha(i, alphas[i])

        self._signals_win = sip.wrapinstance(self.signals.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._signals_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.qtgui_time_sink_x_0 = qtgui.time_sink_f(
            1024, #size
            samp_rate/2, #samp_rate
            "Real", #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_time_sink_x_0.set_update_time(0.1)
        self.qtgui_time_sink_x_0.set_y_axis(-2, 2)

        self.qtgui_time_sink_x_0.set_y_label('Amplitude', "")

        self.qtgui_time_sink_x_0.enable_tags(True)
        self.qtgui_time_sink_x_0.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.qtgui_time_sink_x_0.enable_autoscale(False)
        self.qtgui_time_sink_x_0.enable_grid(False)
        self.qtgui_time_sink_x_0.enable_axis_labels(True)
        self.qtgui_time_sink_x_0.enable_control_panel(False)
        self.qtgui_time_sink_x_0.enable_stem_plot(False)


        labels = ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_time_sink_x_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_time_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_time_sink_x_0.set_line_width(i, widths[i])
            self.qtgui_time_sink_x_0.set_line_color(i, colors[i])
            self.qtgui_time_sink_x_0.set_line_style(i, styles[i])
            self.qtgui_time_sink_x_0.set_line_marker(i, markers[i])
            self.qtgui_time_sink_x_0.set_line_alpha(i, alphas[i])

        self._qtgui_time_sink_x_0_win = sip.wrapinstance(self.qtgui_time_sink_x_0.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_time_sink_x_0_win)
        self.qtgui_freq_sink_x_0 = qtgui.freq_sink_c(
            1024, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            (samp_rate/2), #bw
            "Freq", #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_0.set_update_time(0.1)
        self.qtgui_freq_sink_x_0.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_0.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_0.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_0.enable_autoscale(False)
        self.qtgui_freq_sink_x_0.enable_grid(False)
        self.qtgui_freq_sink_x_0.set_fft_average(0.1)
        self.qtgui_freq_sink_x_0.enable_axis_labels(True)
        self.qtgui_freq_sink_x_0.enable_control_panel(False)
        self.qtgui_freq_sink_x_0.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_0.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_0.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_0.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_0_win = sip.wrapinstance(self.qtgui_freq_sink_x_0.qwidget(), Qt.QWidget)

        self.top_layout.addWidget(self._qtgui_freq_sink_x_0_win)
        self.posterior = qtgui.time_sink_f(
            1024, #size
            samp_rate, #samp_rate
            'Posterior mode probabilities', #name
            3, #number of inputs
            None # parent
        )
        self.posterior.set_update_time(0.10)
        self.posterior.set_y_axis(-0.05, 1.05)

        self.posterior.set_y_label('Probability', "")

        self.posterior.enable_tags(True)
        self.posterior.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.posterior.enable_autoscale(False)
        self.posterior.enable_grid(False)
        self.posterior.enable_axis_labels(True)
        self.posterior.enable_control_panel(False)
        self.posterior.enable_stem_plot(False)


        labels = ['Tone 1 (bit 1)', 'Tone 2 (bit 0)', 'Silence', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(3):
            if len(labels[i]) == 0:
                self.posterior.set_line_label(i, "Data {0}".format(i))
            else:
                self.posterior.set_line_label(i, labels[i])
            self.posterior.set_line_width(i, widths[i])
            self.posterior.set_line_color(i, colors[i])
            self.posterior.set_line_style(i, styles[i])
            self.posterior.set_line_marker(i, markers[i])
            self.posterior.set_line_alpha(i, alphas[i])

        self._posterior_win = sip.wrapinstance(self.posterior.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._posterior_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.low_pass_filter_0 = filter.fir_filter_ccf(
            2,
            firdes.low_pass(
                1,
                samp_rate,
                0.35e6,
                0.01e6,
                window.WIN_HAMMING,
                6.76))
        self.high_pass_filter_0 = filter.fir_filter_ccf(
            1,
            firdes.high_pass(
                1,
                samp_rate,
                5e3,
                1e3,
                window.WIN_HAMMING,
                6.76))
        self.frequency = qtgui.time_sink_f(
            16, #size
            samp_rate/20, #samp_rate
            'Estimated tone frequencies', #name
            2, #number of inputs
            None # parent
        )
        self.frequency.set_update_time(0.010)
        self.frequency.set_y_axis(0, 4000)

        self.frequency.set_y_label('Frequency', 'Hz')

        self.frequency.enable_tags(True)
        self.frequency.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.frequency.enable_autoscale(False)
        self.frequency.enable_grid(False)
        self.frequency.enable_axis_labels(True)
        self.frequency.enable_control_panel(False)
        self.frequency.enable_stem_plot(False)


        labels = ['Tone 1 f1', 'Tone 2 f2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(2):
            if len(labels[i]) == 0:
                self.frequency.set_line_label(i, "Data {0}".format(i))
            else:
                self.frequency.set_line_label(i, labels[i])
            self.frequency.set_line_width(i, widths[i])
            self.frequency.set_line_color(i, colors[i])
            self.frequency.set_line_style(i, styles[i])
            self.frequency.set_line_marker(i, markers[i])
            self.frequency.set_line_alpha(i, alphas[i])

        self._frequency_win = sip.wrapinstance(self.frequency.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._frequency_win, 1, 1, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.blocks_null_sink_0 = blocks.null_sink(gr.sizeof_float*1)
        self.blocks_multiply_xx_0 = blocks.multiply_vcc(1)
        self.blocks_file_source_0 = blocks.file_source(gr.sizeof_gr_complex*1, '/home/gnem/HackRadio/GarageKey432_918_550k__1_2M', True, 10000000, 10000)
        self.blocks_file_source_0.set_begin_tag(pmt.PMT_NIL)
        self.blocks_complex_to_float_0 = blocks.complex_to_float(1)
        self.analog_sig_source_x_0 = analog.sig_source_c(samp_rate, analog.GR_COS_WAVE, (-0.4e6), 1, 0, 0)
        self.adaptivefsk_adaptive_fsk_ff_0 = adaptivefsk.adaptive_fsk_ff(adaptivefsk.detector_config(
            sample_rate=10000,
            transition_matrix=[[89/90, 1/180, 1/180], [1/180, 89/90, 1/180], [1/180, 1/180, 89/90]],
            noise_std=0.5,
            initial_f1=1320,
            initial_f2=2000,
            initial_covariance=[[0.12**2, 0], [0, 0.12**2]],
            frequency_bounds=[[500, 1550], [1600, 2800]],
            grid_points=65,
            refine_at=[270, 540, 1080, 1620]))


        ##################################################
        # Connections
        ##################################################
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 0), (self.blocks_null_sink_0, 0))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 6), (self.frequency, 1))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 5), (self.frequency, 0))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 1), (self.posterior, 0))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 2), (self.posterior, 1))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 3), (self.posterior, 2))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 7), (self.signals, 0))
        self.connect((self.adaptivefsk_adaptive_fsk_ff_0, 4), (self.state_level, 0))
        self.connect((self.analog_sig_source_x_0, 0), (self.blocks_multiply_xx_0, 1))
        self.connect((self.blocks_complex_to_float_0, 0), (self.adaptivefsk_adaptive_fsk_ff_0, 0))
        self.connect((self.blocks_complex_to_float_0, 0), (self.qtgui_time_sink_x_0, 0))
        self.connect((self.blocks_file_source_0, 0), (self.high_pass_filter_0, 0))
        self.connect((self.blocks_multiply_xx_0, 0), (self.low_pass_filter_0, 0))
        self.connect((self.high_pass_filter_0, 0), (self.blocks_multiply_xx_0, 0))
        self.connect((self.low_pass_filter_0, 0), (self.blocks_complex_to_float_0, 0))
        self.connect((self.low_pass_filter_0, 0), (self.qtgui_freq_sink_x_0, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("GNU Radio", "IQfromFile2")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.analog_sig_source_x_0.set_sampling_freq(self.samp_rate)
        self.frequency.set_samp_rate(self.samp_rate/20)
        self.high_pass_filter_0.set_taps(firdes.high_pass(1, self.samp_rate, 5e3, 1e3, window.WIN_HAMMING, 6.76))
        self.low_pass_filter_0.set_taps(firdes.low_pass(1, self.samp_rate, 0.35e6, 0.01e6, window.WIN_HAMMING, 6.76))
        self.posterior.set_samp_rate(self.samp_rate)
        self.qtgui_freq_sink_x_0.set_frequency_range(0, (self.samp_rate/2))
        self.qtgui_time_sink_x_0.set_samp_rate(self.samp_rate/2)
        self.signals.set_samp_rate(self.samp_rate)
        self.state_level.set_samp_rate(self.samp_rate)




def main(top_block_cls=IQfromFile2, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
