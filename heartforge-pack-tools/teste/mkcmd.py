"""Builds the Java argument file to start the pack's client by itself (offline, own game folder).
usage: mkcmd.py <instance.json> <atlauncher_dir> <game_dir> <script_file> <extra_jvm_file> <out_argfile>"""
import json, os, sys
inst, atl, game, script, extra, out = sys.argv[1:]
d = json.load(open(inst, encoding='utf8'))
lib = atl + '/libraries'
OS = {'win32': 'windows', 'darwin': 'osx'}.get(sys.platform, 'linux')
def allowed(rules):
    ok = not rules
    for r in rules or []:
        o = r.get('os', {})
        match = ('name' not in o or o['name'] == OS) and ('arch' not in o or o['arch'] != 'x86') and not r.get('features')
        if 'features' in r: match = False
        if match: ok = r['action'] == 'allow'
    return ok
cp = []
for l in d['libraries']:
    if not allowed(l.get('rules')): continue
    a = l.get('downloads', {}).get('artifact')
    if a and a['path'] not in cp: cp.append(a['path'])
missing = [p for p in cp if not os.path.exists(lib + '/' + p)]
cp = [lib + '/' + p for p in cp if p not in missing] + [lib + '/net/minecraft/client/1.21.1/client-1.21.1.jar']
nat = game + '/natives'; os.makedirs(nat, exist_ok=True)
sub = {'natives_directory': nat, 'launcher_name': 'ATLauncher', 'launcher_version': '3', 'classpath': os.pathsep.join(cp), 'version_name': d['id'],
       'library_directory': lib, 'classpath_separator': os.pathsep, 'auth_player_name': 'Fotografo', 'game_directory': game, 'assets_root': atl + '/assets',
       'assets_index_name': d['assetIndex']['id'], 'auth_uuid': os.environ.get('HF_UUID', '00000000000000000000000000000001'), 'auth_access_token': '0', 'clientid': '0',
       'auth_xuid': '0', 'user_type': 'legacy', 'version_type': 'release'}
def fill(s):
    for k, v in sub.items(): s = s.replace('${%s}' % k, v)
    return s
def flat(args):
    r = []
    for a in args:
        if isinstance(a, str): r.append(fill(a))
        elif allowed(a.get('rules')):
            v = a['value']; r += [fill(x) for x in ([v] if isinstance(v, str) else v)]
    return r
jvm = ['-Xmx' + os.environ.get('HF_XMX', '8G'), '-Xms' + os.environ.get('HF_XMS', '2G'), '-Dheartforge.photo=' + script] + (['-Dheartforge.photo.world=' + os.environ['HF_WORLD']] if os.environ.get('HF_WORLD') else []) + (['-Dheartforge.photo.land=true', '-Dheartforge.photo.seed=' + os.environ['HF_TERRENO']] if os.environ.get('HF_TERRENO') else []) + [x for x in open(extra, encoding='utf8').read().split() if not x.startswith('-Xm')] + flat(d['arguments']['jvm'])
args = jvm + [d['mainClass']] + flat(d['arguments']['game']) + ['--width', '1280', '--height', '720']
with open(out, 'w', encoding='utf8', newline='\n') as f:
    for a in args: f.write('"' + a.replace(chr(92), '/') + '"' + chr(10))
print('classpath', len(cp), 'missing', missing[:5], 'args', len(args))
