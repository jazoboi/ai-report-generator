"""
AI content drafting engine.

Uses GPT-4o to generate section content for reports based
on templates, parameters, and organizational context.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from openai import OpenAI

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional report writer for a Canadian government department.
Write formal, clear, and concise content suitable for official reports.
Use Government of Canada style guide conventions.
Do not include placeholder text — generate substantive content based on the parameters provided."""


@dataclass
class DraftedSection:
    """AI-generated section content."""
    title: str
    content: str
    word_count: int
    tokens_used: int


class AIDrafter:
    """Generates report section content using GPT-4o.

    Parameters
    ----------
    client : OpenAI
        Configured OpenAI client.
    model : str
        Model deployment name (default: gpt-4o).
    """

    def __init__(self, client: OpenAI, model: str = "gpt-4o") -> None:
        self._client = client
        self._model = model

    def draft_section(
        self,
        section_title: str,
        context: str,
        max_words: int = 500,
    ) -> DraftedSection:
        """Generate content for a report section.

        Parameters
        ----------
        section_title : str
            Section heading.
        context : str
            Parameters and context for content generation.
        max_words : int
            Target word count.

        Returns
        -------
        DraftedSection
            Generated section with metadata.
        """
        prompt = (
            f"Write the \"{section_title}\" section for an official report.\n\n"
            f"Context: {context}\n\n"
            f"Target length: ~{max_words} words. Be specific and data-driven."
        )

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=max_words * 2,
        )

        content = response.choices[0].message.content.strip()

        return DraftedSection(
            title=section_title,
            content=content,
            word_count=len(content.split()),
            tokens_used=response.usage.total_tokens,
        )

    def draft_report(
        self,
        sections: list[str],
        context: str,
        max_words_per_section: int = 500,
    ) -> dict[str, str]:
        """Generate content for all report sections.

        Returns a dict of section_title → content.
        """
        result = {}
        for section in sections:
            drafted = self.draft_section(section, context, max_words_per_section)
            result[drafted.title] = drafted.content
            logger.info("Drafted: %s (%d words)", section, drafted.word_count)
        return result
