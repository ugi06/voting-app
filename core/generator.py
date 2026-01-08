import numpy as np
import os
import json
from datetime import datetime
from config.settings import ENGINE_DEFAULTS, IMAGES_DIR, METADATA_DIR

class PatternEngine:
    def __init__(self):
        self.R = ENGINE_DEFAULTS["R"]

    def make_polygon(self, n_sides):
        angles = np.linspace(0, 2 * np.pi, n_sides, endpoint=False)
        return self.R * np.exp(1j * angles)

    def is_inside_polygon(self, x, y, polygon):
        cnt = 0
        for i in range(len(polygon)):
            x1, y1 = polygon[i].real, polygon[i].imag
            x2, y2 = polygon[(i + 1) % len(polygon)].real, polygon[(i + 1) % len(polygon)].imag
            if ((y1 > y) != (y2 > y)):
                xinters = (y - y1) * (x2 - x1) / (y2 - y1) + x1
                if x < xinters:
                    cnt += 1
        return cnt % 2 == 1

    def generate_heatmap(self, step, angle_amp, n_sides, N, grid=None):
        grid = grid or ENGINE_DEFAULTS["grid"]
        polygon = self.make_polygon(n_sides)

        xmin, xmax = -self.R, self.R
        ymin, ymax = -self.R, self.R

        heat = np.zeros((grid, grid))
        weight = np.zeros((grid, grid))
        turns = [0, angle_amp, -2 * angle_amp, angle_amp]

        z = 0 + 0j
        angle = 0.0
        ti = 0
        since_hit = 1

        for _ in range(int(N)):
            angle += turns[ti]
            ti = (ti + 1) % len(turns)
            z_new = z - step * np.exp(1j * angle)

            if not self.is_inside_polygon(z_new.real, z_new.imag, polygon):
                angle += np.pi * 1.3
                z_new = z + (step / 2) * np.exp(1j * angle)
                since_hit = 1
            else:
                since_hit += 1

            z = z_new
            ix = int((z.real - xmin) / (xmax - xmin) * grid)
            iy = int((z.imag - ymin) / (ymax - ymin) * grid)

            if 0 <= ix < grid and 0 <= iy < grid:
                d = abs(z) / self.R
                smooth_escape = since_hit + 1 - np.log(1 + d)
                heat[iy, ix] += smooth_escape
                weight[iy, ix] += 1

        heat = np.divide(heat, weight, out=np.zeros_like(heat), where=weight > 0)

        for i in range(grid):
            for j in range(grid):
                x = xmin + (j / grid) * (xmax - xmin)
                y = ymin + (i / grid) * (ymax - ymin)
                if not self.is_inside_polygon(x, y, polygon):
                    heat[i, j] = np.nan
        return heat

    def save_nft_data(self, fig, params):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        img_name = f"nft_{ts}.png"
        meta_name = f"nft_{ts}.json"
        
        img_path = os.path.join(IMAGES_DIR, img_name)
        meta_path = os.path.join(METADATA_DIR, meta_name)

        fig.savefig(img_path, dpi=300, facecolor="black")
        
        metadata = {
            **params,
            "engine": "polygon_reflection_walk_v2",
            "timestamp": ts,
            "filename": img_name
        }
        
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=4)
            
        return img_path