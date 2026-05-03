"""
Core report assembly engine.

Combines templates, AI-drafted content, and dynamic data
into formatted DOCX/PDF reports.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


@dataclass
class ReportConfig:
    """Configuration for a report generation request."""
    title: str
    template_id: str
    department: str
    author: str
    date: date = field(default_factory=date.today)
    parameters: dict = field(default_factory=dict)
    sections: list[str] = field(default_factory=list)
    language: str = "en"  # "en" or "fr" for bilingual reports


@dataclass
class GeneratedReport:
    """Result of report generation."""
    filepath: Path
    title: str
    page_count: int
    word_count: int
    quality_score: float
    generation_time_seconds: float


class ReportBuilder:
    """Assembles reports from templates and AI-generated content.

    Parameters
    ----------
    template_dir : str
        Directory containing DOCX templates.
    output_dir : str
        Directory for generated reports.
    """

    def __init__(
        self,
        template_dir: str = "templates/",
        output_dir: str = "output/",
    ) -> None:
        self._template_dir = Path(template_dir)
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        config: ReportConfig,
        section_content: dict[str, str],
    ) -> GeneratedReport:
        """Generate a complete report.

        Parameters
        ----------
        config : ReportConfig
            Report metadata and parameters.
        section_content : dict[str, str]
            Section title → AI-generated content mapping.

        Returns
        -------
        GeneratedReport
            Generated report with metadata.
        """
        import time
        start = time.perf_counter()

        doc = self._load_template(config.template_id)
        self._add_cover(doc, config)
        self._add_table_of_contents(doc)

        word_count = 0
        for title, content in section_content.items():
            doc.add_heading(title, level=1)
            for para in content.split("\n"):
                if para.strip():
                    doc.add_paragraph(para.strip())
                    word_count += len(para.split())

        self._add_footer(doc, config)

        filename = f"{config.title.replace(' ', '_')}_{config.date}.docx"
        filepath = self._output_dir / filename
        doc.save(str(filepath))

        elapsed = time.perf_counter() - start

        report = GeneratedReport(
            filepath=filepath,
            title=config.title,
            page_count=self._estimate_pages(word_count),
            word_count=word_count,
            quality_score=0.0,  # Set by quality scorer
            generation_time_seconds=round(elapsed, 2),
        )

        logger.info(
            "Generated report: %s (%d words, %.1fs)",
            filename, word_count, elapsed,
        )
        return report

    def _load_template(self, template_id: str) -> Document:
        """Load a DOCX template or create a blank document."""
        template_path = self._template_dir / f"{template_id}.docx"
        if template_path.exists():
            return Document(str(template_path))
        return Document()

    def _add_cover(self, doc: Document, config: ReportConfig) -> None:
        """Add a formatted cover page."""
        doc.add_paragraph("")
        title = doc.add_heading(config.title, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        meta_lines = [
            f"Department: {config.department}",
            f"Author: {config.author}",
            f"Date: {config.date.isoformat()}",
            f"Classification: Protected A",
        ]
        for line in meta_lines:
            p = doc.add_paragraph(line)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_page_break()

    @staticmethod
    def _add_table_of_contents(doc: Document) -> None:
        doc.add_heading("Table of Contents", level=1)
        doc.add_paragraph("[Generated on finalization]")
        doc.add_page_break()

    @staticmethod
    def _add_footer(doc: Document, config: ReportConfig) -> None:
        doc.add_page_break()
        doc.add_heading("Document Control", level=1)
        doc.add_paragraph(f"Prepared by: {config.author}")
        doc.add_paragraph(f"Date: {config.date.isoformat()}")
        doc.add_paragraph(f"Version: 1.0")

    @staticmethod
    def _estimate_pages(word_count: int) -> int:
        return max(1, word_count // 300)
