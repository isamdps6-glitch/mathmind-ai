"""Resolve only the explicitly authorised manuscript relocation.

The frozen manifest's original digest is never replaced with the revision's
digest. All original research, bank and BKT entries retain their original paths.
"""
import os
from pathlib import Path

MANUSCRIPT='outputs\\research-paper-targeted\\MathMind_AI_original_targeted_edits.docx'

def original_path(root,entry,baseline_manuscript=None):
    override=baseline_manuscript or os.getenv('MATHMIND_BASELINE_MANUSCRIPT')
    if entry['path']==MANUSCRIPT and override:
        return Path(override).resolve()
    return root/entry['path']
