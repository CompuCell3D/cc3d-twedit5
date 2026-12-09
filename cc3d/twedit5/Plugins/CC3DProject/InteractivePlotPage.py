import math

from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QColor, QDoubleValidator, QFont
from PyQt6.QtWidgets import QInputDialog, QLabel, QTableWidgetItem, QWizardPage

from cc3d.twedit5.Plugins.CC3DProject.ui_interactiveplotpage import Ui_interactivePlotPage

try:
    import pyqtgraph as pg
except ImportError:
    pg = None


DEFAULT_X_AXIS_TITLE = "MonteCarlo Step (MCS)"
DEFAULT_X_VALUE = "mcs"
DEFAULT_HISTOGRAM_X_AXIS_TITLE = "Volume"
DEFAULT_HISTOGRAM_X_VALUE = "cell.volume"
OTHER_SERIES_LABEL = "Other..."
CELL_TYPE_SERIES_PREFIX = "Cell type: "
DEFAULT_COLORS = ["red", "green", "blue", "magenta", "cyan", "yellow", "white"]
LINE_PLOT_TYPE = "Line"
HISTOGRAM_PLOT_TYPE = "Histogram"
LINE_SERIES_STYLE = "Line"
DOTS_SERIES_STYLE = "Dots"
LEFT_Y_AXIS = "Left"
RIGHT_Y_AXIS = "Right"
CC3D_PLOTS_URL = "https://compucell3dreferencemanual.readthedocs.io/en/latest/example_plots_histograms.html#"
PLOT_INFO_FONT_SIZE = 10

