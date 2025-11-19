#!/usr/bin/env python3
"""
Metrics Tracker for Conversation Generation
Tracks coverage, diversity, and quality metrics for generated training data
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Set
from collections import defaultdict, Counter
from datetime import datetime
import re


class MetricsTracker:
    """Tracks and analyzes metrics for generated conversation variations"""

    def __init__(self, output_dir: Path):
        """
        Initialize metrics tracker

        Args:
            output_dir: Directory to save metrics reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.metrics = {
            'total_variations': 0,
            'variations_by_type': defaultdict(int),
            'variations_by_seed': defaultdict(int),
            'total_tokens': 0,
            'total_exchanges': 0,
            'avg_tokens_per_variation': 0,
            'avg_exchanges_per_conversation': 0,
            'socratic_techniques': defaultdict(int),
            'stoic_principles': defaultdict(int),
            'generation_timestamp': datetime.now().isoformat()
        }

    def analyze_conversation(self, conversation: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Analyze a single conversation for key features

        Args:
            conversation: List of message dictionaries

        Returns:
            Dictionary of conversation features
        """
        features = {
            'num_exchanges': len([msg for msg in conversation if msg['role'] == 'user']),
            'total_length': sum(len(msg['content']) for msg in conversation),
            'socratic_indicators': [],
            'stoic_indicators': []
        }

        # Combine all assistant responses
        assistant_text = ' '.join([
            msg['content'] for msg in conversation
            if msg['role'] == 'assistant'
        ]).lower()

        # Check for Socratic techniques
        socratic_patterns = {
            'questions': r'\?',
            'what_if': r'what if|suppose|imagine|consider',
            'why': r'why do you|why would|why might',
            'how': r'how do you|how would|how might',
            'clarification': r'what do you mean|can you explain|help me understand',
            'assumption_challenge': r'assume|assuming|assumption|presuppose',
            'analogy': r'like|similar to|analogous|compare|for example',
            'reflection': r'reflect|consider|think about|examine'
        }

        for technique, pattern in socratic_patterns.items():
            if re.search(pattern, assistant_text):
                features['socratic_indicators'].append(technique)
                self.metrics['socratic_techniques'][technique] += 1

        # Check for Stoic principles
        stoic_patterns = {
            'control_dichotomy': r'control|within your power|up to you|cannot control',
            'virtue': r'virtue|wisdom|courage|justice|temperance',
            'acceptance': r'accept|acceptance|embrace|endure',
            'perspective': r'perspective|view|see differently|reframe',
            'rationality': r'rational|reason|logic|think clearly',
            'resilience': r'resilient|strength|overcome|persevere',
            'impermanence': r'change|temporary|pass|impermanent',
            'focus_present': r'present moment|here and now|current'
        }

        for principle, pattern in stoic_patterns.items():
            if re.search(pattern, assistant_text):
                features['stoic_indicators'].append(principle)
                self.metrics['stoic_principles'][principle] += 1

        return features

    def update_metrics(self, variations: List[Any]):
        """
        Update metrics based on generated variations

        Args:
            variations: List of ConversationVariation objects
        """
        for variation in variations:
            self.metrics['total_variations'] += 1
            self.metrics['variations_by_type'][variation.variation_type] += 1
            self.metrics['variations_by_seed'][variation.seed_id] += 1
            self.metrics['total_tokens'] += variation.tokens_used

            # Analyze conversation
            features = self.analyze_conversation(variation.conversation)
            self.metrics['total_exchanges'] += features['num_exchanges']

        # Calculate averages
        if self.metrics['total_variations'] > 0:
            self.metrics['avg_tokens_per_variation'] = (
                self.metrics['total_tokens'] / self.metrics['total_variations']
            )
            self.metrics['avg_exchanges_per_conversation'] = (
                self.metrics['total_exchanges'] / self.metrics['total_variations']
            )

    def calculate_coverage_score(self) -> float:
        """
        Calculate a coverage score based on diversity of techniques and principles

        Returns:
            Coverage score from 0 to 100
        """
        # Count unique Socratic techniques
        socratic_coverage = len(self.metrics['socratic_techniques'])
        socratic_max = 8  # Number of patterns we're looking for

        # Count unique Stoic principles
        stoic_coverage = len(self.metrics['stoic_principles'])
        stoic_max = 8  # Number of patterns we're looking for

        # Calculate overall coverage
        coverage = ((socratic_coverage / socratic_max) + (stoic_coverage / stoic_max)) / 2
        return round(coverage * 100, 2)

    def calculate_diversity_score(self) -> float:
        """
        Calculate diversity score based on distribution of variation types

        Returns:
            Diversity score from 0 to 100
        """
        if not self.metrics['variations_by_type']:
            return 0.0

        # Calculate entropy of variation type distribution
        total = self.metrics['total_variations']
        probabilities = [count / total for count in self.metrics['variations_by_type'].values()]

        # Normalized entropy (0 to 1)
        import math
        if len(probabilities) <= 1:
            return 0.0

        max_entropy = math.log(len(probabilities))
        entropy = -sum(p * math.log(p) for p in probabilities if p > 0)
        diversity = (entropy / max_entropy) if max_entropy > 0 else 0

        return round(diversity * 100, 2)

    def generate_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive metrics report

        Returns:
            Dictionary containing all metrics and analysis
        """
        report = {
            'summary': {
                'total_variations': self.metrics['total_variations'],
                'total_seeds_processed': len(self.metrics['variations_by_seed']),
                'total_tokens_used': self.metrics['total_tokens'],
                'avg_tokens_per_variation': round(self.metrics['avg_tokens_per_variation'], 2),
                'avg_exchanges_per_conversation': round(self.metrics['avg_exchanges_per_conversation'], 2)
            },
            'coverage': {
                'coverage_score': self.calculate_coverage_score(),
                'socratic_techniques_found': dict(self.metrics['socratic_techniques']),
                'stoic_principles_found': dict(self.metrics['stoic_principles'])
            },
            'diversity': {
                'diversity_score': self.calculate_diversity_score(),
                'variations_by_type': dict(self.metrics['variations_by_type']),
                'variations_by_seed': dict(self.metrics['variations_by_seed'])
            },
            'timestamp': self.metrics['generation_timestamp']
        }

        return report

    def save_report(self, filename: str = None):
        """
        Save metrics report to file

        Args:
            filename: Optional custom filename
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'metrics_report_{timestamp}.json'

        report = self.generate_report()
        output_file = self.output_dir / filename

        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n{'='*60}")
        print("METRICS REPORT")
        print(f"{'='*60}")
        print(f"\nTotal Variations Generated: {report['summary']['total_variations']}")
        print(f"Seeds Processed: {report['summary']['total_seeds_processed']}")
        print(f"Total Tokens Used: {report['summary']['total_tokens_used']:,}")
        print(f"Avg Tokens/Variation: {report['summary']['avg_tokens_per_variation']:.2f}")
        print(f"\nCoverage Score: {report['coverage']['coverage_score']}%")
        print(f"Diversity Score: {report['diversity']['diversity_score']}%")
        print(f"\nSocratic Techniques Detected:")
        for technique, count in sorted(
            report['coverage']['socratic_techniques_found'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  - {technique}: {count}")
        print(f"\nStoic Principles Detected:")
        for principle, count in sorted(
            report['coverage']['stoic_principles_found'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  - {principle}: {count}")
        print(f"\nVariations by Type:")
        for vtype, count in sorted(
            report['diversity']['variations_by_type'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  - {vtype}: {count}")
        print(f"\n{'='*60}")
        print(f"Full report saved to: {output_file}")
        print(f"{'='*60}\n")

        return output_file
