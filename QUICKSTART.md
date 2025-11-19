# Quick Start Guide

Get started generating Socratic-Stoic training data in 5 minutes!

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Set API Key

```bash
export ANTHROPIC_API_KEY='your-anthropic-api-key'
```

Get your API key from: https://console.anthropic.com/

## 3. Test with Example Seeds

We've included 3 example seed conversations. Run a dry-run first:

```bash
cd src
python main.py --dry-run
```

This shows you what would be generated without making API calls.

## 4. Generate Your First Variations

Start small to test:

```bash
python main.py --max-seeds 1 --variations-per-type 2
```

This processes just 1 seed and creates 2 variations per type (10 total).

## 5. Review Results

Check the output:

```bash
# View the metrics report
cat ../output/metrics_report_*.json

# Browse generated conversations
cat ../output/variations_*.json

# Check logs
tail ../logs/generation_*.log
```

## 6. Scale Up

Once satisfied, generate the full dataset:

```bash
python main.py
```

This processes all seeds with default settings (3 variations per type).

## Example Output

After running, you'll see:

```
============================================================
METRICS REPORT
============================================================

Total Variations Generated: 15
Seeds Processed: 1
Total Tokens Used: 42,156
Avg Tokens/Variation: 2,810.40

Coverage Score: 75.0%
Diversity Score: 100.0%

Socratic Techniques Detected:
  - questions: 14
  - reflection: 12
  - how: 8
  - why: 6
  ...
```

## Next Steps

1. **Add Your Own Seeds**: Create JSON files in `data/seed_conversations/`
2. **Customize Config**: Edit `config/config.json` for your needs
3. **Review Quality**: Manually check a sample of variations
4. **Iterate**: Improve seeds based on variation quality
5. **Scale**: Generate hundreds of variations for fine-tuning

## Need Help?

- See `PROJECT_README.md` for full documentation
- Check `data/seed_conversations/` for example formats
- Review logs in `logs/` if issues occur

## Tips

- Always start with `--dry-run` when changing configuration
- Use `--max-seeds` to test with a subset of seeds
- Monitor token usage in metrics reports to estimate costs
- Keep your best seeds in version control
