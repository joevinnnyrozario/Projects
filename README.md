# Projects

Smaller data analysis and Python projects from my B.Sc. Data Science and M.Sc. Big Data Analytics coursework.

| Project | What it shows | Stack |
|---|---|---|
| [Spotify Trend Analysis](spotify-trend-analysis/) | Cleaning, filtering and aggregating a 230k-row music dataset; IQR outlier removal per group; feature comparison across genres | Python, Pandas, NumPy, Seaborn, Scikit-learn |
| [Parking Lot Simulation](parking-simulation/) | Tested `ParkingLot` class, CLI, and a minute-by-minute simulation comparing round-robin vs first-free slot allocation | Python, NumPy, Pandas, Matplotlib, pytest |
| [Garbage Classification – training runs](garbage-classification/) | Kaggle multi-GPU training log comparing CNN backbones for my M.Sc. final project | PyTorch, ResNet50, EfficientNet, MobileNetV2 |

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

Datasets are not committed (see `.gitignore`). Each project folder says where to download its data.

## Contact

Joe Vinny Rozario · [LinkedIn](https://www.linkedin.com/in/joe-vinny-rozario-29b1b8282) · joevinnnyrozario@gmail.com
