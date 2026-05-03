#!/usr/bin/env python3
import sys
from datetime import datetime
from pathlib import Path

DIR = Path(__file__).parent
OUT_DIR = DIR / "output"


def parse_keyword_file(text: str) -> list[list[str]]:
    """Retorna lista de grupos, cada grupo é uma lista de keywords"""
    groups: list[list[str]] = []
    current: list[str] = []

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.upper() == "AND":
            if current:
                groups.append(current)
                current = []
            continue
        kws = [k.strip() for k in line.split(",") if k.strip()]
        current.extend(kws)

    if current:
        groups.append(current)
    return groups


def build_query(groups: list[list[str]]) -> str:
    parts = []
    for i, kws in enumerate(groups):
        expanded = " OR ".join(f'TITLE-ABS-KEY("{kw}")' for kw in kws)
        block = f"({expanded})"
        if i > 0:
            block = f"AND {block}"
        parts.append(block)
    return " ".join(parts)


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 build_query_from_keywords.py <arquivo.txt>", file=sys.stderr)
        sys.exit(1)

    src = Path(sys.argv[1])
    if not src.exists():
        print(f"Arquivo não encontrado: {src}", file=sys.stderr)
        sys.exit(1)

    text = src.read_text(encoding="utf-8")
    groups = parse_keyword_file(text)

    if not groups:
        print("Nenhuma keyword encontrada.", file=sys.stderr)
        sys.exit(1)

    query = build_query(groups)

    # stdout
    print(query)

    # salva em output/
    OUT_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = OUT_DIR / f"query-{src.stem}-{ts}.md"
    out_path.write_text(f"# Query: {src.name}\n\n```\n{query}\n```\n", encoding="utf-8")
    print(f"\n✓ Salvo em {out_path.relative_to(DIR)}", file=sys.stderr)


if __name__ == "__main__":
    main()
