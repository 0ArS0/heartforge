"""Builds the shared Figura avatar "Heartforge": one Blockbench model with every race's parts (horns, tails, ears...)
plus a Lua script that shows only the parts of the wearer's race, read from the scoreboard team the server sets
(RaceTeams.java: hf_<race path>). Wings stay with Fantastic Wings (flight).
Output: <instance>/figura/avatars/Heartforge/{avatar.json, heartforge.bbmodel, script.lua}
usage: python gen_figura.py [instance_dir]
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import base64, io, json, os, sys, uuid
from PIL import Image

INST = sys.argv[1] if len(sys.argv) > 1 else (HF_ATL + 'instances/HeartForgeFigura')
OUT = os.path.join(INST, 'figura', 'avatars', 'Heartforge')

# ---------------------------------------------------------------- palette texture (one 4x4 cell per shade)
COLORS = {
    'dragon': (150, 30, 26), 'dragon_belly': (214, 170, 96), 'horn': (196, 182, 150), 'horn_tip': (120, 104, 80),
    'ginger': (214, 140, 66), 'ginger_tip': (240, 230, 214), 'pink': (230, 150, 160),
    'hell': (150, 24, 24), 'hell_horn': (40, 14, 14),
    'skin': (232, 196, 166),
    'feather': (236, 232, 224), 'feather_tip': (150, 110, 70),
    'sea': (64, 120, 170), 'sea_belly': (160, 210, 220),
    'bee': (240, 190, 40), 'bee_black': (30, 24, 16), 'wing_clear': (220, 235, 245),
    'spider': (40, 32, 30), 'spider_red': (150, 20, 20),
    'lizard': (70, 110, 50), 'lizard_light': (150, 160, 70),
    'leaf': (70, 140, 50), 'leaf_dark': (45, 100, 35), 'flower': (230, 210, 80),
    'shroom': (190, 40, 40), 'spot': (240, 236, 226), 'stem': (220, 205, 180),
    'sculk': (20, 40, 50), 'sculk_glow': (40, 200, 200), 'bone': (220, 215, 195),
}
CELL = 4
names = list(COLORS)
SHADES = (1.0, 1.18, 0.78)          # side, top, bottom
W = 64
H = ((len(names) * 3 * CELL + W - 1) // W) * CELL
H = max(16, 1 << (H - 1).bit_length())
img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
CELLS = {}
i = 0
for n in names:
    r, g, b = COLORS[n]
    for s, f in enumerate(SHADES):
        x, y = (i * CELL) % W, (i * CELL) // W * CELL
        c = tuple(max(0, min(255, int(v * f))) for v in (r, g, b)) + (255,)
        for dx in range(CELL):
            for dy in range(CELL):
                img.putpixel((x + dx, y + dy), c)
        CELLS[(n, s)] = (x, y)
        i += 1


def uv(color, shade):
    x, y = CELLS[(color, shade)]
    return [x + 1, y + 1, x + CELL - 1, y + CELL - 1]


# ---------------------------------------------------------------- model building
elements = []


def U():
    return str(uuid.uuid4())


def cube(name, a, b, color, origin=None, rot=(0, 0, 0)):
    e = {'name': name, 'type': 'cube', 'uuid': U(), 'from': list(a), 'to': list(b),
         'origin': list(origin or [(a[k] + b[k]) / 2 for k in range(3)]), 'rotation': list(rot), 'autouv': 0,
         'faces': {f: {'uv': uv(color, 1 if f == 'up' else 2 if f == 'down' else 0), 'texture': 0}
                   for f in ('north', 'east', 'south', 'west', 'up', 'down')}}
    elements.append(e)
    return e['uuid']


def group(name, origin, children, rot=(0, 0, 0)):
    return {'name': name, 'uuid': U(), 'origin': list(origin), 'rotation': list(rot), 'export': True,
            'isOpen': False, 'visibility': True, 'children': children}


# Coordinates in model pixels, player feet at y=0, facing north (-z): back of the player is +z.
# Head box: x -4..4, y 24..32, z -4..4 (pivot 0,24,0). Body box: x -4..4, y 12..24, z -2..2 (pivot 0,24,0).

def chain(prefix, start, n, length, w0, w1, color, tilt, alt=None, tip=None):
    """A tail made of n nested segments going back (+z) from start; each segment group is named seg<i> so the
    script can wag it. tilt = X rotation of each joint (negative droops)."""
    x, y, z = start
    inner = None
    for i in reversed(range(n)):
        w = w0 + (w1 - w0) * (i / max(1, n - 1))
        z0 = z + i * length
        col = alt if (alt and i % 2) else color
        kids = [cube(f'{prefix}_{i}', (x - w / 2, y - w / 2, z0), (x + w / 2, y + w / 2, z0 + length + 0.4), col)]
        if i == n - 1 and tip:
            kids.append(tip(x, y, z0 + length))
        if inner:
            kids.append(inner)
        inner = group(f'seg{i}', (x, y, z0), kids, (tilt if i else 0, 0, 0))
    return inner


def horn(side, base, seg, n, w0, color, tip_color, bend, spread):
    """A curved horn: n nested segments going up, each joint bent back by `bend` degrees and out by `spread`."""
    x, y, z = base
    inner = None
    for i in reversed(range(n)):
        w = max(0.8, w0 - i * (w0 - 0.8) / max(1, n - 1))
        y0 = y + i * seg
        col = tip_color if i == n - 1 else color
        kids = [cube(f'horn{side}_{i}', (x - w / 2, y0, z - w / 2), (x + w / 2, y0 + seg + 0.3, z + w / 2), col)]
        if inner:
            kids.append(inner)
        inner = group(f'h{side}{i}', (x, y0, z), kids, (bend, 0, spread * (1 if side == 'L' else -1)) if i else (bend / 2, 0, spread * (1 if side == 'L' else -1)))
    return inner


def pair(fn):
    return [fn('L', 1), fn('R', -1)]


HEAD, BODY = {}, {}

# --- Dracônico: horns curving back, long finned tail with belly scales
HEAD['draconic'] = pair(lambda s, m: horn(s, (2.6 * m, 31.5, 1.5), 2.0, 5, 2.4, 'horn', 'horn_tip', 24, 12))
BODY['draconic'] = [chain('tail', (0, 13.5, 2), 7, 2.8, 3.8, 1.2, 'dragon', -11, alt='dragon_belly',
                          tip=lambda x, y, z: cube('fin', (x - 0.3, y - 0.5, z - 1.5), (x + 0.3, y + 2.5, z + 1.2), 'dragon_belly'))]

# --- Felino: ears on top, long thin tail curling up
HEAD['feline'] = pair(lambda s, m: group(f'ear{s}', (2.5 * m, 32, 0), [
    cube(f'ear{s}a', (2.5 * m - 1.5, 32, -0.6), (2.5 * m + 1.5, 33.6, 0.6), 'ginger'),
    cube(f'ear{s}b', (2.5 * m - 0.9, 33.5, -0.5), (2.5 * m + 0.9, 34.8, 0.5), 'ginger'),
    cube(f'ear{s}c', (2.5 * m - 0.4, 34.7, -0.4), (2.5 * m + 0.4, 35.4, 0.4), 'ginger_tip')]))
BODY['feline'] = [chain('tail', (0, 13, 2), 7, 1.8, 1.4, 1.1, 'ginger', 9, tip=lambda x, y, z: cube('tip', (x - 0.6, y - 0.6, z), (x + 0.6, y + 0.6, z + 1.2), 'ginger_tip'))]

# --- Demônio: short horns curving up and out, thin tail with a spade
HEAD['fiend'] = pair(lambda s, m: horn(s, (2.4 * m, 31.5, -1.5), 1.3, 3, 1.6, 'hell_horn', 'horn_tip', 10, -18))
BODY['fiend'] = [chain('tail', (0, 13, 2), 7, 1.9, 0.9, 0.7, 'hell', -2,
                       tip=lambda x, y, z: cube('spade', (x - 1.3, y - 0.3, z - 0.2), (x + 1.3, y + 0.3, z + 2.2), 'hell', rot=(0, 45, 0)))]

# --- Elfo: long pointed ears
HEAD['elf'] = pair(lambda s, m: group(f'ear{s}', (4 * m, 28.5, 0.5), [
    cube(f'ear{s}a', (4 * m if m > 0 else 4 * m - 2.2, 27.5, -0.2), (4 * m + 2.2 if m > 0 else 4 * m, 29.5, 1.2), 'skin'),
    cube(f'ear{s}b', (4 * m + (2.2 if m > 0 else -3.6), 28.5, 0.2), (4 * m + (3.6 if m > 0 else -2.2), 29.3, 1.0), 'skin')],
    (-15, 0, 20 * m)))

# --- Aviano: fan of tail feathers
BODY['avian'] = [group('fan', (0, 13, 2), [
    cube(f'feather{k}', (-0.8 + k * 1.6 - 3.2, 12.5, 2), (0.8 + k * 1.6 - 3.2, 13.1, 8), 'feather' if k % 2 else 'feather_tip',
         origin=(0, 13, 2), rot=(0, (k - 2) * 14, 0)) for k in range(5)], (-20, 0, 0))]

# --- Merling / Sereia: shark tail with dorsal fin; gills or frills
shark = lambda: chain('tail', (0, 13, 2), 5, 2.4, 3.2, 1.0, 'sea', -3, alt='sea_belly',
                      tip=lambda x, y, z: group('fluke', (x, y, z), [cube('fluke', (x - 0.3, y - 2.5, z - 0.5), (x + 0.3, y + 2.5, z + 1.5), 'sea')]))
HEAD['merling'] = [cube(f'gill{k}{s}', (4 * m if m > 0 else 4 * m - 1.2, 25.5 + k * 1.6, -1), (4 * m + 1.2 if m > 0 else 4 * m, 26.2 + k * 1.6, 1.5), 'sea_belly')
                   for k in range(3) for s, m in (('L', 1), ('R', -1))]
BODY['merling'] = [shark()]
HEAD['siren'] = pair(lambda s, m: group(f'frill{s}', (4 * m, 28, 0), [
    cube(f'frill{s}{k}', (4 * m - 0.2, 27 + k, -0.5 + k * 0.6), (4 * m + 0.2, 28 + k * 1.4, 2.5 + k * 0.6), 'sea') for k in range(3)], (0, 25 * m, 0)))
BODY['siren'] = [shark()]

# --- Colmeiano: striped abdomen with stinger, antennae
def abdomen(c1, c2, stinger):
    kids = [cube(f'abd{k}', (-2.6 + k * 0.2, 9.5 + k * 0.5, 2 + k * 2.2), (2.6 - k * 0.2, 14.5 - k * 0.5, 4.6 + k * 2.2), c1 if k % 2 == 0 else c2) for k in range(4)]
    if stinger:
        kids.append(cube('stinger', (-0.4, 11.6, 11.3), (0.4, 12.4, 13.5), 'bee_black'))
    return group('seg0', (0, 13, 2), kids, (-25, 0, 0))


antenna = lambda c: pair(lambda s, m: group(f'ant{s}', (1.5 * m, 32, -3), [
    cube(f'ant{s}a', (1.5 * m - 0.3, 32, -3.3), (1.5 * m + 0.3, 35, -2.7), c),
    cube(f'ant{s}b', (1.5 * m - 0.5, 34.8, -3.5), (1.5 * m + 0.5, 35.8, -2.5), c)], (-20, 0, 15 * m)))
HEAD['hiveling'] = antenna('bee_black')
BODY['hiveling'] = [abdomen('bee', 'bee_black', True)]
BODY['arachnid'] = [abdomen('spider', 'spider_red', False)]
HEAD['arachnid'] = [cube(f'eye{k}', (-2.5 + k * 1.4, 29.2, -4.3), (-1.9 + k * 1.4, 29.8, -4.0), 'spider_red') for k in range(4)]

# --- Górgona: long striped lizard tail
BODY['gorgon'] = [chain('tail', (0, 13, 2), 7, 2.3, 2.8, 0.8, 'lizard', -5, alt='lizard_light')]

# --- Silvestre: crown of leaves with a flower
HEAD['sylvan'] = [group('crown', (0, 32, 0), [
    cube(f'leaf{k}', (-1.2, 32, -4.2), (1.2, 34.5, -3.8), 'leaf' if k % 2 else 'leaf_dark', origin=(0, 32, 0), rot=(0, k * 45, 0)) for k in range(8)]
    + [cube('flower', (2, 32, -4.4), (3.2, 33.2, -3.6), 'flower')])]

# --- Esporado: mushroom cap with spots
HEAD['sporeling'] = [group('cap', (0, 32, 0), [
    cube('cap', (-5, 32, -5), (5, 34, 5), 'shroom'), cube('cap2', (-3.5, 34, -3.5), (3.5, 35.2, 3.5), 'shroom'),
    cube('spot1', (-3, 34.9, -2), (-1.5, 35.4, -0.5), 'spot'), cube('spot2', (1, 34.9, 1), (2.5, 35.4, 2.5), 'spot'),
    cube('spot3', (-4.6, 33, 1), (-3.2, 33.6, 2.4), 'spot'), cube('stem', (-4, 31.6, -4), (4, 32.2, 4), 'stem')])]

# --- Nascido do Sculk: bony tendrils with glowing tips
HEAD['sculkborn'] = pair(lambda s, m: horn(s, (2.8 * m, 31, 1), 1.5, 4, 1.4, 'sculk', 'sculk_glow', 28, 22))

# ---------------------------------------------------------------- assemble
head_kids = [group('r_' + k, (0, 24, 0), v if isinstance(v, list) else [v]) for k, v in HEAD.items()]
body_kids = [group('r_' + k, (0, 24, 0), v if isinstance(v, list) else [v]) for k, v in BODY.items()]
outliner = [group('Head', (0, 24, 0), head_kids), group('Body', (0, 24, 0), body_kids)]

buf = io.BytesIO()
img.save(buf, 'PNG')
model = {
    'meta': {'format_version': '4.5', 'model_format': 'free', 'box_uv': False},
    'name': 'heartforge', 'model_identifier': '', 'visible_box': [1, 1, 0], 'variable_placeholders': '',
    'resolution': {'width': W, 'height': H},
    'elements': elements, 'outliner': outliner,
    'textures': [{'path': '', 'name': 'heartforge.png', 'folder': '', 'namespace': '', 'id': '0', 'particle': False,
                  'render_mode': 'default', 'visible': True, 'mode': 'bitmap', 'saved': True, 'uuid': U(),
                  'width': W, 'height': H, 'uv_width': W, 'uv_height': H,
                  'source': 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()}],
}

RACES = {  # team suffix -> part set
    'draconic': 'draconic', 'feline': 'feline', 'fiend': 'fiend', 'fiend_two': 'fiend', 'fiend_three': 'fiend',
    'elf': 'elf', 'elf_two': 'elf', 'avian': 'avian', 'merling': 'merling', 'siren': 'siren', 'hiveling': 'hiveling',
    'arachnid': 'arachnid', 'gorgon': 'gorgon', 'sylvan': 'sylvan', 'sporeling': 'sporeling', 'sculkborn': 'sculkborn',
}
lua_races = ',\n  '.join(f'{k} = "{v}"' for k, v in RACES.items())
SCRIPT = f'''-- Heartforge: race features from the server team (hf_<race>). Generated by gen_figura.py.
local RACES = {{
  {lua_races}
}}

local root = models.heartforge
local sets = {{}}    -- race -> list of parts
local segs = {{}}    -- race -> ordered tail joints (seg0..segN)
local ears = {{}}    -- race -> ear/antenna groups

local function scan(part, race)
  for _, c in ipairs(part:getChildren()) do
    local n = c:getName()
    local idx = n:match("^seg(%d+)$")
    if idx then segs[race] = segs[race] or {{}}; segs[race][tonumber(idx) + 1] = c end
    if n:match("^ear") or n:match("^ant") then ears[race] = ears[race] or {{}}; table.insert(ears[race], c) end
    scan(c, race)
  end
end

for _, top in ipairs({{root.Head, root.Body}}) do
  for _, c in ipairs(top:getChildren()) do
    local race = c:getName():match("^r_(.+)$")
    if race then
      sets[race] = sets[race] or {{}}
      table.insert(sets[race], c)
      c:setVisible(false)
      scan(c, race)
    end
  end
end

local current = false
local function show(race)
  for r, list in pairs(sets) do
    for _, p in ipairs(list) do p:setVisible(r == race) end
  end
  current = race
end

function events.tick()
  local key = nil
  local ok, info = pcall(function() return player:getTeamInfo() end)
  if ok and info and info.name then
    local s = tostring(info.name):match("^hf_(.+)$")
    if s then key = RACES[s] end
  end
  if key ~= current then show(key) end
end

function events.render(delta)
  if not current then return end
  local t = world.getTime(delta)
  local v = player:getVelocity()
  local speed = math.min(1, math.sqrt(v.x * v.x + v.z * v.z) * 4)
  local list = segs[current]
  if list then
    local n = #list
    for i, seg in ipairs(list) do
      local k = i / n
      local yaw = math.sin(t * (0.08 + speed * 0.12) - i * 0.55) * (6 + speed * 10) * k
      local pitch = (i == 1) and (speed * 18) or (math.sin(t * 0.05 - i * 0.4) * 2)
      seg:setOffsetRot(pitch, yaw, 0)
    end
  end
  local e = ears[current]
  if e then
    local twitch = (math.floor(t / 37) % 5 == 0) and math.sin(t * 1.3) * 8 or 0
    for _, g in ipairs(e) do g:setOffsetRot(twitch, 0, 0) end
  end
end
'''

os.makedirs(OUT, exist_ok=True)
json.dump(model, open(os.path.join(OUT, 'heartforge.bbmodel'), 'w', encoding='utf-8'))
json.dump({'name': 'Heartforge', 'authors': ['Heartforge'], 'description': 'Traços da sua linhagem: chifres, caudas, orelhas.'},
          open(os.path.join(OUT, 'avatar.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(OUT, 'script.lua'), 'w', encoding='utf-8').write(SCRIPT)
print(len(elements), 'cubes,', len(HEAD) + len(BODY), 'part sets ->', OUT)
