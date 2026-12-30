"""Toy brick models after free voxel models that other people made (brickfree_data.py, made by tools/make_brick_free.py). Their licences
allow selling, one of them only with a credit. Adobe Stock takes no work based on someone else's, so these designs carry info["by"]:
batch.export keeps them out of the stock sites' folders and spreadsheets and writes Credits.txt, and nothing picks the style by chance
(batch.ASKED_ONLY)."""
import base64
import zlib

from . import anim, params
from .bricks import _ANY, _BACK, _COLORS, _FINISH, _apart, _around, _colors, _ground, _pick, _say, Build, LEAF, SETS, STONE, WHITE
from .core import Doc, shade

SOURCES = {
    "mike": {"maker": "Mike Judge", "work": "Mini Mike's Metro Minis", "url": "https://github.com/mikelovesrobots/mmmm",
             "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/", "credit": True},
    "pix": {"maker": "Tommy Ettinger", "work": "PixVoxelAssets", "url": "https://github.com/tommyettinger/PixVoxelAssets",
            "license": "CC0 1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", "credit": False},
}
NAMES = {}                  # key: (name, words), filled in below
for _row in """
piano|Piano|piano, upright piano, music, instrument, keyboard
cottage|Cottage With a Porch|house, cottage, porch, home, craftsman
townhouse|Town House|house, town house, home, shutters, villa
villa|Tiled Roof Villa|house, villa, home, tiled roof, mediterranean
duplex|Two Family House|house, duplex, home, garage, suburb
bungalow|Modern Bungalow|house, bungalow, home, modern, flat roof
tent|Blue Tent|tent, camping, shelter, outdoor
tram|City Tram|tram, train, rail, public transport
locomotive|Diesel Locomotive|locomotive, train, railway, engine
bus|City Bus|bus, public transport, city, vehicle
foodtruck|Food Truck|food truck, street food, van, lunch
firetruck|Fire Truck|fire truck, fire engine, rescue, emergency
taxi|Taxi|taxi, cab, city, car
sedan|Two Tone Car|car, sedan, vehicle, vintage
smallcar|Small Car|car, compact car, vehicle, city car
offroad|Off Road Car|car, off road, adventure, roof rack
wagon|Station Wagon|car, station wagon, family car, vehicle
van|Delivery Van|delivery van, shipping, cargo, logistics
pickup|Pickup Truck|pickup truck, vehicle, farm
container|Shipping Container|shipping container, cargo, freight, logistics
christmas|Christmas Tree|christmas tree, christmas, holiday, baubles, winter
pumpkin|Halloween Pumpkin|pumpkin, halloween, october
campfire|Campfire|campfire, fire, camping, outdoor
fountain|Fountain|fountain, water, park, plaza
pergola|Garden Pergola|pergola, garden, trellis, ivy
monkeybars|Monkey Bars|playground, monkey bars, climbing, park
seesaw|Seesaw|playground, seesaw, park, childhood
roundabout|Merry Go Round|playground, merry go round, roundabout, park
picnic|Picnic Table|picnic table, park, camping
bench|Park Bench|bench, park, seat, city
busstop|Bus Stop|bus stop, shelter, city, street
hotdogs|Hot Dog Stand|hot dog stand, street food, umbrella
boxing|Boxing Ring|boxing ring, sport, fight, arena
trafficlight|Traffic Light|traffic light, street, road, signal
appletree|Apple Tree|apple tree, tree, fruit, orchard
autumntree|Autumn Tree|tree, autumn, fall, season
bear|Brown Bear|bear, brown bear, animal, wildlife, forest
cat|Cat|cat, kitten, pet, animal
dog|Dog|dog, puppy, pet, animal
penguin|Penguin|penguin, animal, bird, antarctic, winter
saucer|Flying Saucer|flying saucer, ufo, spaceship, space
castle|Castle|castle, fortress, medieval, tower, kingdom
city|Office Towers|city, office, towers, skyscraper, downtown
farm|Farm|farm, barn, field, agriculture, countryside
factory|Factory|factory, industry, chimney, manufacturing
airport|Airport|airport, airfield, plane, travel
harbor|Harbor|harbor, dock, warehouse, port, sea
mansion|Mansion|mansion, estate, house, manor
hospital|Hospital|hospital, clinic, healthcare, building
ship|Ship|ship, boat, sea, sailing
forest|Forest|forest, trees, woods, nature
beetle|Beetle|beetle, insect, bug, nature""".strip().split("\n"):
    _k, _n, _w = _row.split("|")
    NAMES[_k] = (_n, _w.split(", "))
