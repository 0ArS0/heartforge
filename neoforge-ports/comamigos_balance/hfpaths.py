"""Where things live on THIS computer. Every generator imports its paths from here, so nothing is tied to one machine.

Defaults fit a normal ATLauncher install with the instance folder named HeartForge1121. Override with environment
variables when yours differs:
  HEARTFORGE_ATLAUNCHER  the ATLauncher folder          (default: %APPDATA%/ATLauncher/)
  HEARTFORGE_INSTANCE    the Heartforge instance folder (default: <ATLauncher>/instances/HeartForge1121/)
  HEARTFORGE_SCRATCH     a folder for temporary files   (default: <repo>/scratch/, ignored by git)
"""
import os

_BS = chr(92)


def _dir(p):
    return p.replace(_BS, '/').rstrip('/') + '/'


HF_HERE = _dir(os.path.dirname(os.path.abspath(__file__)))
HF_ROOT = _dir(os.path.abspath(HF_HERE + '../..'))
HF_ATL = _dir(os.environ.get('HEARTFORGE_ATLAUNCHER') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher'))
HF_INSTANCE = _dir(os.environ.get('HEARTFORGE_INSTANCE') or HF_ATL + 'instances/HeartForge1121')
HF_SCRATCH = _dir(os.environ.get('HEARTFORGE_SCRATCH') or HF_ROOT + 'scratch')
