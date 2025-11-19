#!/usr/bin/env python3
"""
Main orchestration script for generating Socratic-Stoic training data
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any

from conversation_generator import ConversationGenerator
from metrics_tracker import MetricsTracker


def load_config(config_path: Path) -> Dict[str, Any]:
    """
    Load configuration from JSON file

    Args:
        config_path: Path to configuration file

    Returns:
        Configuration dictionary
    """
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    else:
        # Return default configuration
        return {
            'model': 'claude-opus-4-20250514',
            'max_tokens': 4096,
            'temperature': 1.0,
            'rate_limit_delay': 1.0,
            'variations_per_type': 3,
            'log_dir': 'logs',
            'output_dir': 'output',
            'seed_dir': 'data/seed_conversations',
            'provider': 'anthropic',
            'vertex_project': '',
            'vertex_location': 'us-central1'
        }


def get_api_key() -> str:
    """
    Get Anthropic API key from environment variable

    Returns:
        API key string

    Raises:
        ValueError if API key not found
    """
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY environment variable not set. "
            "Please set it with: export ANTHROPIC_API_KEY='your-key-here'"
        )
    return api_key


def validate_vertex_config(config: Dict[str, Any]):
    """
    Validate Vertex AI configuration
    
    Args:
        config: Configuration dictionary
        
    Raises:
        ValueError if configuration is invalid
    """
    if not config.get('vertex_project'):
        # Try to get from environment
        project = os.getenv('GOOGLE_CLOUD_PROJECT')
        if project:
            config['vertex_project'] = project
        else:
            raise ValueError(
                "Vertex AI provider selected but vertex_project not set in config "
                "and GOOGLE_CLOUD_PROJECT not set in environment."
            )
            
    if not config.get('vertex_location'):
        config['vertex_location'] = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Generate Socratic-Stoic conversation training data using Claude API'
    )
    parser.add_argument(
        '--config',
        type=Path,
        default=Path('config/config.json'),
        help='Path to configuration file (default: config/config.json)'
    )
    parser.add_argument(
        '--seed-dir',
        type=Path,
        help='Directory containing seed conversation JSON files (overrides config)'
    )
    parser.add_argument(
        '--output-dir',
        type=Path,
        help='Directory to save generated variations (overrides config)'
    )
    parser.add_argument(
        '--variations-per-type',
        type=int,
        help='Number of variations to generate per variation type (overrides config)'
    )
    parser.add_argument(
        '--max-seeds',
        type=int,
        help='Maximum number of seed conversations to process (for testing)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Load seeds and show what would be generated without making API calls'
    )

    args = parser.parse_args()

    # Load configuration
    print("Loading configuration...")
    config = load_config(args.config)

    # Override config with command-line arguments
    if args.seed_dir:
        config['seed_dir'] = str(args.seed_dir)
    if args.output_dir:
        config['output_dir'] = str(args.output_dir)
    if args.variations_per_type:
        config['variations_per_type'] = args.variations_per_type

    # Display configuration
    print("\nConfiguration:")
    print(f"  Model: {config['model']}")
    print(f"  Temperature: {config['temperature']}")
    print(f"  Variations per type: {config['variations_per_type']}")
    print(f"  Seed directory: {config['seed_dir']}")
    print(f"  Output directory: {config['output_dir']}")
    print(f"  Output directory: {config['output_dir']}")
    print(f"  Log directory: {config['log_dir']}")
    print(f"  Provider: {config.get('provider', 'anthropic')}")
    if config.get('provider') == 'vertex':
        print(f"  Vertex Project: {config.get('vertex_project')}")
        print(f"  Vertex Location: {config.get('vertex_location')}")

    if args.dry_run:
        print("\n*** DRY RUN MODE - No API calls will be made ***\n")

    # Get API key or validate Vertex config
    try:
        if config.get('provider') == 'vertex':
            validate_vertex_config(config)
            print("\nVertex AI configuration validated")
            api_key = "vertex-ai-managed" # Placeholder, not used for Vertex
        else:
            api_key = get_api_key()
            print("\nAPI key loaded successfully")
    except ValueError as e:
        print(f"\nError: {e}")
        sys.exit(1)

    # Initialize generator and metrics tracker
    generator = ConversationGenerator(api_key, config)
    metrics_tracker = MetricsTracker(Path(config['output_dir']))

    # Load seed conversations
    seed_dir = Path(config['seed_dir'])
    if not seed_dir.exists():
        print(f"\nError: Seed directory not found: {seed_dir}")
        print("Please create the directory and add seed conversation JSON files.")
        sys.exit(1)

    print(f"\nLoading seed conversations from {seed_dir}...")
    seed_conversations = generator.load_seed_conversations(seed_dir)

    if not seed_conversations:
        print("Error: No seed conversations found!")
        print(f"Please add JSON files to {seed_dir}")
        sys.exit(1)

    print(f"Loaded {len(seed_conversations)} seed conversation(s)")

    # Apply max-seeds limit if specified
    if args.max_seeds:
        seed_conversations = seed_conversations[:args.max_seeds]
        print(f"Processing first {len(seed_conversations)} seeds (--max-seeds={args.max_seeds})")

    if args.dry_run:
        print("\nDry run - would generate:")
        from conversation_generator import VariationType
        num_types = len(VariationType)
        total_variations = len(seed_conversations) * num_types * config['variations_per_type']
        print(f"  {len(seed_conversations)} seeds × {num_types} variation types × "
              f"{config['variations_per_type']} variations each")
        print(f"  = {total_variations} total variations")
        print("\nExiting dry run.")
        sys.exit(0)

    # Generate variations for all seeds
    print("\n" + "="*60)
    print("STARTING GENERATION")
    print("="*60 + "\n")

    all_variations = []

    for i, seed in enumerate(seed_conversations, 1):
        print(f"\nProcessing seed {i}/{len(seed_conversations)}: {seed.get('id', 'unknown')}")
        print("-" * 40)

        variations = generator.generate_variations_for_seed(
            seed,
            variations_per_type=config['variations_per_type']
        )

        all_variations.extend(variations)
        print(f"Generated {len(variations)} variations for this seed")

        # Update metrics incrementally
        metrics_tracker.update_metrics(variations)

    # Save all variations
    print("\n" + "="*60)
    print("SAVING RESULTS")
    print("="*60 + "\n")

    output_dir = Path(config['output_dir'])
    generator.save_variations(all_variations, output_dir)

    # Generate and save metrics report
    print("\nGenerating metrics report...")
    metrics_tracker.save_report()

    print("\n" + "="*60)
    print("GENERATION COMPLETE")
    print("="*60)
    print(f"\nGenerated {len(all_variations)} total variations")
    print(f"Results saved to: {output_dir}")
    print(f"Logs saved to: {config['log_dir']}")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGeneration interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
