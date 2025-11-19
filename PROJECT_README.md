# Socratic-Stoic LLM Training Data Generator

This project generates scaled training data for fine-tuning LLMs to exhibit Socratic and Stoic behaviors in their interactions with users. It uses Claude Opus via the Anthropic API to create variations of seed conversations while maintaining philosophical principles.

## Overview

The system takes carefully curated seed conversations that demonstrate Socratic questioning and Stoic wisdom, then generates multiple variations of each conversation. This scaled dataset can be used to fine-tune open-source LLMs to embody these behaviors.

### Key Features

- **Multiple Variation Types**: Generates 5 different types of variations for each seed
- **Comprehensive Logging**: Tracks all generation activities with detailed logs
- **Metrics & Coverage**: Analyzes generated conversations for Socratic techniques and Stoic principles
- **Scalable Architecture**: Processes multiple seeds in batch with rate limiting
- **Quality Tracking**: Monitors diversity and coverage scores

## Installation

### Prerequisites

- Python 3.8 or higher
- Anthropic API key

### Setup

1. Clone the repository:
```bash
cd socsto-training
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

## Project Structure

```
socsto-training/
├── src/
│   ├── main.py                    # Main orchestration script
│   ├── conversation_generator.py  # Core generation logic
│   └── metrics_tracker.py         # Metrics and analysis
├── data/
│   └── seed_conversations/        # Seed conversation JSON files
│       ├── seed_001_workplace_stress.json
│       ├── seed_002_relationship_conflict.json
│       └── seed_003_failure_resilience.json
├── config/
│   └── config.json                # Configuration file
├── output/                        # Generated variations (created at runtime)
├── logs/                          # Generation logs (created at runtime)
└── requirements.txt
```

## Usage

### Basic Usage

Generate variations from all seed conversations:

```bash
cd src
python main.py
```

### Command-Line Options

```bash
python main.py --help

Options:
  --config PATH              Path to config file (default: config/config.json)
  --seed-dir PATH           Directory with seed conversations
  --output-dir PATH         Directory for output files
  --variations-per-type N   Number of variations per type (default: 3)
  --max-seeds N            Process only first N seeds (for testing)
  --dry-run                Show what would be generated without API calls
```

### Examples

**Test with limited seeds:**
```bash
python main.py --max-seeds 2 --variations-per-type 2
```

**Dry run to preview:**
```bash
python main.py --dry-run
```

**Custom configuration:**
```bash
python main.py --config my_config.json --output-dir my_output
```

## Configuration

Edit `config/config.json` to customize generation:

```json
{
  "model": "claude-opus-4-20250514",
  "max_tokens": 4096,
  "temperature": 1.0,
  "rate_limit_delay": 1.0,
  "variations_per_type": 3,
  "log_dir": "logs",
  "output_dir": "output",
  "seed_dir": "data/seed_conversations"
}
```

### Configuration Parameters

- **model**: Claude model to use (recommend Opus for quality)
- **max_tokens**: Maximum tokens per generation
- **temperature**: Creativity level (0.0-1.0, higher = more creative)
- **rate_limit_delay**: Seconds to wait between API calls
- **variations_per_type**: How many variations to generate for each type
- **log_dir**: Where to save generation logs
- **output_dir**: Where to save generated conversations
- **seed_dir**: Where to load seed conversations from

## Seed Conversation Format

Seed conversations are JSON files with this structure:

```json
{
  "id": "seed_001",
  "metadata": {
    "topic": "workplace_stress",
    "difficulty": "intermediate",
    "principles": ["control_dichotomy", "perspective"],
    "created_by": "human_curator",
    "tags": ["stress", "work", "control"]
  },
  "conversation": [
    {
      "role": "user",
      "content": "User message here..."
    },
    {
      "role": "assistant",
      "content": "Assistant response here..."
    }
  ]
}
```

### Creating Seed Conversations

Good seed conversations should:

1. **Demonstrate Socratic Method**:
   - Ask clarifying questions
   - Challenge assumptions gently
   - Guide through questioning rather than telling
   - Use analogies and examples
   - Encourage critical thinking

2. **Embody Stoic Principles**:
   - Focus on control dichotomy (what's in our control vs. not)
   - Emphasize rational thinking over emotional reaction
   - Promote acceptance of what cannot be changed
   - Encourage perspective-taking
   - Build resilience through reframing

3. **Be Well-Structured**:
   - Have clear user problems/questions
   - Show progressive understanding
   - Reach meaningful insights
   - Be authentic and natural
   - Avoid being preachy or formulaic

## Variation Types

The system generates 5 types of variations:

1. **Paraphrase**: Same message, different wording and examples
2. **Extend**: Add 2-3 more exchanges that deepen the inquiry
3. **Different Scenario**: Same principles, completely different context
4. **Different Tone**: Same content, different emotional tone
5. **Different Complexity**: Adjust sophistication level up or down

Each variation type helps create diversity in the training data while maintaining philosophical principles.

## Output

### Generated Files

After generation, you'll find:

**Output Directory:**
- `variations_TIMESTAMP.jsonl` - All variations in JSONL format
- `variations_TIMESTAMP.json` - Same data in readable JSON format
- `metrics_report_TIMESTAMP.json` - Detailed metrics and analysis

**Logs Directory:**
- `generation_TIMESTAMP.log` - Detailed generation logs

### Metrics Report

The metrics report includes:

- **Summary Statistics**: Total variations, tokens used, averages
- **Coverage Score**: How many Socratic/Stoic patterns detected
- **Diversity Score**: How evenly distributed across variation types
- **Technique Breakdown**: Count of each Socratic technique found
- **Principle Breakdown**: Count of each Stoic principle found

Example output:
```
============================================================
METRICS REPORT
============================================================

