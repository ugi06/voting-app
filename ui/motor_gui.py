import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import matplotlib.cm as cm
from matplotlib.colors import LogNorm
import numpy as np

from core.generator import PatternEngine
from config.settings import ENGINE_DEFAULTS

class MotorGUI:
    def __init__(self):
        self.engine = PatternEngine()
        self.params = ENGINE_DEFAULTS.copy()
        
        self.fig, self.ax = plt.subplots(figsize=(10, 6.18))
        plt.subplots_adjust(bottom=0.30)
        self.ax.axis("off")
        
        self.setup_ui()
        self.update_plot()

    def setup_ui(self):
        ax_step  = plt.axes([0.15, 0.20, 0.65, 0.03])
        ax_angle = plt.axes([0.15, 0.15, 0.65, 0.03])
        ax_poly  = plt.axes([0.15, 0.10, 0.65, 0.03])
        ax_iter  = plt.axes([0.15, 0.05, 0.65, 0.03])

        self.s_step  = Slider(ax_step,  "Step",   0.05, 0.6,    valinit=self.params["step"])
        self.s_angle = Slider(ax_angle, "Angle",  0.05, np.pi,  valinit=self.params["angle_amp"])
        self.s_poly  = Slider(ax_poly,  "Polygon", 3, 20,       valinit=self.params["n_sides"], valstep=1)
        self.s_iter  = Slider(ax_iter,  "Iters",   20000, 200000, valinit=self.params["N"], valstep=10000)

        for s in [self.s_step, self.s_angle, self.s_poly, self.s_iter]:
            s.on_changed(self.on_slider_change)

        ax_btn = plt.axes([0.02, 0.02, 0.12, 0.05])
        self.btn_save = Button(ax_btn, "Save NFT")
        self.btn_save.on_clicked(self.save_action)

    def on_slider_change(self, val):
        self.params.update({
            "step": self.s_step.val,
            "angle_amp": self.s_angle.val,
            "n_sides": int(self.s_poly.val),
            "N": int(self.s_iter.val)
        })
        self.update_plot()

    def update_plot(self):
        heat = self.engine.generate_heatmap(
            self.params["step"], 
            self.params["angle_amp"], 
            self.params["n_sides"], 
            self.params["N"]
        )
        
        self.ax.clear()
        self.ax.axis("off")
        
        R = self.params.get("R", 10)
        self.im = self.ax.imshow(
            heat,
            extent=(-R, R, -R, R),
            origin="lower",
            cmap=cm.inferno,
            norm=LogNorm(vmin=0.06, vmax=np.nanmax(heat))
        )
        self.fig.canvas.draw_idle()

    def save_action(self, event):
        elements = [self.s_step.ax, self.s_angle.ax, self.s_poly.ax, self.s_iter.ax, self.btn_save.ax]
        for el in elements: el.set_visible(False)
        self.fig.canvas.draw()

        path = self.engine.save_nft_data(self.fig, self.params)
        print(f"Başarıyla kaydedildi: {path}")

        for el in elements: el.set_visible(True)
        self.fig.canvas.draw_idle()

    def show(self):
        plt.show()

if __name__ == "__main__":
    app = MotorGUI()
    app.show()