"""Apply a unified diff to one file, strictly.

Used only in the image build, where no `patch` tool is available. Every
context and removed line must match exactly, or the build stops. The
Dockerfile also checks the SHA-256 of the result, so a wrong result can
never reach the image.

Usage: python3 -I apply_patch.py <patch file> <target file>
"""

import re
import sys

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def apply(patch_lines, source_lines):
    result = []
    position = 0  # index into source_lines
    i = 0

    while i < len(patch_lines) and not patch_lines[i].startswith("@@"):
        i += 1  # skip the --- / +++ header

    while i < len(patch_lines):
        match = HUNK.match(patch_lines[i])
        if not match:
            sys.exit("patch: unexpected line " + repr(patch_lines[i]))
        start = int(match.group(1)) - 1
        if start < position:
            sys.exit("patch: overlapping hunks")
        result.extend(source_lines[position:start])
        position = start
        i += 1

        while i < len(patch_lines) and not patch_lines[i].startswith("@@"):
            line = patch_lines[i]
            tag, text = line[:1], line[1:]
            if tag in (" ", "-"):
                if position >= len(source_lines) or source_lines[position] != text:
                    sys.exit("patch: context mismatch at source line " + str(position + 1))
                position += 1
                if tag == " ":
                    result.append(text)
            elif tag == "+":
                result.append(text)
            elif line in ("", "\n"):
                # an empty context line whose leading space was stripped
                if position >= len(source_lines) or source_lines[position] != "\n":
                    sys.exit("patch: context mismatch at source line " + str(position + 1))
                result.append(source_lines[position])
                position += 1
            else:
                sys.exit("patch: unexpected line " + repr(line))
            i += 1

    result.extend(source_lines[position:])
    return result


def main():
    patch_path, target_path = sys.argv[1], sys.argv[2]
    with open(patch_path, encoding="utf-8") as f:
        patch_lines = f.read().splitlines(keepends=True)
    with open(target_path, encoding="utf-8") as f:
        source_lines = f.read().splitlines(keepends=True)
    patched = apply(patch_lines, source_lines)
    with open(target_path, "w", encoding="utf-8") as f:
        f.writelines(patched)


if __name__ == "__main__":
    main()
