"""Makes vsg/brickfree_data.py: a hand-picked part of two free collections of voxel models, for vsg/brickfree.py.
    python3 -I tools/make_brick_free.py <mmmm folder> <PixVoxelAssets folder>
https://github.com/mikelovesrobots/mmmm            Mini Mike's Metro Minis by Mike Judge, CC BY 4.0 (credit needed)
https://github.com/tommyettinger/PixVoxelAssets    PixVoxelAssets by Tommy Ettinger, CC0 1.0
Left out on purpose: shop fronts, signs, arcade machines, the ambulance, post and news boxes (lettering, emblems and looks that may belong
to somebody), people, weapons. Before adding a model look at it for the same things."""
import base64
import os
import struct
import sys
import zlib

MIKE = {  # key: (file, name, words)
    "piano": ("piano", "Piano", "piano upright piano music instrument keyboard"),
    "cottage": ("obj_house3", "Cottage With a Porch", "house cottage porch home craftsman"),
    "townhouse": ("obj_house4a", "Town House", "house town house home shutters villa"),
    "villa": ("obj_house5a", "Tiled Roof Villa", "house villa home tiled roof mediterranean"),
    "duplex": ("obj_house8a", "Two Family House", "house duplex home garage suburb"),
    "bungalow": ("obj_house1a", "Modern Bungalow", "house bungalow home modern flat roof"),
    "tent": ("obj_house7", "Blue Tent", "tent camping shelter outdoor"),
    "tram": ("veh_train", "City Tram", "tram train rail public transport"),
    "locomotive": ("veh_train2", "Diesel Locomotive", "locomotive train railway engine"),
    "bus": ("veh_bus", "City Bus", "bus public transport city vehicle"),
    "foodtruck": ("veh_lunch3", "Food Truck", "food truck street food van lunch"),
    "firetruck": ("veh_fire", "Fire Truck", "fire truck fire engine rescue emergency"),
    "taxi": ("veh_cab1", "Taxi", "taxi cab city car yellow"),
    "sedan": ("veh_car1", "Two Tone Car", "car sedan vehicle vintage"),
    "smallcar": ("veh_mini4", "Small Car", "car compact car vehicle city car"),
    "offroad": ("veh_suv3", "Off Road Car", "car off road adventure roof rack"),
    "wagon": ("veh_wagon2", "Station Wagon", "car station wagon family car vehicle"),
    "van": ("veh_truck1", "Delivery Van", "delivery van shipping cargo logistics"),
    "pickup": ("veh_truck5", "Pickup Truck", "pickup truck vehicle farm"),
    "container": ("obj_container4", "Shipping Container", "shipping container cargo freight logistics"),
    "christmas": ("obj_christmas1", "Christmas Tree", "christmas tree christmas holiday baubles winter"),
    "pumpkin": ("obj_pumpkin", "Halloween Pumpkin", "pumpkin halloween jack o lantern october"),
    "campfire": ("obj_campfire", "Campfire", "campfire fire camping outdoor"),
    "fountain": ("obj_fountain", "Fountain", "fountain water park plaza"),
    "pergola": ("obj_trellis", "Garden Pergola", "pergola garden trellis wedding ivy"),
    "monkeybars": ("obj_playgrnd1", "Monkey Bars", "playground monkey bars climbing park"),
    "seesaw": ("obj_playgrnd3", "Seesaw", "playground seesaw park childhood"),
    "roundabout": ("obj_playgrnd5", "Merry Go Round", "playground merry go round roundabout park"),
    "picnic": ("obj_table3", "Picnic Table", "picnic table park camping bench"),
    "bench": ("obj_bench1", "Park Bench", "bench park seat city"),
    "busstop": ("obj_busstop", "Bus Stop", "bus stop shelter city street"),
    "hotdogs": ("obj_dogstand", "Hot Dog Stand", "hot dog stand street food umbrella"),
    "boxing": ("obj_boxingring", "Boxing Ring", "boxing ring sport fight arena"),
    "trafficlight": ("obj_trlight2", "Traffic Light", "traffic light street road signal"),
    "appletree": ("obj_tree3", "Apple Tree", "apple tree tree fruit orchard"),
    "autumntree": ("obj_tree2a", "Autumn Tree", "tree autumn fall season"),
    "bear": ("mob_bear", "Brown Bear", "bear brown bear animal wildlife forest"),
    "cat": ("mob_cat3", "Cat", "cat kitten pet animal"),
    "dog": ("mob_dog2", "Dog", "dog puppy pet animal"),
    "penguin": ("mob_penguin", "Penguin", "penguin animal bird antarctic winter"),
    "saucer": ("alien_saucer1a", "Flying Saucer", "flying saucer ufo spaceship alien space"),
}
PIX = {
    "castle": ("CU2/Castle", "Castle", "castle fortress medieval tower kingdom"),
    "city": ("CU2/City", "Office Towers", "city office towers skyscraper downtown"),
    "farm": ("CU2/Farm", "Farm", "farm barn field agriculture countryside"),
    "factory": ("CU2/Factory", "Factory", "factory industry chimney manufacturing"),
    "airport": ("CU2/Airport", "Airport", "airport airfield plane travel"),
    "harbor": ("CU2/Dock", "Harbor", "harbor dock warehouse port sea"),
    "mansion": ("CU2/Estate", "Mansion", "mansion estate house manor"),
    "hospital": ("CU2/Hospital", "Hospital", "hospital clinic healthcare building"),
    "ship": ("CU2/Boat", "Ship", "ship boat sea sailing"),
    "forest": ("CU2/Terrain/Forest", "Forest", "forest trees woods nature"),
    "beetle": ("Beetle", "Beetle", "beetle insect bug nature"),
}


