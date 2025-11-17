"""
Road-Cop Pipeline Test Script
"""
import sys
import argparse
from pathlib import Path

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from pipeline.main_pipeline import RoadCopPipeline


def test_pipeline_with_images(
    image_dir: str,
    output_dir: str,
    config_path: str = "config/model_config.yaml",
    save_visualization: bool = True
):
    """
    Test pipeline with image sequence

    Args:
        image_dir: Input image directory
        output_dir: Output directory
        config_path: Config file path
        save_visualization: Save visualization flag
    """
    print("\n" + "=" * 70)
    print("Road-Cop Pipeline Test")
    print("=" * 70)
    print(f"Input: {image_dir}")
    print(f"Output: {output_dir}")
    print("=" * 70)

    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Initialize pipeline
    pipeline = RoadCopPipeline(config_path=config_path)

    # Set output directory
    pipeline.output_generator.output_dir = output_dir

    # Process images
    print("\nProcessing images...\n")
    summary = pipeline.process_images(image_dir)

    # Print results
    print("\n" + "=" * 70)
    print("Processing Complete!")
    print("=" * 70)
    print(f"Total frames: {summary.get('total_frames', 0)}")
    print(f"Total violations: {summary.get('total_violations', 0)}")

    violations_by_type = summary.get('violations_by_type', {})
    if violations_by_type:
        print("\nViolations by type:")
        for vtype, count in violations_by_type.items():
            type_name = {
                1: "Type 1 - Solid line crossing",
                2: "Type 2 - Simultaneous lane change",
                3: "Type 3 - Lane straddling",
                4: "Type 4 - Double lane change",
                5: "Type 5 - Center line violation",
                6: "Type 6 - Stop line violation",
                7: "Type 7 - Tailgating"
            }.get(vtype, f"Type {vtype}")
            print(f"  {type_name}: {count} cases")

    print(f"\nOutputs saved to: {output_dir}")
    print("=" * 70)

    return summary


def main():
    parser = argparse.ArgumentParser(description="Road-Cop Pipeline Test")
    parser.add_argument(
        "--image-dir",
        type=str,
        default="test_data",
        help="Input image directory"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="test_outputs",
        help="Output directory"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/model_config.yaml",
        help="Config file path"
    )

    args = parser.parse_args()

    # Run test
    test_pipeline_with_images(
        image_dir=args.image_dir,
        output_dir=args.output_dir,
        config_path=args.config,
        save_visualization=True
    )


if __name__ == "__main__":
    main()
