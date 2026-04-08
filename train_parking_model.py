"""
Train a custom YOLO model to detect empty and occupied parking spots.

Dataset: PKLot (CC BY 4.0) — 12,000+ images of parking lots
Classes: 0 = space-empty, 1 = space-occupied

Usage:
  1. Download the PKLot dataset in YOLO format from:
     https://public.roboflow.com/object-detection/pklot
     (Export as "YOLOv8" format, download the zip)

  2. Extract to: ./datasets/pklot/
     Structure should be:
       datasets/pklot/
         train/
           images/
           labels/
         valid/
           images/
           labels/
         data.yaml

  3. Run this script:
     python3 train_parking_model.py

  4. The trained model will be saved to:
     runs/detect/parking_model/weights/best.pt

  5. Copy best.pt to the sightline folder:
     cp runs/detect/parking_model/weights/best.pt ./parking_spot.pt
"""

from ultralytics import YOLO


def train():
    # Start from the YOLO11 nano model (fastest, good for real-time)
    model = YOLO("yolo11n.pt")

    # Train on the parking dataset
    results = model.train(
        data="datasets/pklot/data.yaml",
        epochs=50,
        imgsz=640,
        batch=16,
        name="parking_model",
        patience=10,
        save=True,
        plots=True,
    )

    print("\nTraining complete!")
    print("Best model saved to: runs/detect/parking_model/weights/best.pt")
    print("\nTo use in Sightline, copy the model:")
    print("  cp runs/detect/parking_model/weights/best.pt ./parking_spot.pt")

    return results


if __name__ == "__main__":
    train()
