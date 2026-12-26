# -*- coding: utf-8 -*-
"""Run the complete final simulation/figure pipeline in the correct order.

Run from anywhere with a Python environment that has numpy and matplotlib, e.g.
    C:\\Users\\Asus\\anaconda3\\python.exe reproduce_all.py

The deterministic main simulation and Q-only ablation write JSON results; the
figure scripts then regenerate every figure used by Revised_Manuscript.docx.
Document assembly (build_revision_docx.py) is separate and needs python-docx.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_roots = [p for p in [HERE, *HERE.parents]
          if (p / 'revised_sim_final.py').exists() and (p / 'revision').is_dir()]
ROOT = _roots[0] if _roots else HERE  # also works if the 7 files are saved in a fresh folder
STEPS = [
    ('revised_sim_final.py', 'main A/B/C/D energies, severity, WPT sensitivity'),
    ('q_ablation.py', 'Q-learning-only ablation, 10 seeds (needs numpy)'),
    ('make_revised_figures.py', 'Figures 2,3,5,6 and severity/efficiency JSON'),
    ('make_fault_fig.py', 'Figure 4, fault_results.json, copies to final filenames'),
    ('make_architecture_fig.py', 'Figure 1 architecture schematic (no numerical data)'),
]
for script, desc in STEPS:
    print('\n===',script,'—',desc,'===',flush=True)
    script_path = HERE / script if (HERE / script).exists() else ROOT / script
    subprocess.run([sys.executable, str(script_path)], cwd=str(ROOT), check=True)
print('\nAll simulation outputs and figures regenerated.')
print('If needed, rebuild Word with the bundled Python environment: python build_revision_docx.py')
