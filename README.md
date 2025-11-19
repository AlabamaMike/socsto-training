# Socratic-Stoic LLM Training Data Generator

Generate scaled training data for fine-tuning LLMs to exhibit Socratic and Stoic behaviors.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key
export ANTHROPIC_API_KEY='your-key-here'

# Run a test generation
cd src
python main.py --max-seeds 1 --variations-per-type 2
```

See [QUICKSTART.md](QUICKSTART.md) for detailed quick start guide.

## What This Does

This tool takes carefully crafted seed conversations that demonstrate Socratic questioning and Stoic wisdom, then uses Claude Opus to generate multiple variations. Each seed produces 5 types of variations:

- **Paraphrase**: Same message, different wording
- **Extend**: Additional exchanges that deepen the inquiry
- **Different Scenario**: Same principles, new context
- **Different Tone**: Different emotional tone
- **Different Complexity**: Adjusted sophistication level

The result is a scaled dataset suitable for fine-tuning open-source LLMs.

## Features

- 🤖 **Claude Opus Integration**: High-quality generation via Anthropic API
- 📊 **Metrics Tracking**: Coverage and diversity analysis
- 📝 **Comprehensive Logging**: Full audit trail of generation
- 🎯 **Quality Detection**: Automatic detection of Socratic/Stoic patterns
- ⚙️ **Configurable**: Customize models, temperature, variation counts
- 🚀 **Scalable**: Batch processing with rate limiting

## Documentation

- **[PROJECT_README.md](PROJECT_README.md)** - Full documentation
- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[Example Seeds](data/seed_conversations/)** - Sample conversations

## Project Structure

```
├── src/                           # Source code
│   ├── main.py                   # Main script
│   ├── conversation_generator.py # Generation logic
│   └── metrics_tracker.py        # Metrics & analysis
├── data/seed_conversations/      # Seed conversations
├── config/config.json            # Configuration
├── output/                       # Generated variations
└── logs/                         # Generation logs
```

## Requirements

- Python 3.8+
- Anthropic API key

## Example Usage

```bash
# Dry run to preview
python main.py --dry-run

# Generate from 1 seed with 2 variations per type
python main.py --max-seeds 1 --variations-per-type 2

# Full generation with all seeds
python main.py

# Custom configuration
python main.py --config custom.json --output-dir my_output
```

## Output

Each run generates:

- **variations_TIMESTAMP.jsonl** - All variations in JSONL format
- **variations_TIMESTAMP.json** - Readable JSON format
- **metrics_report_TIMESTAMP.json** - Analysis and metrics
- **generation_TIMESTAMP.log** - Detailed logs

## Metrics Tracked

- Total variations and tokens used
- Coverage score (Socratic/Stoic pattern detection)
- Diversity score (distribution across variation types)
- Technique breakdown (questions, analogies, reflections, etc.)
- Principle breakdown (control, virtue, acceptance, etc.)

## Contributing

See [PROJECT_README.md](PROJECT_README.md) for details on creating seed conversations and extending the system.

## License

[Your License Here]