class InteractivePlotPage(QWizardPage):
    """Wizard page that collects PyQtGraph plot window configuration."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_interactivePlotPage()
        self.ui.setupUi(self)
        plot_info_font = QFont()
        plot_info_font.setPointSize(PLOT_INFO_FONT_SIZE)
        self.ui.descriptionTextBrowser.setFont(plot_info_font)
        plots_info = self.ui.descriptionTextBrowser.toHtml()
        url_plots = f'''<p><a href="{CC3D_PLOTS_URL}"> Adding plots to CC3D python steppable (CC3D reference manual)</a></p> '''
        plots_info = plots_info + url_plots
        self.ui.descriptionTextBrowser.setOpenExternalLinks(True)
        self.ui.descriptionTextBrowser.clear()
        self.ui.descriptionTextBrowser.setHtml(plots_info)
        self.cell_types = []
        self.plots = []
        self.draft_plot = self._new_plot()
        self.current_plot_index = -1
        self._loading_plot = False
        self._custom_series_names = []
        self._prompting_custom_y_value = False

        self._setup_preview()
        self._setup_series_controls()
        self._connect_signals()
        self.ui.xValueLE.setText(DEFAULT_X_VALUE)
        self.set_cell_types(["Medium"])
        self._load_plot(-1)

    def _setup_preview(self):
        if pg is None:
            self.preview_widget = QLabel("PyQtGraph is not available in this environment.")
            self.preview_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            self.preview_widget = pg.PlotWidget()
            self.preview_widget.showGrid(x=True, y=True)
            self.preview_widget.setBackground(QColor(245, 245, 245))
        self.ui.previewLayout.addWidget(self.preview_widget)

    def _connect_signals(self):
        self.ui.addPlotPB.clicked.connect(self.on_add_plot_clicked)
        self.ui.removePlotPB.clicked.connect(self.on_remove_plot_clicked)
        self.ui.addSeriesPB.clicked.connect(self.on_add_series_clicked)
        self.ui.removeSeriesPB.clicked.connect(self.on_remove_series_clicked)
        self.ui.secondYAxisCB.toggled.connect(self.on_second_y_axis_toggled)
        self.ui.yValueCB.currentIndexChanged.connect(self.on_y_value_changed)
        self.ui.plotListWidget.currentRowChanged.connect(self.on_plot_selection_changed)
        self.ui.titleLE.textChanged.connect(self.on_plot_field_changed)
        self.ui.xAxisTitleLE.textChanged.connect(self.on_plot_field_changed)
        self.ui.yAxisTitleLE.textChanged.connect(self.on_plot_field_changed)
        self.ui.linePlotRB.toggled.connect(self.on_plot_type_changed)
        self.ui.histogramPlotRB.toggled.connect(self.on_plot_type_changed)
        self.ui.yLogScaleCB.toggled.connect(self.on_y_log_scale_toggled)
        self.ui.autoscaleYAxisCB.toggled.connect(self.on_autoscale_y_axis_toggled)
        self.ui.showLegendCB.toggled.connect(self.on_plot_field_changed)

    def _setup_series_controls(self):
        self.ui.seriesStyleCB.addItems([LINE_SERIES_STYLE, DOTS_SERIES_STYLE])
        self.ui.seriesStyleCB.setCurrentText(LINE_SERIES_STYLE)
        self.ui.yAxisCB.addItems([LEFT_Y_AXIS, RIGHT_Y_AXIS])
        self.ui.yAxisCB.setCurrentText(LEFT_Y_AXIS)
        self.ui.yAxisCB.setEnabled(False)
        self.ui.yMinLE.setValidator(QDoubleValidator())
        self.ui.yMaxLE.setValidator(QDoubleValidator())

    def set_cell_types(self, cell_types):
        self.cell_types = list(cell_types)
        current_text = self.ui.yValueCB.currentText()
        self.ui.yValueCB.blockSignals(True)
        self.ui.yValueCB.clear()
        for cell_type in self.cell_types:
            self.ui.yValueCB.addItem(CELL_TYPE_SERIES_PREFIX + cell_type, {"type": "cell_type", "name": cell_type})
        for custom_name in self._custom_series_names:
            self.ui.yValueCB.addItem(custom_name, {"type": "custom", "name": custom_name})
        self.ui.yValueCB.addItem(OTHER_SERIES_LABEL, {"type": "other"})
        index = self.ui.yValueCB.findText(current_text)
        if index >= 0:
            self.ui.yValueCB.setCurrentIndex(index)
        self.ui.yValueCB.blockSignals(False)

    def _prompt_for_custom_y_value(self):
        if self._prompting_custom_y_value:
            return None
        self._prompting_custom_y_value = True
        y_expression, accepted = QInputDialog.getText(
            self,
            "User Defined Data Series",
            "Y data value or Python expression:"
        )
        y_expression = y_expression.strip()
        if not accepted or not y_expression:
            self._prompting_custom_y_value = False
            return None

        self.ui.yValueCB.blockSignals(True)
        if y_expression not in self._custom_series_names:
            self._custom_series_names.append(y_expression)
            insert_index = max(0, self.ui.yValueCB.count() - 1)
            self.ui.yValueCB.insertItem(
                insert_index,
                y_expression,
                {"type": "custom", "name": y_expression}
            )

        index = self.ui.yValueCB.findText(y_expression)
        if index >= 0:
            self.ui.yValueCB.setCurrentIndex(index)
        self.ui.yValueCB.blockSignals(False)
        self._prompting_custom_y_value = False
        return y_expression

    def _new_plot(self):
        plot_number = len(self.plots) + 1
        return {
            "title": f"Plot {plot_number}",
            "plot_type": LINE_PLOT_TYPE,
            "x_axis_title": DEFAULT_X_AXIS_TITLE,
            "y_axis_title": "",
            "x_scale": "linear",
            "y_scale": "linear",
            "autoscale_y_axis": True,
            "legend": True,
            "second_y_axis": False,
            "series": []
        }

    def _display_title_for_plot(self, plot, index):
        return plot["title"] or f"Plot {index + 1}"

    def add_plot(self):
        self._save_current_plot()
        if self.current_plot_index >= 0:
            self.ui.plotListWidget.clearSelection()
            self.current_plot_index = -1
            self.draft_plot = self._new_plot()
            self._load_plot(-1)
            return

        plot = dict(self.draft_plot)
        plot["series"] = list(self.draft_plot["series"])
        plot_index = len(self.plots)
        if not plot["title"]:
            plot["title"] = f"Plot {plot_index + 1}"
        self.plots.append(plot)
        self.ui.plotListWidget.addItem(self._display_title_for_plot(plot, plot_index))

        self.draft_plot = self._new_plot()
        self.ui.plotListWidget.clearSelection()
        self.current_plot_index = -1
        self._load_plot(-1)

    def _current_plot(self):
        if self.current_plot_index == -1:
            return self.draft_plot
        if 0 <= self.current_plot_index < len(self.plots):
            return self.plots[self.current_plot_index]
        return None

    def _load_plot(self, index):
        self._loading_plot = True
        plot = self._current_plot()
        enabled = plot is not None
        self.ui.plotParamsGB.setEnabled(enabled)
        self.ui.seriesGB.setEnabled(enabled)
        if plot is None:
            self._loading_plot = False
            return

        self.ui.titleLE.setText(plot["title"])
        self.ui.xAxisTitleLE.setText(plot["x_axis_title"])
        self.ui.yAxisTitleLE.setText(plot["y_axis_title"])
        self.ui.linePlotRB.setChecked(plot.get("plot_type", LINE_PLOT_TYPE) == LINE_PLOT_TYPE)
        self.ui.histogramPlotRB.setChecked(plot.get("plot_type") == HISTOGRAM_PLOT_TYPE)
        self.ui.yLogScaleCB.setChecked(plot["y_scale"] == "log")
        self.ui.autoscaleYAxisCB.setChecked(plot.get("autoscale_y_axis", True))
        self.ui.showLegendCB.setChecked(plot["legend"])
        self.ui.secondYAxisCB.setChecked(plot.get("second_y_axis", False))
        self._fill_series_table(plot["series"])
        self._loading_plot = False
        self._update_series_axis_controls()
        self._update_preview()

    def _save_current_plot(self):
        plot = self._current_plot()
        if plot is None:
            return
        title = self.ui.titleLE.text().strip()
        if not title:
            if self.current_plot_index >= 0:
                title = f"Plot {self.current_plot_index + 1}"
            else:
                title = f"Plot {len(self.plots) + 1}"
        plot["title"] = title
        plot["plot_type"] = HISTOGRAM_PLOT_TYPE if self.ui.histogramPlotRB.isChecked() else LINE_PLOT_TYPE
        plot["x_axis_title"] = self.ui.xAxisTitleLE.text().strip() or DEFAULT_X_AXIS_TITLE
        plot["y_axis_title"] = self.ui.yAxisTitleLE.text().strip()
        plot["x_scale"] = "linear"
        plot["y_scale"] = "log" if self.ui.yLogScaleCB.isChecked() else "linear"
        plot["autoscale_y_axis"] = self.ui.yLogScaleCB.isChecked() or self.ui.autoscaleYAxisCB.isChecked()
        plot["legend"] = self.ui.showLegendCB.isChecked()
        plot["second_y_axis"] = self.ui.secondYAxisCB.isChecked() and plot["y_scale"] != "log"
        plot["series"] = self._series_from_table()
        self._update_series_separate_y_axis_options(plot)
        if self.current_plot_index >= 0:
            item = self.ui.plotListWidget.item(self.current_plot_index)
            if item is not None:
                item.setText(self._display_title_for_plot(plot, self.current_plot_index))

    def _fill_series_table(self, series):
        self.ui.seriesTable.setRowCount(0)
        for entry in series:
            self._append_series_row(entry)

    def _append_series_row(self, entry):
        row = self.ui.seriesTable.rowCount()
        self.ui.seriesTable.insertRow(row)
        values = [
            entry["name"],
            entry["x"],
            entry["y"],
            entry.get("axis", LEFT_Y_AXIS),
            entry.get("y_min", ""),
            entry.get("y_max", "")
        ]
        for column, value in enumerate(values):
            item = QTableWidgetItem(value)
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if column == 0:
                item.setData(Qt.ItemDataRole.UserRole, entry.get("style", LINE_SERIES_STYLE))
            self.ui.seriesTable.setItem(row, column, item)

    def _series_from_table(self):
        series = []
        use_second_y_axis = self.ui.secondYAxisCB.isChecked()
        for row in range(self.ui.seriesTable.rowCount()):
            name_item = self.ui.seriesTable.item(row, 0)
            name = name_item.text()
            x_value = self.ui.seriesTable.item(row, 1).text()
            y_value = self.ui.seriesTable.item(row, 2).text()
            axis = self.ui.seriesTable.item(row, 3).text() if use_second_y_axis else LEFT_Y_AXIS
            y_min = self.ui.seriesTable.item(row, 4).text()
            y_max = self.ui.seriesTable.item(row, 5).text()
            style = name_item.data(Qt.ItemDataRole.UserRole) or LINE_SERIES_STYLE
            source_type = "cell_type" if y_value in self.cell_types else "custom"
            series.append({
                "name": name,
                "x": x_value,
                "y": y_value,
                "source_type": source_type,
                "axis": axis,
                "style": style,
                "separate_y_axis": False,
                "y_min": y_min,
                "y_max": y_max
            })
        return series

    def _set_series_table_axis(self, axis):
        for row in range(self.ui.seriesTable.rowCount()):
            axis_item = self.ui.seriesTable.item(row, 3)
            if axis_item is not None:
                axis_item.setText(axis)

    def _update_series_separate_y_axis_options(self, plot):
        series = plot.get("series", [])
        if not series:
            return

        use_second_y_axis = bool(plot.get("second_y_axis", False))
        if not use_second_y_axis:
            for entry in series:
                entry["axis"] = LEFT_Y_AXIS
                entry["separate_y_axis"] = False
            return
        first_series_y_range = self._series_y_range(series[0])
        for index, entry in enumerate(series):
            entry["separate_y_axis"] = bool(
                self._series_has_y_range(entry)
                or (
                    index > 0
                    and self._series_y_range(entry) != first_series_y_range
                )
            )

    @staticmethod
    def _series_y_range(series_entry):
        y_range = []
        for key in ("y_min", "y_max"):
            value = series_entry.get(key, "")
            if value == "":
                y_range.append(None)
                continue
            try:
                y_range.append(float(value))
            except ValueError:
                y_range.append(None)
        return tuple(y_range)

    @staticmethod
    def _series_has_y_range(series_entry):
        y_min, y_max = InteractivePlotPage._series_y_range(series_entry)
        return y_min is not None or y_max is not None

    def _line_plot_with_multiple_series(self, plot=None):
        if plot is None:
            plot = self._current_plot()
        if plot is None:
            return False
        return plot.get("plot_type", LINE_PLOT_TYPE) == LINE_PLOT_TYPE and len(plot.get("series", [])) > 1

    def _line_plot_can_add_secondary_axis(self, plot=None):
        if plot is None:
            plot = self._current_plot()
        if plot is None:
            return False
        return (
            plot.get("plot_type", LINE_PLOT_TYPE) == LINE_PLOT_TYPE
            and len(plot.get("series", [])) >= 1
            and not self.ui.yLogScaleCB.isChecked()
        )

    def _update_series_axis_controls(self):
        plot = self._current_plot()
        y_log_scale = self.ui.yLogScaleCB.isChecked()
        self.ui.seriesStyleCB.setEnabled(not y_log_scale)
        if y_log_scale:
            self.ui.seriesStyleCB.setCurrentText(DOTS_SERIES_STYLE)
            for row in range(self.ui.seriesTable.rowCount()):
                self.ui.seriesTable.item(row, 0).setData(Qt.ItemDataRole.UserRole, DOTS_SERIES_STYLE)
            if plot is not None:
                for entry in plot["series"]:
                    entry["style"] = DOTS_SERIES_STYLE
        enable_second_axis = self._line_plot_can_add_secondary_axis(plot)
        self.ui.secondYAxisCB.setEnabled(enable_second_axis)
        if not enable_second_axis:
            self.ui.secondYAxisCB.blockSignals(True)
            self.ui.secondYAxisCB.setChecked(False)
            self.ui.secondYAxisCB.blockSignals(False)
        enable_axis_choice = enable_second_axis and self.ui.secondYAxisCB.isChecked()
        self.ui.yAxisCB.setEnabled(enable_axis_choice)
        if not enable_axis_choice:
            self.ui.yAxisCB.setCurrentText(LEFT_Y_AXIS)
            self._set_series_table_axis(LEFT_Y_AXIS)

        self._sync_y_autoscale_controls()
        autoscale_y_axis = self.ui.autoscaleYAxisCB.isChecked()
        if autoscale_y_axis:
            self.ui.yMinLE.clear()
            self.ui.yMaxLE.clear()
            self._set_y_range_controls_enabled(False)
        enable_ranges = (
            plot is not None
            and plot.get("plot_type", LINE_PLOT_TYPE) == LINE_PLOT_TYPE
            and not autoscale_y_axis
        )
        self._set_y_range_controls_enabled(enable_ranges)

    def _set_y_range_controls_enabled(self, enabled):
        self.ui.yMinLabel.setEnabled(enabled)
        self.ui.yMinLE.setEnabled(enabled)
        self.ui.yMaxLabel.setEnabled(enabled)
        self.ui.yMaxLE.setEnabled(enabled)

    def _sync_y_autoscale_controls(self):
        y_log_scale = self.ui.yLogScaleCB.isChecked()
        self.ui.autoscaleYAxisCB.setEnabled(not y_log_scale)
        if self.ui.autoscaleYAxisCB.isChecked():
            self._set_y_range_controls_enabled(False)
        if y_log_scale:
            self.ui.autoscaleYAxisCB.blockSignals(True)
            self.ui.autoscaleYAxisCB.setChecked(True)
            self.ui.autoscaleYAxisCB.blockSignals(False)
            self.ui.yMinLE.clear()
            self.ui.yMaxLE.clear()
            self._set_y_range_controls_enabled(False)

    def _update_preview(self):
        if pg is None:
            return
        self.preview_widget.clear()
        plot = self._current_plot()
        if plot is None:
            return
        self.preview_widget.setTitle(plot["title"])
        self.preview_widget.setLabel("bottom", plot["x_axis_title"])
        self.preview_widget.setLabel("left", plot["y_axis_title"])
        self.preview_widget.setLogMode(x=False, y=plot["y_scale"] == "log")
        x_values = list(range(0, 10))
        for index, entry in enumerate(plot["series"] or [{"name": "series"}]):
            color = DEFAULT_COLORS[index % len(DEFAULT_COLORS)]
            if plot.get("plot_type", LINE_PLOT_TYPE) == HISTOGRAM_PLOT_TYPE:
                heights = [max(1, 10 - abs(i - 5) + index) if plot["y_scale"] == "log" else 10 - abs(i - 5) + index
                           for i in range(10)]
                bar_x_values = list(range(10))
                self.preview_widget.addItem(
                    pg.BarGraphItem(
                        x=bar_x_values,
                        height=heights,
                        width=0.8,
                        brush=color,
                        pen=pg.mkPen(color),
                        name=entry["name"]
                    )
                )
            else:
                y_values = [max(1, i + index + 1) if plot["y_scale"] == "log" else math.sin(i / 2.0) + index
                            for i in x_values]
                if entry.get("style", LINE_SERIES_STYLE) == DOTS_SERIES_STYLE:
                    self.preview_widget.plot(x_values, y_values, pen=None, symbol="o", symbolBrush=color, name=entry["name"])
                else:
                    pen = pg.mkPen(color, width=2)
                    self.preview_widget.plot(x_values, y_values, pen=pen, name=entry["name"])

    @pyqtSlot()
    def on_add_plot_clicked(self):
        self.add_plot()

    @pyqtSlot()
    def on_remove_plot_clicked(self):
        row = self.ui.plotListWidget.currentRow()
        if row < 0:
            return
        self.plots.pop(row)
        self.ui.plotListWidget.takeItem(row)
        if self.plots:
            new_row = min(row, len(self.plots) - 1)
            self.ui.plotListWidget.blockSignals(True)
            self.ui.plotListWidget.setCurrentRow(new_row)
            self.ui.plotListWidget.blockSignals(False)
            self.current_plot_index = new_row
            self._load_plot(new_row)
        else:
            self.ui.plotListWidget.clearSelection()
            self.current_plot_index = -1
            self.draft_plot = self._new_plot()
            self._load_plot(-1)

    @pyqtSlot(int)
    def on_plot_selection_changed(self, row):
        if self._loading_plot:
            return
        self._save_current_plot()
        self.current_plot_index = row
        self._load_plot(row)

    @pyqtSlot()
    def on_plot_field_changed(self):
        if self._loading_plot:
            return
        self._save_current_plot()
        self._update_preview()

    @pyqtSlot(bool)
    def on_plot_type_changed(self, checked):
        if self._loading_plot or not checked:
            return
        if self.ui.histogramPlotRB.isChecked():
            self.ui.xAxisTitleLE.setText(DEFAULT_HISTOGRAM_X_AXIS_TITLE)
            self.ui.xValueLE.setText(DEFAULT_HISTOGRAM_X_VALUE)
        else:
            if self.ui.xAxisTitleLE.text().strip() == DEFAULT_HISTOGRAM_X_AXIS_TITLE:
                self.ui.xAxisTitleLE.setText(DEFAULT_X_AXIS_TITLE)
            if self.ui.xValueLE.text().strip() == DEFAULT_HISTOGRAM_X_VALUE:
                self.ui.xValueLE.setText(DEFAULT_X_VALUE)
        self._save_current_plot()
        self._update_series_axis_controls()
        self._update_preview()

    @pyqtSlot(bool)
    def on_second_y_axis_toggled(self, checked):
        if self._loading_plot:
            return
        axis_picker_enabled = checked and self._line_plot_can_add_secondary_axis()
        self.ui.yAxisCB.setEnabled(axis_picker_enabled)
        if not axis_picker_enabled:
            self.ui.yAxisCB.setCurrentText(LEFT_Y_AXIS)
            self._set_series_table_axis(LEFT_Y_AXIS)
        self._save_current_plot()

    @pyqtSlot(bool)
    def on_autoscale_y_axis_toggled(self, checked):
        if checked:
            self.ui.yMinLE.clear()
            self.ui.yMaxLE.clear()
            self._set_y_range_controls_enabled(False)
        if self._loading_plot:
            return
        self._save_current_plot()
        self._update_series_axis_controls()
        self._update_preview()

    @pyqtSlot(bool)
    def on_y_log_scale_toggled(self, checked):
        if checked:
            self.ui.autoscaleYAxisCB.setChecked(True)
            self.ui.yMinLE.clear()
            self.ui.yMaxLE.clear()
            self._set_y_range_controls_enabled(False)
        if self._loading_plot:
            return
        self._save_current_plot()
        self._update_series_axis_controls()
        self._update_preview()

    @pyqtSlot(int)
    def on_y_value_changed(self, index):
        if self._prompting_custom_y_value:
            return
        if index < 0:
            return
        data = self.ui.yValueCB.itemData(index)
        if not data or data.get("type") != "other":
            return
        previous_index = index - 1 if index > 0 else 0
        y_expression = self._prompt_for_custom_y_value()
        if y_expression is None:
            self.ui.yValueCB.blockSignals(True)
            self.ui.yValueCB.setCurrentIndex(previous_index)
            self.ui.yValueCB.blockSignals(False)

    @pyqtSlot()
    def on_add_series_clicked(self):
        plot = self._current_plot()
        if plot is None:
            return
        data = self.ui.yValueCB.currentData()
        if data is None:
            return
        if data.get("type") == "other":
            y_expression = self._prompt_for_custom_y_value()
            if y_expression is None:
                return
            y_value = y_expression
            source_type = "custom"
        else:
            y_value = data["name"]
            source_type = data["type"]
        x_value = self.ui.xValueLE.text().strip() or DEFAULT_X_VALUE
        if source_type == "custom":
            name = y_value
        elif self.ui.histogramPlotRB.isChecked():
            name = f"{y_value} volume histogram"
        else:
            name = f"{y_value} count"
        axis = self.ui.yAxisCB.currentText() if self.ui.yAxisCB.isEnabled() else LEFT_Y_AXIS
        y_min = ""
        y_max = ""
        if not self.ui.autoscaleYAxisCB.isChecked():
            y_min = self.ui.yMinLE.text().strip()
            y_max = self.ui.yMaxLE.text().strip()
        entry = {
            "name": name,
            "x": x_value,
            "y": y_value,
            "source_type": source_type,
            "axis": axis,
            "style": DOTS_SERIES_STYLE if self.ui.yLogScaleCB.isChecked() else self.ui.seriesStyleCB.currentText(),
            "y_min": y_min,
            "y_max": y_max
        }
        plot["series"].append(entry)
        self._update_series_separate_y_axis_options(plot)
        self._append_series_row(entry)
        self._update_series_axis_controls()
        self._update_preview()

    @pyqtSlot()
    def on_remove_series_clicked(self):
        row = self.ui.seriesTable.currentRow()
        if row < 0:
            return
        self.ui.seriesTable.removeRow(row)
        self._save_current_plot()
        self._update_series_axis_controls()
        self._update_preview()

    def get_plot_data(self):
        self._save_current_plot()
        return [
            {
                "title": plot["title"],
                "plot_type": plot.get("plot_type", LINE_PLOT_TYPE),
                "x_axis_title": plot["x_axis_title"],
                "y_axis_title": plot["y_axis_title"],
                "x_scale": plot["x_scale"],
                "y_scale": plot["y_scale"],
                "autoscale_y_axis": plot.get("autoscale_y_axis", True),
                "legend": plot["legend"],
                "second_y_axis": plot.get("second_y_axis", False),
                "series": list(plot["series"])
            }
            for plot in self.plots
            if plot["series"]
        ]
