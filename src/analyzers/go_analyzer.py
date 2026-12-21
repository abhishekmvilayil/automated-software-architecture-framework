from __future__ import annotations

import re

GO_IMPORT_SINGLE = re.compile(r'^\s*import\s+["\']([^"\']+)["\']')
GO_IMPORT_BLOCK = re.compile(r'import\s*\((.*?)\)', re.DOTALL)
GO_QUOTED = re.compile(r'["\']([^"\']+)["\']')



def _strip_comments(content: str) -> str:
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    return content


def analyze(file_path: str) -> list[str]:
    """
    Extract Go package import dependencies from single and block import statements.
    """
    dependencies: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            content = file.read()

        cleaned = _strip_comments(content)

        # Block imports: import ( "fmt" "net/http" )
        for block in GO_IMPORT_BLOCK.findall(cleaned):
            for match in GO_QUOTED.findall(block):
                dependencies.append(match.strip())

        # Single imports: import "os"
        for line in cleaned.splitlines():
            match = GO_IMPORT_SINGLE.match(line)
            if match:
                dependencies.append(match.group(1).strip())
    except OSError:
        return []
    return dependencies

