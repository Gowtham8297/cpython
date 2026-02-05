"""Tkinter UI for fitting a simple linear regression model.

This script lets you enter (x, y) points, fit a line using ordinary
least squares, and visualize the points along with the fitted line.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

CANVAS_WIDTH = 520
CANVAS_HEIGHT = 360
PADDING = 40


class LinearRegressionUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Linear Regression UI")
        self.resizable(False, False)

        self.points: list[tuple[float, float]] = []

        self._build_inputs()
        self._build_canvas()
        self._build_results()
        self._redraw()

    def _build_inputs(self) -> None:
        frame = tk.Frame(self)
        frame.pack(padx=10, pady=10, fill=tk.X)

        tk.Label(frame, text="X:").grid(row=0, column=0, sticky=tk.W)
        self.x_entry = tk.Entry(frame, width=10)
        self.x_entry.grid(row=0, column=1, padx=(0, 10))

        tk.Label(frame, text="Y:").grid(row=0, column=2, sticky=tk.W)
        self.y_entry = tk.Entry(frame, width=10)
        self.y_entry.grid(row=0, column=3, padx=(0, 10))

        add_btn = tk.Button(frame, text="Add point", command=self._add_point)
        add_btn.grid(row=0, column=4, padx=(0, 10))

        fit_btn = tk.Button(frame, text="Fit line", command=self._fit_line)
        fit_btn.grid(row=0, column=5, padx=(0, 10))

        clear_btn = tk.Button(frame, text="Clear", command=self._clear_points)
        clear_btn.grid(row=0, column=6)

        self.points_list = tk.Listbox(frame, height=5, width=30)
        self.points_list.grid(row=1, column=0, columnspan=4, pady=(8, 0), sticky=tk.W)

        sample_btn = tk.Button(frame, text="Load sample", command=self._load_sample)
        sample_btn.grid(row=1, column=4, columnspan=3, padx=5, pady=(8, 0))

    def _build_canvas(self) -> None:
        self.canvas = tk.Canvas(
            self,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg="white",
            highlightthickness=1,
            highlightbackground="#ccc",
        )
        self.canvas.pack(padx=10, pady=(0, 10))

    def _build_results(self) -> None:
        frame = tk.Frame(self)
        frame.pack(padx=10, pady=(0, 10), fill=tk.X)

        self.slope_label = tk.Label(frame, text="Slope: --")
        self.slope_label.pack(anchor=tk.W)

        self.intercept_label = tk.Label(frame, text="Intercept: --")
        self.intercept_label.pack(anchor=tk.W)

        self.equation_label = tk.Label(frame, text="Equation: y = m x + b")
        self.equation_label.pack(anchor=tk.W)

    def _add_point(self) -> None:
        try:
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())
        except ValueError:
            messagebox.showerror("Invalid input", "Enter numeric values for X and Y.")
            return

        self.points.append((x, y))
        self.points_list.insert(tk.END, f"({x:.3f}, {y:.3f})")
        self.x_entry.delete(0, tk.END)
        self.y_entry.delete(0, tk.END)
        self._redraw()

    def _fit_line(self) -> None:
        if len(self.points) < 2:
            messagebox.showwarning("Not enough data", "Add at least two points.")
            return

        slope, intercept = self._compute_fit()
        if slope is None or intercept is None:
            messagebox.showerror(
                "Fit error",
                "Cannot fit a line with identical X values.",
            )
            return

        self.slope_label.config(text=f"Slope: {slope:.4f}")
        self.intercept_label.config(text=f"Intercept: {intercept:.4f}")
        self.equation_label.config(text=f"Equation: y = {slope:.4f} x + {intercept:.4f}")
        self._redraw()

    def _compute_fit(self) -> tuple[float | None, float | None]:
        n = len(self.points)
        sum_x = sum(x for x, _ in self.points)
        sum_y = sum(y for _, y in self.points)
        sum_xy = sum(x * y for x, y in self.points)
        sum_xx = sum(x * x for x, _ in self.points)

        denominator = n * sum_xx - sum_x * sum_x
        if denominator == 0:
            return None, None
        slope = (n * sum_xy - sum_x * sum_y) / denominator
        intercept = (sum_y - slope * sum_x) / n
        return slope, intercept

    def _clear_points(self) -> None:
        self.points.clear()
        self.points_list.delete(0, tk.END)
        self.slope_label.config(text="Slope: --")
        self.intercept_label.config(text="Intercept: --")
        self.equation_label.config(text="Equation: y = m x + b")
        self._redraw()

    def _load_sample(self) -> None:
        sample = [(-2.0, -1.0), (-1.0, 0.5), (0.0, 1.2), (1.0, 2.2), (2.0, 2.9)]
        self.points = sample.copy()
        self.points_list.delete(0, tk.END)
        for x, y in self.points:
            self.points_list.insert(tk.END, f"({x:.3f}, {y:.3f})")
        self._fit_line()

    def _data_bounds(self) -> tuple[float, float, float, float]:
        xs = [x for x, _ in self.points]
        ys = [y for _, y in self.points]
        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)

        if min_x == max_x:
            min_x -= 1.0
            max_x += 1.0
        if min_y == max_y:
            min_y -= 1.0
            max_y += 1.0

        return min_x, max_x, min_y, max_y

    def _to_canvas_coords(self, x: float, y: float, bounds: tuple[float, float, float, float]) -> tuple[float, float]:
        min_x, max_x, min_y, max_y = bounds
        plot_width = CANVAS_WIDTH - 2 * PADDING
        plot_height = CANVAS_HEIGHT - 2 * PADDING

        scale_x = plot_width / (max_x - min_x)
        scale_y = plot_height / (max_y - min_y)

        canvas_x = PADDING + (x - min_x) * scale_x
        canvas_y = CANVAS_HEIGHT - PADDING - (y - min_y) * scale_y
        return canvas_x, canvas_y

    def _draw_axes(self, bounds: tuple[float, float, float, float]) -> None:
        min_x, max_x, min_y, max_y = bounds
        origin_x, origin_y = self._to_canvas_coords(0, 0, bounds)

        if min_y <= 0 <= max_y:
            self.canvas.create_line(PADDING, origin_y, CANVAS_WIDTH - PADDING, origin_y, fill="#888")
        if min_x <= 0 <= max_x:
            self.canvas.create_line(origin_x, PADDING, origin_x, CANVAS_HEIGHT - PADDING, fill="#888")

    def _draw_points(self, bounds: tuple[float, float, float, float]) -> None:
        for x, y in self.points:
            canvas_x, canvas_y = self._to_canvas_coords(x, y, bounds)
            self.canvas.create_oval(
                canvas_x - 4,
                canvas_y - 4,
                canvas_x + 4,
                canvas_y + 4,
                fill="#1f77b4",
                outline="",
            )

    def _draw_fit_line(self, bounds: tuple[float, float, float, float]) -> None:
        if len(self.points) < 2:
            return
        slope, intercept = self._compute_fit()
        if slope is None or intercept is None:
            return

        min_x, max_x, _, _ = bounds
        start = (min_x, slope * min_x + intercept)
        end = (max_x, slope * max_x + intercept)

        start_x, start_y = self._to_canvas_coords(*start, bounds)
        end_x, end_y = self._to_canvas_coords(*end, bounds)
        self.canvas.create_line(start_x, start_y, end_x, end_y, fill="#d62728", width=2)

    def _redraw(self) -> None:
        self.canvas.delete("all")
        if not self.points:
            self.canvas.create_text(
                CANVAS_WIDTH / 2,
                CANVAS_HEIGHT / 2,
                text="Add points to visualize the regression.",
                fill="#666",
            )
            return

        bounds = self._data_bounds()
        self._draw_axes(bounds)
        self._draw_points(bounds)
        self._draw_fit_line(bounds)


if __name__ == "__main__":
    app = LinearRegressionUI()
    app.mainloop()
