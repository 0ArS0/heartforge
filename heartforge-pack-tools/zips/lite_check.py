"""Lite client: removal list + required-dependency check over the remaining jars (incl. jar-in-jar)."""
import io, os, re, sys, zipfile
try:
    import tomllib
except ImportError:
    tomllib = None

M = (os.environ.get('HEARTFORGE_INSTANCE') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher', 'instances', 'HeartForge1121')).replace(chr(92), '/').rstrip('/') + '/mods/'
REMOVE = [
    'iris-', 'DistantHorizons-', 'Essential_',
    'entity_model_features', 'entity_texture_features', 'emf_compat_', 'touch_n_motion',
    'particular-', 'ParticleEffects-', 'SubtleEffects-', 'eg_particle_interactions', 'particlerain-', 'InventoryParticles-',
    'wakes-', 'ripple-', 'EnhancedVisuals_', 'CameraOverhaul-', 'Cinematic Interaction', 'sound-physics-remastered',
    'PresenceFootsteps-', 'waveycapes-', 'notenoughanimations-', 'swinginglanterns-', 'softimprints-',
    'custom-glow-enchantment-outline', 'Glowing-Trims', 'continuity-', 'fwa+', 'punchy-', 'atmospherics-',
    'AnimatedHearts-', 'optiboxes-', 'polytone-', 'respackopts-', 'aitk-', 'real_arrow_tip',
]


def mods_tomls(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    out = []
    if 'META-INF/neoforge.mods.toml' in z.namelist():
        out.append(z.read('META-INF/neoforge.mods.toml').decode('utf8', 'ignore'))
    for n in z.namelist():
        if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
            try:
                out += mods_tomls(z.read(n))
            except Exception:
                pass
    return out


def parse(t):
    t = re.sub(r'^\s*#.*$', '', t, flags=re.M)
    try:
        return tomllib.loads(t)
    except Exception:
        return None


all_jars = sorted(f for f in os.listdir(M) if f.endswith('.jar'))
removed = [j for j in all_jars if any(j.startswith(p) for p in REMOVE)]
kept = [j for j in all_jars if j not in removed]
provided = {'minecraft', 'neoforge', 'java', 'forge'}
info = {}
for j in all_jars:
    for t in mods_tomls(open(M + j, 'rb').read()):
        d = parse(t)
        if not d:
            continue
        ids = [m.get('modId') for m in d.get('mods', [])]
        deps = []
        for mid, lst in (d.get('dependencies') or {}).items():
            for dep in lst if isinstance(lst, list) else []:
                req = dep.get('type', 'required' if dep.get('mandatory', True) else 'optional').lower()
                if req == 'required' and dep.get('side', 'BOTH').upper() in ('BOTH', 'CLIENT'):
                    deps.append(dep.get('modId'))
        info.setdefault(j, []).append((ids, deps))
for j in kept:
    for ids, _ in info.get(j, []):
        provided.update(ids)
problems = []
for j in kept:
    for ids, deps in info.get(j, []):
        for dep in deps:
            if dep not in provided:
                problems.append(f'{j} ({ids}) needs {dep}')
print('removed', len(removed), 'kept', len(kept))
print('\n'.join(removed))
print('PROBLEMS:', problems or 'none')
if len(sys.argv) > 1:
    open(sys.argv[1], 'w').write('\n'.join(kept))
