# Garbage Classification – Kaggle training runs

This notebook is the Kaggle run log for my M.Sc. final project, **Garbage Classification Using Hybrid CNN Models**. It prepares the dataset and trains and compares several backbones on Kaggle's multi-GPU environment.

## What the notebook does

1. Copies the project code into `/kaggle/working` and checks the available GPUs.
2. Runs `prepare_data.py` to build a train/validation/test folder structure for 10 waste classes (12,259 images).
3. Trains and compares `custom_cnn`, `mobilenet_v2`, `resnet50` and `efficientnet_b0` with `train.py` (multi-GPU, `torch.compile`, resumable runs).
4. Reads each run's `metrics.json` and prints per-class precision, recall and F1 plus overall test accuracy.

## Final results (from the full project)

- Compared a fine-tuned ResNet50 baseline, an EfficientNet-B0 + ResNet50 attention-fusion model and a frozen-CNN + SVM pipeline, reaching ~96% test accuracy.
- Checked results with multi-seed runs, McNemar tests (Holm-corrected), ablations and a data-leakage check. Frozen features + SVM matched the hybrid model with ~6x faster training.
- Deployed as a Gradio dashboard with webcam input, Grad-CAM heatmaps and a low-confidence guard.

> The training code (`prepare_data.py`, `train.py`, `utils.py`) is in its own repository: [garbage-classifier](https://github.com/joevinnnyrozario/garbage-classifier).

## Stack

PyTorch, torchvision, ResNet50, EfficientNet-B0, MobileNetV2, Scikit-learn (SVM), Gradio
