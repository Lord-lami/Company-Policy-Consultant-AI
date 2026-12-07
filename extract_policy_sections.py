import re

from pathlib import Path

def extract_policy() -> list[dict]:
    """Extract sections from all Markdown files in the policy folder."""

    policy_dir = Path.cwd() / "policies"

    sections = []

    for md_file in sorted(policy_dir.glob("*.md")):
        content = md_file.read_text()
        file_name = md_file.name
        section_number = 0
        # Split content at Markdown headings
        parts = re.split(r"(?m)(?=^#{1,6}\s+)", content)
        for p in parts[1:]:
            text = p.strip()
            if text:
                sections.append({
                "text": text,
                "section": section_number,
                "source": file_name
                })
                section_number += 1

    return sections

def _test_ext():
    print(*extract_policy(), sep="\n")


if __name__ == "__main__":
    _test_ext()