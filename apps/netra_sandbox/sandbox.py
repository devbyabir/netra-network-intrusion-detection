"""Local NETRA demonstration using the recorded M5 model and synthetic inputs."""
import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

KEY = "core__primary__binary__friday_calibrated__random_forest__primary__seed42"
MODEL_HASH = "5f71c2e6e9f38ba0ef9ee603faf50234eedb79cec87f194fcab4706f787bfb37"
THRESHOLD_HASH = "1356b26f18cd403590af6adf15cf2de46a2b44dba8be9ff72ec8f212556bc923"
SAMPLES = {
    "Small UDP exchange": (17, 500_000, 4, 3, 120),
    "Sustained UDP exchange": (17, 2_000_000, 200, 120, 600),
    "Short TCP observation": (6, 20_000, 2, 1, 60),
}


def verified_bytes(path, expected):
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    return payload


class Sandbox:
    def __init__(self, root, *, model_dir=None):
        model_dir, threshold_dir = (
            (root / "models/m5", root / "results/m5_v2/thresholds")
            if model_dir is None else (model_dir, model_dir)
        )
        data = verified_bytes(model_dir / f"{KEY}.joblib", MODEL_HASH)
        thresholds = verified_bytes(threshold_dir / f"{KEY}.json", THRESHOLD_HASH)
        self.threshold = json.loads(thresholds)["fpr_0.01"]["threshold"]
        import joblib
        from nids.data.features import get_feature_columns

        self.model = joblib.load(io.BytesIO(data))
        self.columns = get_feature_columns("primary")
        if len(self.columns) != 77 or list(self.model.named_steps["select"].columns) != self.columns:
            raise ValueError("The verified model does not match the expected feature schema.")

    def analyze(self, sample):
        import pandas as pd
        from nids.models.scoring import deterministic_scores

        protocol, duration, forward, backward, size = sample
        seconds = duration / 1_000_000
        row = dict.fromkeys(self.columns, 0)
        row.update({
            "Protocol": protocol,
            "Flow Duration": duration,
            "Total Fwd Packet": forward,
            "Total Bwd packets": backward,
            "Total Length of Fwd Packet": forward * size,
            "Total Length of Bwd Packet": backward * size,
            "Flow Bytes/s": (forward + backward) * size / seconds,
            "Flow Packets/s": (forward + backward) / seconds,
            "Fwd Packets/s": forward / seconds,
            "Bwd Packets/s": backward / seconds,
            "Down/Up Ratio": backward / forward,
            "Subflow Fwd Packets": forward,
            "Subflow Bwd Packets": backward,
            "Subflow Fwd Bytes": forward * size,
            "Subflow Bwd Bytes": backward * size,
        })
        for direction in ("Fwd ", "Bwd ", ""):
            for statistic in ("Min", "Max", "Mean"):
                row[f"{direction}Packet Length {statistic}"] = size
        frame = pd.DataFrame([row], columns=self.columns)
        score = float(deterministic_scores(self.model, frame)[0])
        return score, score > self.threshold


def build_window(window, sandbox):
    from tkinter import ttk

    window.title("NETRA | Model Sandbox")
    window.minsize(650, 340)
    panel = ttk.Frame(window, padding=24)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="NETRA | Model Sandbox", font=("Segoe UI", 22)).pack(anchor="w")
    ttk.Label(panel, text="SYNTHETIC DEMO · NOT DETECTION EVIDENCE").pack(anchor="w", pady=(0, 18))
    ttk.Label(panel, text="Select a synthetic flow").pack(anchor="w")
    choice = ttk.Combobox(panel, values=tuple(SAMPLES), state="readonly", width=34)
    choice.current(0)
    choice.pack(anchor="w")
    details = ttk.Label(panel)
    details.pack(anchor="w", pady=10)
    result = ttk.Label(panel, font=("Segoe UI", 13))
    def show_input(_event=None):
        protocol, duration, forward, backward, size = SAMPLES[choice.get()]
        details.config(text=f"Protocol {protocol} | {duration:,} µs | {forward} forward, "
                            f"{backward} backward packets | {size} bytes per packet")
        result.config(text="Select Analyze Flow to score this example.")
    def analyze():
        try:
            score, flagged = sandbox.analyze(SAMPLES[choice.get()])
        except (RuntimeError, ValueError) as error:
            result.config(text=f"Analysis failed: {error}")
            return
        status = "Flagged" if flagged else "Not flagged"
        result.config(text=f"{status} | score {score:.8f} | threshold {sandbox.threshold:.8f}")
    button = ttk.Button(panel, text="Analyze Flow", command=analyze)
    button.pack(anchor="w", pady=(0, 12))
    result.pack(anchor="w")
    choice.bind("<<ComboboxSelected>>", show_input)
    show_input()
    return choice, button, result


def main():
    import tkinter as tk

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_root", type=Path, help="Original local NETRA project directory")
    args = parser.parse_args()
    try:
        sandbox = Sandbox(args.artifact_root)
    except FileNotFoundError as error:
        parser.exit(1, f'Sandbox artifact missing: {Path(error.filename).name}. '
                    'Provide the verified model and threshold files.\n')
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f'Sandbox could not start: {error}\n')
    window = tk.Tk()
    build_window(window, sandbox)
    window.mainloop()


if __name__ == "__main__":
    main()