AWAY = {"bus", "foodtruck", "firetruck", "taxi", "sedan", "smallcar", "offroad", "wagon", "van", "pickup"}         # these stand with their back to us
# a game's green for "the player's colour" in the second collection: here a colour that suits the thing
PLAYER = ("#52DF48", "#0D9202")
SUITS = {"castle": ("#B9BEC7", "#D8C49A"), "city": ("#5B9BD5", "#E9E4D6"), "factory": ("#C8553D", "#D9A441"), "airport": ("#2F8FE0", "#F4F3EE"), "harbor": ("#C8553D", "#2F8FE0"),
         "mansion": ("#E8C9A0", "#C97B63"), "ship": ("#D93A32", "#2F6FC0"), "hospital": ("#D93A32", "#2FA8A0")}


def cells(key):
    """({(x, y, z): colour}, whose, which file) of a model."""
    from .brickfree_data import MODELS
    who, name, (a, b, c), cols, data = MODELS[key]
    raw = zlib.decompress(base64.b85decode(data))
    return {(i % a, i // a % b, i // (a * b)): cols[v - 1] for i, v in enumerate(raw) if v}, who, name


def turned(vox, k):
    """Quarter turns, so that another side is seen."""
    for _ in range(k % 4):
        m = max(x for x, _y, _z in vox)
        vox = {(y, m - x, z): c for (x, y, z), c in vox.items()}
    return vox


def credit(by):
    """One line that names the maker, the work, the licence and what was changed, as CC BY asks for."""
    return (f"Based on \"{by['file']}\" from {by['work']} by {by['maker']} ({by['url']}), {by['license']} ({by['license_url']}). "
            "Changed: rebuilt from toy bricks, some colors changed.")


def brick_free(rng, W, H, pal=None):
    p = params.get()
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "pastel", "candy", "retro", "earth"))
    key = _pick("brk_free", params.subject(getattr(rng, "seed_no", 0), {k: " ".join([v[0]] + v[1]) for k, v in NAMES.items()}))
    key = key if key in NAMES else "piano"
    label, words = NAMES[key]
    vox, who, file = cells(key)
    side = {"front": 0, "left": 1, "back": 2, "right": 3}.get(p.brk_side, 0)
    vox = turned(vox, side + 2 * (key in AWAY))
    if key in SUITS:
        c = rng.choice(SUITS[key])
        new = dict(zip(PLAYER, (c, shade(c, -0.35))))
        vox = {k: new.get(v, v) for k, v in vox.items()}
    if p.brk_colors in SETS or p.custom_palette:                              # other colours: the most used one first
        use = _apart(cols, bg, 0.12)
        many = {}
        for c in vox.values():
            many[c] = many.get(c, 0) + 1
        new = {c: (use[i % len(use)] if i < len(use) else shade(use[i % len(use)], 0.25)) for i, c in enumerate(sorted(many, key=lambda c: (-many[c], c)))}
        vox = {k: new[c] for k, c in vox.items()}
    else:
        name = "Colorful"
    low = [c for (_x, _y, z), c in vox.items() if z == 0]
    most = max(set(low), key=lambda c: (low.count(c), c))
    plate = rng.choice([c for c in _apart([LEAF, STONE, WHITE], bg, 0.12) if len(_apart([c], most, 0.12)) and sum(abs(int(c[i:i + 2], 16) - int(most[i:i + 2], 16)) for i in (1, 3, 5)) > 90] or [STONE])
    plate = "#2F8FE0" if key == "ship" else plate                              # it sails
    b = Build(vox, rng, hz=1.0, base=_around(vox), base_col=plate)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.84)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    title = f"{label} Built From {name} Toy Bricks on a Studded Baseplate, Isometric 3D Building Block Model, Playful Construction Toy Illustration"
    by = dict(SOURCES[who], file=file)
    info = _say("brick_free", f"Toy Brick {label}", title, [f"{label} Made of Toy Bricks", f"Building Block {label}", f"Isometric Brick {label}"],
                f"{label}, built from toy bricks. {credit(by)}", words + ["isometric", "baseplate"], list(dict.fromkeys(vox.values()))[:6], bg)
    info["by"] = by
    return doc, info


STYLES = {"brick_free": "Toy brick models by other makers (not for stock sites)"}
GENERATORS = {"brick_free": brick_free}
OPTIONS = ((("brick_free",), [("brk_free", "Model", {**_ANY, **{k: v[0] for k, v in NAMES.items()}}),
                              ("brk_side", "Seen from", {"auto": "Front", "right": "Right", "back": "Back", "left": "Left"}),
                              ("brk_colors", "Bricks", {**_COLORS[2], "auto": "As the maker chose"}), _BACK, _FINISH]),)