Total Variations Generated: 45
Seeds Processed: 3
Total Tokens Used: 125,432
Avg Tokens/Variation: 2,787.38

Coverage Score: 87.5%
Diversity Score: 94.2%

Socratic Techniques Detected:
  - questions: 42
  - reflection: 38
  - assumption_challenge: 24
  ...

Stoic Principles Detected:
  - control_dichotomy: 18
  - perspective: 15
  - rationality: 12
  ...
```

## Fine-Tuning Workflow

1. **Create Seeds**: Manually craft 10-50 high-quality seed conversations
2. **Generate Variations**: Run this tool to create 100-500+ variations
3. **Review**: Manually review a sample of generated conversations
4. **Filter**: Remove any low-quality generations
5. **Format**: Convert to your LLM's fine-tuning format (e.g., JSONL for OpenAI)
6. **Fine-Tune**: Use the dataset to fine-tune your target LLM
7. **Evaluate**: Test the fine-tuned model on held-out conversations

## Monitoring & Quality Control

### Logs

All generation activity is logged to `logs/generation_TIMESTAMP.log`:
- API calls and responses
- Errors and retries
- Token usage
- Variation IDs and types

### Metrics Tracking

The `MetricsTracker` analyzes:
- **Pattern Detection**: Regex-based detection of Socratic/Stoic language
- **Coverage**: What percentage of techniques/principles are represented
- **Diversity**: How evenly distributed across variation types
- **Token Efficiency**: Average tokens per variation

## Best Practices

1. **Start Small**: Test with 2-3 seeds and `--max-seeds` flag first
2. **Review Output**: Always manually review a sample of generations
3. **Iterate on Seeds**: Improve seed quality based on variation results
4. **Monitor Costs**: Track token usage in metrics reports
5. **Use Dry Run**: Preview generation plan with `--dry-run`
6. **Version Control**: Keep seeds in git, tag successful generation runs
7. **Rate Limiting**: Respect API limits with `rate_limit_delay` config

## Troubleshooting

### API Key Issues
```
Error: ANTHROPIC_API_KEY environment variable not set
```
**Solution**: `export ANTHROPIC_API_KEY='your-key-here'`

### No Seed Conversations Found
```
Error: No seed conversations found!
```
**Solution**: Add JSON files to `data/seed_conversations/`

### JSON Parsing Errors
**Solution**: Check seed conversation JSON format, ensure valid JSON

### Rate Limiting
**Solution**: Increase `rate_limit_delay` in config.json

## Advanced Usage

### Custom Variation Prompts

Edit `conversation_generator.py` to customize variation prompts in the `_build_variation_prompt` method.

### Additional Metrics

Extend `metrics_tracker.py` to track custom patterns or principles specific to your use case.

### Batch Processing

For large-scale generation:
1. Split seeds into batches
2. Run multiple instances with different `--seed-dir` paths
3. Combine results afterward

## Contributing

When adding new seed conversations:
1. Follow the JSON format exactly
2. Include rich metadata
3. Demonstrate clear Socratic/Stoic principles
4. Test with `--max-seeds 1` first
5. Review generated variations for quality

## License

[Your License Here]

## Support

For issues or questions:
- Check the troubleshooting section
- Review logs in `logs/` directory
- Examine metrics reports for quality issues

## Acknowledgments

This project uses:
- Anthropic Claude API for generation
- Socratic method principles from classical philosophy
- Stoic philosophy from Marcus Aurelius, Epictetus, and Seneca
