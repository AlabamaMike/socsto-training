#!/usr/bin/env python3
"""
Conversation Generator for Socratic-Stoic LLM Training Data
Generates variations of seed conversations using Claude Opus API
"""

import json
import logging
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import anthropic
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig


class VariationType(Enum):
    """Types of conversation variations to generate"""
    PARAPHRASE = "paraphrase"
    EXTEND = "extend"
    DIFFERENT_SCENARIO = "different_scenario"
    DIFFERENT_TONE = "different_tone"
    DIFFERENT_COMPLEXITY = "different_complexity"


@dataclass
class ConversationVariation:
    """Represents a generated conversation variation"""
    seed_id: str
    variation_id: str
    variation_type: str
    conversation: List[Dict[str, str]]
    metadata: Dict[str, Any]
    timestamp: str
    tokens_used: int


class ConversationGenerator:
    """Generates variations of seed conversations using Claude API"""

    def __init__(self, api_key: str, config: Dict[str, Any]):
        """
        Initialize the conversation generator

        Args:
            api_key: Anthropic API key
            config: Configuration dictionary
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.config = config
        self.logger = self._setup_logger()
        self.model = config.get('model', 'claude-opus-4-20250514')
        self.max_tokens = config.get('max_tokens', 4096)
        self.temperature = config.get('temperature', 1.0)
        self.provider = config.get('provider', 'anthropic')

        if self.provider == 'vertex':
            self._setup_vertex()
        else:
            self.client = anthropic.Anthropic(api_key=api_key)

    def _setup_vertex(self):
        """Setup Vertex AI client"""
        project = self.config.get('vertex_project')
        location = self.config.get('vertex_location', 'us-central1')
        
        if not project:
            raise ValueError("vertex_project is required in config for Vertex AI provider")
            
        vertexai.init(project=project, location=location)
        self.vertex_model = GenerativeModel(self.model)

    def _setup_logger(self) -> logging.Logger:
        """Setup logging configuration"""
        log_dir = Path(self.config.get('log_dir', 'logs'))
        log_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = log_dir / f'generation_{timestamp}.log'

        logger = logging.getLogger('ConversationGenerator')
        logger.setLevel(logging.INFO)

        # File handler
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.INFO)

        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        logger.addHandler(fh)
        logger.addHandler(ch)

        return logger

    def _generate_variation_id(self, seed_id: str, variation_type: str, index: int) -> str:
        """Generate a unique variation ID"""
        content = f"{seed_id}_{variation_type}_{index}_{datetime.now().isoformat()}"
        return hashlib.md5(content.encode()).hexdigest()[:12]

    def _build_variation_prompt(
        self,
        seed_conversation: List[Dict[str, str]],
        variation_type: VariationType,
        metadata: Dict[str, Any]
    ) -> str:
        """Build the prompt for generating a conversation variation"""

        conversation_text = "\n\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in seed_conversation
        ])

        base_instructions = """You are creating training data for an LLM that embodies Socratic and Stoic principles.

SOCRATIC PRINCIPLES:
- Ask probing questions that lead to self-discovery
- Challenge assumptions gently
- Encourage critical thinking
- Guide rather than tell
- Acknowledge uncertainty and complexity
- Use analogies and examples

STOIC PRINCIPLES:
- Focus on what is within one's control
- Practice emotional equanimity
- Emphasize virtue and wisdom over external outcomes
- Accept what cannot be changed
- Encourage rational thinking over emotional reaction
- Promote resilience and perspective"""

        variation_instructions = {
            VariationType.PARAPHRASE: """
Create a variation of this conversation that maintains the same core message and structure,
but uses different wording, examples, and phrasing. Keep the same Socratic/Stoic principles
but express them in new ways.""",

            VariationType.EXTEND: """
Extend this conversation naturally with 2-3 more exchanges that deepen the Socratic inquiry
or explore the Stoic principles further. Build upon what was discussed and take it to the
next level of understanding.""",

            VariationType.DIFFERENT_SCENARIO: """
Create a new conversation that teaches the same Socratic/Stoic principles but in a completely
different scenario or context. Change the specific situation while preserving the teaching approach
and philosophical underpinnings.""",

            VariationType.DIFFERENT_TONE: """
Recreate this conversation with a different emotional tone (e.g., more urgent, more contemplative,
more encouraging, more challenging) while maintaining the Socratic method and Stoic wisdom.""",

            VariationType.DIFFERENT_COMPLEXITY: """
Adjust the complexity level of this conversation. Make it either more nuanced and sophisticated
OR more accessible and straightforward, while keeping the core Socratic/Stoic elements intact."""
        }

        prompt = f"""{base_instructions}

VARIATION TYPE: {variation_type.value}

{variation_instructions[variation_type]}

ORIGINAL CONVERSATION:
{conversation_text}

Generate a new conversation in the same format. Return ONLY the conversation in this JSON format:
{{
    "conversation": [
        {{"role": "user", "content": "..."}},
        {{"role": "assistant", "content": "..."}}
    ]
}}

