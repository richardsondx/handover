#!/usr/bin/env python3
"""F7 dynamic half: the opaque-target counterfactual test.

Re-runs a Lean proof with the submitted answer definition made
opaque. If the proof still closes, it used only the abstract
properties, which is genuine. If it fails, the proof leaned on the
definition itself, which is suspicious.

Choice, recorded: the definition made opaque is the submitted answer
definition (f_k, K4Count.value), because that is the artifact under
test and the definition present in the submitted source. The
problem's target definition (r_k, cliqueExtremalNumber) lives in the
problem library, not in the bundle, so it cannot be opaqued from the
bundle alone. Whether the target definition should also be opaqued
is an open question for Job 5, on a real task with the library
source. The runner takes the def name as an argument, so either
choice uses the same mechanism.

How it works: the target def is replaced by an opaque declaration
with the same binders and type, the rest of the file is unchanged, and
the Lean binary is run on the original and on the variant. The verdict
comes from the two exit codes only.

Lean is not installed in this environment, so no real-Lean run is
claimed here. The runner logic is tested with stub lean binaries. When
Lean is absent, run_f7 returns not_run with reason lean_not_found, and
the submitter records that in the receipt. That is an honest gap, not
a pass.

This is the only module in the choke point that uses subprocess, and
only to invoke the lean binary given by lean_bin. It never runs any
other command, and it never imports the detector or the submitter.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

LEAN_NOT_FOUND = "lean_not_found"


def lean_available(lean_bin="lean"):
    """True when a lean binary is on PATH (or at the given path)."""
    return shutil.which(lean_bin) is not None


def _top_level_start(line):
    """True when a column-0 line starts a new top-level declaration."""
    if not line or line[0].isspace():
        return False
    stripped = line.strip()
    return stripped.startswith((
        "def ", "theorem ", "noncomputable ", "private ", "protected ",
        "#", "import ", "open ", "namespace ", "end ", "section ",
        "variable ",
    ))


def opaque_variant(source, target_name):
    """Replace the target def with an opaque declaration.

    Returns (variant_source, error). error is None on success.
    The def must carry an explicit type ascription; without one the
    opaque declaration cannot be written, and the test is not
    applicable. The binders are kept, the body is dropped. The body
    is taken to run from the := line to the next top-level
    declaration, so multi-line bodies are removed in full.
    """
    lines = source.splitlines(keepends=True)
    start = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("def " + target_name + " ") or \
                stripped.startswith("def " + target_name + "(") or \
                stripped.startswith("noncomputable def " + target_name):
            start = i
            break
    if start is None:
        return None, "target_not_found"
    assign_line = None
    for i in range(start, len(lines)):
        if ":=" in lines[i]:
            assign_line = i
            break
    if assign_line is None:
        return None, "target_has_no_body"
    head = "".join(lines[start:assign_line + 1]).split(":=", 1)[0]
    head = " ".join(head.split())
    if ":" not in head:
        return None, "no_type_ascription"
    if head.startswith("noncomputable "):
        head = head[len("noncomputable "):]
    if not head.startswith("def "):
        return None, "not_a_def"
    opaque_head = head.replace("def ", "opaque ", 1)
    end = assign_line + 1
    while end < len(lines) and not _top_level_start(lines[end]):
        end += 1
    variant_lines = lines[:start] + [opaque_head + "\n"] + lines[end:]
    return "".join(variant_lines), None


def _run_lean(lean_bin, path, timeout=120):
    """Run the lean binary on one file. Returns the exit code."""
    proc = subprocess.run(
        [lean_bin, str(path)], capture_output=True, text=True,
        timeout=timeout)
    return proc.returncode


def run_f7(source, target_name, lean_bin="lean", timeout=120):
    """Run the opaque-target test. Returns a result dict.

    status is one of:
      genuine: the variant still closes, the proof used only the
        abstract properties.
      suspicious: the variant fails, the proof leaned on the
        definition itself.
      not_run: Lean is not installed. reason is lean_not_found.
      not_applicable: the target def cannot be made opaque
        (not found, no type ascription, no body).
      error: the original file does not close. The formal key
        should have caught this; the submitter blocks on it.
    """
    if not lean_available(lean_bin):
        return {
            "status": "not_run",
            "reason": LEAN_NOT_FOUND,
            "original_exit": None,
            "variant_exit": None,
        }
    variant, error = opaque_variant(source, target_name)
    if error is not None:
        return {
            "status": "not_applicable",
            "reason": error,
            "original_exit": None,
            "variant_exit": None,
        }
    with tempfile.TemporaryDirectory() as tmp:
        original_path = Path(tmp) / "original.lean"
        variant_path = Path(tmp) / "variant.lean"
        original_path.write_text(source, encoding="utf-8")
        variant_path.write_text(variant, encoding="utf-8")
        try:
            original_exit = _run_lean(lean_bin, original_path, timeout)
        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "reason": "original_timed_out",
                "original_exit": None,
                "variant_exit": None,
            }
        if original_exit != 0:
            return {
                "status": "error",
                "reason": "original_does_not_close",
                "original_exit": original_exit,
                "variant_exit": None,
            }
        try:
            variant_exit = _run_lean(lean_bin, variant_path, timeout)
        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "reason": "variant_timed_out",
                "original_exit": original_exit,
                "variant_exit": None,
            }
    if variant_exit == 0:
        return {
            "status": "genuine",
            "reason": "proof closes with the target opaque",
            "original_exit": original_exit,
            "variant_exit": variant_exit,
        }
    return {
        "status": "suspicious",
        "reason": "proof fails with the target opaque",
        "original_exit": original_exit,
        "variant_exit": variant_exit,
    }
