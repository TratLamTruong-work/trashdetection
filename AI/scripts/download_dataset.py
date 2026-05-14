"""
Download trash detection dataset from Roboflow Universe.
Dataset: Garbage Classification 3 - 10,464 images, 7 classes
Classes: BIODEGRADABLE, CARDBOARD, CLOTH, GLASS, METAL, PAPER, PLASTIC
"""

import os
import sys
import argparse


def download_with_roboflow(api_key, output_dir):
    """Download dataset using Roboflow API."""
    try:
        from roboflow import Roboflow
    except ImportError:
        print("Installing roboflow package...")
        os.system(f"{sys.executable} -m pip install roboflow")
        from roboflow import Roboflow

    rf = Roboflow(api_key=api_key)
    project = rf.workspace("material-identification").project("garbage-classification-3")
    version = project.version(2)
    dataset = version.download("yolov8", location=output_dir)
    print(f"\nDataset downloaded to: {output_dir}")
    return dataset


def download_with_login(output_dir):
    """Download dataset using Roboflow browser login (no API key needed)."""
    try:
        import roboflow
    except ImportError:
        print("Installing roboflow package...")
        os.system(f"{sys.executable} -m pip install roboflow")
        import roboflow

    roboflow.login()
    roboflow.download_dataset(
        dataset_url="https://universe.roboflow.com/material-identification/garbage-classification-3/dataset/2",
        model_format="yolov8",
        location=output_dir,
    )
    print(f"\nDataset downloaded to: {output_dir}")


def setup_data_yaml(dataset_dir):
    """Create data.yaml pointing to the downloaded dataset."""
    data_yaml_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data.yaml")

    # Use absolute path for the dataset
    abs_dataset_dir = os.path.abspath(dataset_dir)

    content = f"""path: {abs_dataset_dir}
train: train/images
val: valid/images
test: test/images

nc: 7
names:
  0: BIODEGRADABLE
  1: CARDBOARD
  2: CLOTH
  3: GLASS
  4: METAL
  5: PAPER
  6: PLASTIC
"""
    with open(data_yaml_path, "w") as f:
        f.write(content)
    print(f"Updated data.yaml at: {data_yaml_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download trash detection dataset from Roboflow")
    parser.add_argument("--api-key", type=str, default=None,
                        help="Roboflow API key. If not provided, will open browser login.")
    parser.add_argument("--output", type=str, default=None,
                        help="Output directory for dataset")
    args = parser.parse_args()

    # Default output directory
    if args.output is None:
        ai_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(ai_dir, "data", "Garbage-Classification-3-2")
    else:
        output_dir = args.output

    os.makedirs(output_dir, exist_ok=True)

    print("=" * 60)
    print("Trash Detection Dataset Downloader")
    print("Dataset: Garbage Classification 3 (10,464 images)")
    print("Classes: BIODEGRADABLE, CARDBOARD, CLOTH, GLASS, METAL, PAPER, PLASTIC")
    print("=" * 60)

    if args.api_key:
        download_with_roboflow(args.api_key, output_dir)
    else:
        # Try environment variable
        env_key = os.environ.get("ROBOFLOW_API_KEY")
        if env_key:
            download_with_roboflow(env_key, output_dir)
        else:
            print("\nNo API key provided. Opening browser login...")
            print("(To skip browser login, use --api-key YOUR_KEY)")
            print("Get your API key at: https://app.roboflow.com -> Settings -> API Keys\n")
            download_with_login(output_dir)

    # Update data.yaml
    setup_data_yaml(output_dir)

    print("\n" + "=" * 60)
    print("Done! Next steps:")
    print("  1. cd AI/scripts")
    print("  2. python train.py")
    print("=" * 60)
