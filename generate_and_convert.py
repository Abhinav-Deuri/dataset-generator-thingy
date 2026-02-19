"""
All-in-One Dataset Generator & CSV Converter
Generates JSON dataset and automatically converts to CSV in one command.

Usage:
    python generate_and_convert.py --num-courses 15 --students 600
    python generate_and_convert.py --num-courses 20 --students 1000 --seed 999
"""

import subprocess
import sys
import argparse
from pathlib import Path


def run_command(cmd: list, description: str) -> bool:
    """Run a command and report status"""
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}\n")
    
    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error: {description} failed")
        print(f"Command: {' '.join(cmd)}")
        return False
    except FileNotFoundError:
        print(f"\n❌ Error: Python script not found")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Generate JSON dataset and convert to CSV in one command"
    )
    parser.add_argument(
        "--num-courses",
        type=int,
        default=15,
        help="Number of courses (default: 15)"
    )
    parser.add_argument(
        "--students",
        type=int,
        default=600,
        help="Number of students (default: 600)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed (default: 42)"
    )
    parser.add_argument(
        "--json-dir",
        type=str,
        default="json_data",
        help="JSON output directory (default: json_data)"
    )
    parser.add_argument(
        "--csv-dir",
        type=str,
        default="csv_data",
        help="CSV output directory (default: csv_data)"
    )
    parser.add_argument(
        "--skip-csv",
        action="store_true",
        help="Skip CSV conversion (only generate JSON)"
    )
    
    args = parser.parse_args()
    
    print(f"\n{'='*70}")
    print("DATASET GENERATOR & CSV CONVERTER")
    print(f"{'='*70}")
    print(f"Courses:        {args.num_courses}")
    print(f"Students:       {args.students}")
    print(f"Seed:           {args.seed}")
    print(f"JSON output:    {args.json_dir}")
    print(f"CSV output:     {args.csv_dir}")
    print(f"{'='*70}\n")
    
    # Step 1: Generate JSON
    json_cmd = [
        sys.executable,
        "synthetic_data_as_json.py",
        "--num-courses", str(args.num_courses),
        "--students", str(args.students),
        "--seed", str(args.seed),
        "--output-dir", args.json_dir
    ]
    
    if not run_command(json_cmd, "STEP 1: Generating JSON Dataset"):
        print("\n❌ JSON generation failed. Exiting.")
        return 1
    
    print("\n✓ JSON generation complete!")
    
    # Step 2: Convert to CSV (optional)
    if not args.skip_csv:
        csv_cmd = [
            sys.executable,
            "json_to_csv_converter.py",
            "--input-dir", args.json_dir,
            "--output-dir", args.csv_dir
        ]
        
        if not run_command(csv_cmd, "STEP 2: Converting JSON to CSV"):
            print("\n❌ CSV conversion failed. Exiting.")
            return 1
        
        print("\n✓ CSV conversion complete!")
    
    # Summary
    print(f"\n{'='*70}")
    print("GENERATION COMPLETE!")
    print(f"{'='*70}")
    print(f"\n📁 JSON files:  {Path(args.json_dir).resolve()}")
    if not args.skip_csv:
        print(f"📁 CSV files:   {Path(args.csv_dir).resolve()}")
    print(f"\n✓ Ready to use!")
    print(f"{'='*70}\n")
    
    # Print next steps
    print("Next steps:")
    print(f"  1. Check JSON files:  ls -lh {args.json_dir}/")
    if not args.skip_csv:
        print(f"  2. Check CSV files:   ls -lh {args.csv_dir}/")
        print(f"  3. Analyze data:      head -5 {args.csv_dir}/master_dataset.csv")
    print(f"  4. Upload to Moodle:  python upload_data.py")
    print()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