def standard():
    """The colours of a .vox file that brings none of its own."""
    L, R = (255, 204, 153, 102, 51, 0), (238, 221, 187, 170, 136, 119, 85, 68, 34, 17)
    P = [(r, g, b) for r in L for g in L for b in L][:-1]
    return P + [(v, 0, 0) for v in R] + [(0, v, 0) for v in R] + [(0, 0, v) for v in R] + [(v, v, v) for v in R] + [(0, 0, 0)]


def read(path):
    b = open(path, "rb").read()
    assert b[:4] == b"VOX ", path
    i, pal, cells = 20, standard(), {}
    while i + 12 <= len(b):
        k, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        d = b[i + 12:i + 12 + n]
        if k == b"XYZI" and not cells:
            for q in range(struct.unpack("<I", d[:4])[0]):
                x, y, z, c = d[4 + 4 * q:8 + 4 * q]
                cells[x, y, z] = c
        if k == b"RGBA":
            pal = [tuple(d[4 * q:4 * q + 3]) for q in range(256)]
        i += 12 + n
    many = {}
    for c in cells.values():
        many[pal[c - 1]] = many.get(pal[c - 1], 0) + 1
    keep, to = [], {}
    for c in sorted(many, key=lambda c: (-many[c], c)):                       # shades that are nearly the same become one brick colour
        near = next((k for k in keep if sum(abs(a - b) for a, b in zip(c, k)) < 42), None)
        to[c] = near or c
        if near is None:
            keep.append(c)
    x0, y1, z0 = min(c[0] for c in cells), max(c[1] for c in cells), min(c[2] for c in cells)
    vox = {(x - x0, y1 - y, z - z0): keep.index(to[pal[c - 1]]) + 1 for (x, y, z), c in cells.items()}
    six = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    vox = {(x, y, z): c for (x, y, z), c in vox.items() if not all((x + a, y + b, z + e) in vox for a, b, e in six)}      # what nobody can see
    size = [max(c[i] for c in vox) + 1 for i in range(3)]
    grid = bytes(vox.get((x, y, z), 0) for z in range(size[2]) for y in range(size[1]) for x in range(size[0]))
    return size, ["#%02X%02X%02X" % c for c in keep], base64.b85encode(zlib.compress(grid, 9)).decode()


def main(mike, pix):
    rows = []
    for who, L, path in (("mike", MIKE, lambda f: os.path.join(mike, "vox", f + ".vox")),
                         ("pix", PIX, lambda f: os.path.join(pix, "PixVoxelAssets", "PixVoxelAssets", f + ("_Huge_W" if "Terrain" in f else "_Large_W") + ".vox"))):
        for key, (f, name, words) in L.items():
            size, cols, data = read(path(f))
            rows.append(f'    "{key}": ("{who}", "{f}", {size}, {cols!r},\n        {data!r}),\n')
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vsg", "brickfree_data.py")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write('"""Free voxel models, made by tools/make_brick_free.py. NOT the work of this app\'s makers:\n'
                 'mike  Mini Mike\'s Metro Minis by Mike Judge, https://github.com/mikelovesrobots/mmmm\n'
                 '      CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ - changed: colours merged, hidden cubes left out, rebuilt from toy bricks\n'
                 'pix   PixVoxelAssets by Tommy Ettinger, https://github.com/tommyettinger/PixVoxelAssets\n'
                 '      CC0 1.0, https://creativecommons.org/publicdomain/zero/1.0/\n'
                 'key: (whose, file, size, colours, cubes)"""\nMODELS = {\n' + "".join(rows) + "}\n")
    print(len(rows), "models", os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