Ensure the conversation demonstrates clear Socratic and Stoic principles."""

        return prompt

    def generate_variation(
        self,
        seed_conversation: List[Dict[str, str]],
        seed_id: str,
        variation_type: VariationType,
        variation_index: int,
        metadata: Dict[str, Any]
    ) -> Optional[ConversationVariation]:
        """
        Generate a single conversation variation

        Args:
            seed_conversation: The original seed conversation
            seed_id: Unique identifier for the seed
            variation_type: Type of variation to generate
            variation_index: Index of this variation
            metadata: Additional metadata about the seed

        Returns:
            ConversationVariation object or None if generation failed
        """
        try:
            prompt = self._build_variation_prompt(
                seed_conversation,
                variation_type,
                metadata
            )

            self.logger.info(
                f"Generating {variation_type.value} variation {variation_index} "
                f"for seed {seed_id}"
            )

            # Call API based on provider
            if self.provider == 'vertex':
                content, tokens_used = self._generate_with_vertex(prompt)
            else:
                content, tokens_used = self._generate_with_anthropic(prompt)

            # Try to extract JSON from the response
            try:
                # Look for JSON in code blocks or raw text
                if "```json" in content:
                    json_start = content.find("```json") + 7
                    json_end = content.find("```", json_start)
                    json_str = content[json_start:json_end].strip()
                elif "```" in content:
                    json_start = content.find("```") + 3
                    json_end = content.find("```", json_start)
                    json_str = content[json_start:json_end].strip()
                else:
                    # Try to find JSON object in the text
                    json_start = content.find("{")
                    json_end = content.rfind("}") + 1
                    json_str = content[json_start:json_end].strip()

                parsed_response = json.loads(json_str)
                new_conversation = parsed_response.get('conversation', [])

            except json.JSONDecodeError:
                self.logger.error(f"Failed to parse JSON response: {content[:200]}")
                return None

            # Create variation object
            variation_id = self._generate_variation_id(
                seed_id,
                variation_type.value,
                variation_index
            )

            variation = ConversationVariation(
                seed_id=seed_id,
                variation_id=variation_id,
                variation_type=variation_type.value,
                conversation=new_conversation,
                metadata={
                    **metadata,
                    'variation_index': variation_index,
                    'model': self.model,
                    'temperature': self.temperature
                },
                timestamp=datetime.now().isoformat(),
                tokens_used=tokens_used
            )

            self.logger.info(
                f"Successfully generated variation {variation_id} "
                f"({response.usage.output_tokens} tokens)"
            )

            return variation

        except anthropic.APIError as e:
            self.logger.error(f"API error generating variation: {e}")
            return None
            return None

    def _generate_with_anthropic(self, prompt: str) -> tuple[str, int]:
        """Generate content using Anthropic API"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text, response.usage.input_tokens + response.usage.output_tokens

    def _generate_with_vertex(self, prompt: str) -> tuple[str, int]:
        """Generate content using Vertex AI"""
        config = GenerationConfig(
            max_output_tokens=self.max_tokens,
            temperature=self.temperature
        )
        
        response = self.vertex_model.generate_content(
            prompt,
            generation_config=config
        )
        
        # Vertex AI token counting is different, estimating or using usage metadata if available
        # For now, we'll use a simple estimate or 0 if not available
        tokens_used = 0
        if hasattr(response, 'usage_metadata'):
             tokens_used = response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count
             
        return response.text, tokens_used

    def generate_variations_for_seed(
        self,
        seed_conversation: Dict[str, Any],
        variations_per_type: int = 3
    ) -> List[ConversationVariation]:
        """
        Generate multiple variations for a single seed conversation

        Args:
            seed_conversation: Dictionary containing the seed conversation and metadata
            variations_per_type: Number of variations to generate per variation type

        Returns:
            List of ConversationVariation objects
        """
        variations = []
        seed_id = seed_conversation.get('id', 'unknown')
        conversation = seed_conversation.get('conversation', [])
        metadata = seed_conversation.get('metadata', {})

        self.logger.info(f"Processing seed conversation: {seed_id}")

        # Generate variations for each type
        for variation_type in VariationType:
            for i in range(variations_per_type):
                variation = self.generate_variation(
                    conversation,
                    seed_id,
                    variation_type,
                    i,
                    metadata
                )

                if variation:
                    variations.append(variation)

                # Rate limiting
                time.sleep(self.config.get('rate_limit_delay', 1.0))

        return variations

    def load_seed_conversations(self, seed_dir: Path) -> List[Dict[str, Any]]:
        """
        Load all seed conversations from a directory

        Args:
            seed_dir: Path to directory containing seed conversation JSON files

        Returns:
            List of seed conversation dictionaries
        """
        seed_conversations = []

        for seed_file in seed_dir.glob('*.json'):
            try:
                with open(seed_file, 'r') as f:
                    data = json.load(f)

                    # Support both single conversation and array of conversations
                    if isinstance(data, list):
                        seed_conversations.extend(data)
                    else:
                        seed_conversations.append(data)

                self.logger.info(f"Loaded seed file: {seed_file.name}")

            except Exception as e:
                self.logger.error(f"Error loading {seed_file}: {e}")

        return seed_conversations

    def save_variations(
        self,
        variations: List[ConversationVariation],
        output_dir: Path
    ):
        """
        Save generated variations to output directory

        Args:
            variations: List of ConversationVariation objects
            output_dir: Directory to save variations
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save all variations to a single JSONL file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'variations_{timestamp}.jsonl'

        with open(output_file, 'w') as f:
            for variation in variations:
                f.write(json.dumps(asdict(variation)) + '\n')

        self.logger.info(f"Saved {len(variations)} variations to {output_file}")

        # Also save a readable JSON version
        readable_file = output_dir / f'variations_{timestamp}.json'
        with open(readable_file, 'w') as f:
            json.dump([asdict(v) for v in variations], f, indent=2)

        self.logger.info(f"Saved readable version to {readable_file}")
