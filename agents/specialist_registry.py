"""
Specialist Registry for Tattvya AI 4.0.

Discovers, parses, and indexes the 100+ domain-expert agent personas from the
agency-agents/ catalog to enable dynamic Mixture-of-Specialists (MoS) routing.
"""

from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re

AGENCY_DIR = Path(__file__).resolve().parents[1] / "agency-agents"


@dataclass
class AgentPersona:
    id: str
    name: str
    category: str
    description: str
    file_path: Path
    system_prompt: str
    emoji: str = "🕵️"
    color: str = "#4B5563"


class SpecialistRegistry:
    """Indexes and manages domain-specialized agent personas from agency-agents/."""

    def __init__(self, agency_root: Optional[Path] = None):
        self.root = agency_root or AGENCY_DIR
        self._personas: Dict[str, AgentPersona] = {}
        self._by_category: Dict[str, List[AgentPersona]] = {}
        self._indexed = False
        self._index_all()

    def _parse_markdown_persona(self, file_path: Path) -> Optional[AgentPersona]:
        """Extract YAML frontmatter and body instructions from a persona markdown file."""
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            # Parse YAML frontmatter between --- and ---
            frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
            name = file_path.stem.replace("-", " ").title()
            description = ""
            emoji = "🕵️"
            color = "#4B5563"
            body = content

            if frontmatter_match:
                frontmatter_text = frontmatter_match.group(1)
                body = frontmatter_match.group(2).strip()

                for line in frontmatter_text.splitlines():
                    line = line.strip()
                    if line.startswith("name:"):
                        name = line.split("name:", 1)[1].strip().strip('"').strip("'")
                    elif line.startswith("description:"):
                        description = line.split("description:", 1)[1].strip().strip('"').strip("'")
                    elif line.startswith("emoji:"):
                        emoji = line.split("emoji:", 1)[1].strip().strip('"').strip("'")
                    elif line.startswith("color:"):
                        color = line.split("color:", 1)[1].strip().strip('"').strip("'")

            category = file_path.parent.name.lower()
            agent_id = f"{category}/{file_path.stem}"

            return AgentPersona(
                id=agent_id,
                name=name,
                category=category,
                description=description or f"Specialist in {category} domain: {name}",
                file_path=file_path,
                system_prompt=body,
                emoji=emoji,
                color=color,
            )
        except Exception:
            return None

    def _index_all(self):
        """Recursively scans agency-agents/ subdirectories for persona markdown files."""
        if not self.root.exists():
            return

        for path in self.root.rglob("*.md"):
            # Exclude root docs and git metadata
            if path.name in ("README.md", "CONTRIBUTING.md", "SECURITY.md", "CONTRIBUTING_zh-CN.md"):
                continue
            if ".github" in path.parts or ".cursor" in path.parts or ".opencode" in path.parts:
                continue

            persona = self._parse_markdown_persona(path)
            if persona:
                self._personas[persona.id] = persona
                self._personas[persona.file_path.stem] = persona  # Allow lookup by stem
                self._by_category.setdefault(persona.category, []).append(persona)

        self._indexed = True

    @property
    def total_count(self) -> int:
        # Return count of unique canonical IDs
        return len([k for k in self._personas.keys() if "/" in k])

    def get_persona(self, agent_id: str) -> Optional[AgentPersona]:
        return self._personas.get(agent_id)

    def get_by_category(self, category: str) -> List[AgentPersona]:
        return self._by_category.get(category.lower(), [])

    def search(self, query: str, top_k: int = 5) -> List[AgentPersona]:
        """Search personas by keyword matching in name, description, and category."""
        q_tokens = set(re.findall(r"\w+", query.lower()))
        if not q_tokens:
            return []

        scored: List[tuple[int, AgentPersona]] = []
        seen = set()

        for persona in self._personas.values():
            if persona.id in seen:
                continue
            seen.add(persona.id)

            haystack = f"{persona.name} {persona.description} {persona.category}".lower()
            score = sum(3 if token in persona.name.lower() else (1 if token in haystack else 0) for token in q_tokens)
            if score > 0:
                scored.append((score, persona))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [p for _, p in scored[:top_k]]


# Global singleton registry
GLOBAL_SPECIALIST_REGISTRY = SpecialistRegistry()
