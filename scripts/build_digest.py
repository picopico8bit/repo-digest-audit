#!/usr/bin/env python3
"""Build a commit-stamped repository digest and audit manifest.

Input files are given as label=path pairs. The label is the repository path
shown in the digest; the path is the local file to read.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = [
    r"gh[pousr]_[A-Za-z0-9_]{20,}",
    r"sk-[A-Za-z0-9_-]{20,}",
    r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}",
    r"postgres(?:ql)?://[^\s:/]+:[^\s@/]+@",
    r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a commit-stamped repository digest and manifest."
    )
    parser.add_argument("--repository", required=True, help="owner/repo")
    parser.add_argument("--commit", required=True, help="full commit SHA")
    parser.add_argument("--out", required=True, help="digest markdown output path")
    parser.add_argument("--manifest", required=True, help="manifest json output path")
    parser.add_argument(
        "--excluded",
        default="実装コード全文、デプロイ済みバージョン、本番メトリクス、未記載のファイル",
        help="comma-separated description of what the digest does not contain",
    )
    parser.add_argument("files", nargs="+", help="label=path pairs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    parts = [
        "# Repository digest\n\n"
        f"- Repository: {args.repository}\n"
        f"- Commit: {args.commit}\n"
        "- 生成方式: 指定ファイルをパス付きでそのまま連結\n"
        "- 注意: このダイジェストにないファイル名、数値、仕様を補完してはならない。"
        "根拠がなければ「根拠不足」と明示する。\n"
        f"- 含まれていないもの: {args.excluded}。"
        "コミットSHAは資料スナップショットの識別子であり、"
        "現在デプロイされている実装コードの版を証明しない。\n"
    ]
    entries = []

    for spec in args.files:
        if "=" not in spec:
            print(f"expected label=path, got: {spec}", file=sys.stderr)
            return 2
        label, path = spec.split("=", 1)
        data = Path(path).read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            print(f"not a UTF-8 text file: {label} ({path})", file=sys.stderr)
            return 2

        hits = sum(len(re.findall(pattern, text, re.I)) for pattern in SECRET_PATTERNS)
        if hits:
            print(f"secret-like pattern found in {label}: {hits}", file=sys.stderr)
            return 3

        entries.append(
            {
                "path": label,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "secret_hits": hits,
            }
        )
        parts.append(f"\n\n---\n\n## FILE: {label}\n\n{text}")

    digest = "".join(parts)
    digest_bytes = digest.encode("utf-8")
    Path(args.out).write_text(digest, encoding="utf-8")

    manifest = {
        "repository": args.repository,
        "commit": args.commit,
        "digest_bytes": len(digest_bytes),
        "digest_sha256": hashlib.sha256(digest_bytes).hexdigest(),
        "files": entries,
    }
    Path(args.manifest).write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
