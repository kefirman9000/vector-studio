"""Ideas: ready-made recipes for subjects that sell well on vector stock, plus seasonal picks from the
make-ahead calendar. Each recipe is a partial set of settings the app loads with one click."""
import datetime

from . import seasons

# name, why it sells, settings
EVERGREEN = [
    ("Summer travel and beach", "Travel graphics sell from spring through summer for agencies, hotels and social posts.",
     {"category": "Travel & summer", "styles": ["doodles", "beach", "balloons"]}),
    ("Sports and fitness", "Gyms, coaches and sports clubs buy ball and fitness doodles all year.",
     {"category": "Sports & fitness", "styles": ["balls", "fitness", "track"]}),
    ("Beauty and spa", "Salons, cosmetics brands and wellness blogs buy makeup and spa visuals.",
     {"category": "Beauty & spa", "styles": ["makeup", "spa"]}),
    ("Tools and construction", "DIY, repair and 'under construction' pages are steady sellers.",
     {"category": "Tools & construction", "styles": ["tools", "construction", "blueprint"]}),
    ("Video games and arcade", "Shutterstock asks for gaming content: controllers, pixel art and arcade posters.",
     {"category": "Video games", "styles": ["controllers", "pixels", "arcade"]}),
    ("World cultures", "Shutterstock's briefs ask for regional content: Islamic patterns, papel picado, rangoli, Japanese motifs.",
     {"category": "World cultures", "styles": ["islamic", "papel", "rangoli", "asanoha"]}),
    ("Kawaii emotions", "Cute characters with emotions are among Adobe's showcased vector sets.",
     {"category": "Kawaii", "styles": ["emotions", "tossed"]}),
    ("Marble and wood textures", "Organic textures are bought for packaging, interiors and social media.",
     {"category": "Textures", "styles": ["marble", "wood", "speckle"]}),
    ("Retro groovy and love", "70s groovy backgrounds and doodle hearts sell for posters, cards and Valentine's.",
     {"category": "Retro & love", "styles": ["groovy", "hearts", "loveletters"]}),
    ("3D wave grid", "Wireframe ripple surfaces are a popular tech and science backdrop.",
     {"category": "Tech & digital", "styles": ["wavegrid"]}),
    ("Green energy and eco", "Sustainability visuals sell year-round and spike around Earth Day.",
     {"category": "Eco & green energy", "styles": ["energy", "planet", "doodles"]}),
    ("Food and cafe backgrounds", "Menus, packaging and food blogs buy food doodles constantly.",
     {"category": "Food & drink", "styles": ["doodles", "coffee", "sweets"]}),
    ("Botanical and boho frames", "Botanical line art and boho arches sell for weddings, invitations and social posts.",
     {"category": "Botanical", "styles": ["branches", "arch", "monstera"]}),
    ("Back to school", "School graphics peak from June to September for flyers and sales.",
     {"category": "Back to school", "styles": ["supplies", "chalkboard", "blocks"]}),
    ("Music backgrounds", "Notes, sound waves and vinyl suit events, podcasts and music lessons.",
     {"category": "Music", "styles": ["notes", "equalizer", "vinyl"]}),
    ("Cute kids: dinos, space, ocean", "Nursery decor, party supplies and kids' apps buy cute characters.",
     {"category": "Kids", "styles": ["dinos", "space", "ocean"]}),
    ("AI brain and robots", "AI is one of the fastest-growing stock searches: brains, chips and friendly bots.",
     {"category": "AI & futuristic", "styles": ["brain", "chip", "robot"]}),
    ("DNA and medical science", "Science and healthcare backgrounds sell to clinics, labs, pharma and schools.",
     {"category": "Medical & science", "styles": ["dna", "molecules", "heartbeat"]}),
    ("Dotted world maps", "World maps are bought for business decks, travel and logistics sites.",
     {"category": "World maps", "styles": ["dotmap", "connections", "globe"]}),
    ("Country and state maps", "USA state maps and detailed regional maps sell year-round to schools, news and travel.",
     {"category": "World maps", "styles": ["states", "region", "detailed"]}),
    ("Subway and city maps", "Transit and city street maps are used for travel, delivery, navigation and real estate.",
     {"category": "World maps", "styles": ["subway", "citymap"]}),
    ("Sale banners and price tags", "Retailers buy sale graphics all year, and heavily before Black Friday.",
     {"category": "Sale banners & tags", "styles": ["banner", "stickers", "tags"]}),
    ("Stock market charts", "Trading and investing visuals are bought constantly by finance blogs, banks and crypto apps.",
     {"category": "Finance & business", "styles": ["candles", "linechart"]}),
    ("Business growth and savings", "Rising bars and coin stacks illustrate success, profit, pensions and budgeting.",
     {"category": "Finance & business", "styles": ["growth", "coins"]}),
    ("Blockchain and crypto", "Blockchain cubes are a go-to for crypto, fintech and web3 articles.",
     {"category": "Finance & business", "styles": ["blockchain"]}),
    ("Cyber security shield", "Shield-and-padlock art is one of the most bought security images.",
     {"category": "Cybersecurity", "styles": ["shield", "securenet"]}),
    ("Hacker code and scans", "Binary code, fingerprint scans and radars headline every data-breach story.",
     {"category": "Cybersecurity", "styles": ["binary", "fingerprint", "radar", "hexgrid"]}),
    ("Cybersecurity icons", "Security icons sell to IT companies, VPN and antivirus apps.",
     {"category": "Icon sets", "styles": ["line", "duotone"], "params": {"theme": "cybersecurity"}}),
    ("Money and banking icons", "Payments, savings and banking icons are steady sellers for fintech apps.",
     {"category": "Icon sets", "styles": ["line", "circle"], "params": {"theme": "money and banking"}}),
    ("Pastel ditsy florals", "Seamless florals are perennial best sellers for fabric, wrapping paper and stationery.",
     {"category": "Seamless patterns", "styles": ["floral"], "mood": "pastel"}),
    ("Dark circuit-board tech", "Tech and AI visuals are in constant demand for websites, decks and ads.",
     {"category": "Tech & digital", "styles": ["circuit"], "params": {"background": "dark"}}),
    ("Network plexus for AI & data", "Connected-dots backgrounds illustrate AI, blockchain and big data.",
     {"category": "Tech & digital", "styles": ["network", "dotwave"]}),
    ("Flowing digital wave lines", "Line-art waves are a go-to for tech and finance headers.",
     {"category": "Tech & digital", "styles": ["datawave"]}),
    ("Synthwave retro grid", "80s retrofuturism stays popular for music, gaming and events.",
     {"category": "Tech & digital", "styles": ["synthwave"]}),
    ("Business step infographics", "Infographic templates are bought for presentations and reports.",
     {"category": "Infographic elements", "styles": ["steps", "options"]}),
    ("Timelines and roadmaps", "Roadmaps and timelines are staple slide elements.",
     {"category": "Infographic elements", "styles": ["timeline"]}),
    ("Dashboard chart sets", "Chart sets serve finance, SaaS and report designers.",
     {"category": "Infographic elements", "styles": ["charts", "circular"]}),
    ("Business & finance line icons", "Icon sets are among the most downloaded vector assets.",
     {"category": "Icon sets", "styles": ["line", "ring"], "params": {"theme": "finance"}}),
    ("AI & data icons", "AI-themed icons are a fast-growing search.",
     {"category": "Icon sets", "styles": ["line", "circle"], "params": {"theme": "ai and data"}}),
    ("Healthcare icons", "Medical and wellness icons sell steadily to clinics and apps.",
     {"category": "Icon sets", "styles": ["line", "duotone"], "params": {"theme": "health"}}),
    ("Real estate icons", "Property icons are bought by agents and listing sites.",
     {"category": "Icon sets", "styles": ["square", "line"], "params": {"theme": "real estate"}}),
    ("Boho organic shapes", "Boho blobs, arches and leaves are a strong social-media trend.",
     {"category": "Abstract backgrounds", "styles": ["blobs"], "mood": "earthy"}),
    ("Memphis 80s/90s", "Memphis shapes suit playful brands, kids' products and events.",
     {"category": "Abstract backgrounds", "styles": ["memphis"], "mood": "bold"}),
    ("Retro 70s rainbow arcs", "Groovy rainbows are popular for kids, boho and retro designs.",
     {"category": "Abstract backgrounds", "styles": ["arcs"], "mood": "vintage"}),
    ("Layered mountain landscapes", "Minimal landscapes sell for travel, outdoor and wall art.",
     {"category": "Abstract backgrounds", "styles": ["landscape"]}),
    ("Topographic maps", "Contour lines are used for outdoor, adventure and abstract backdrops.",
     {"category": "Abstract backgrounds", "styles": ["topo"], "mood": "monochrome"}),
    ("Gingham, plaid & argyle", "Classic textile checks for fabric, picnic and autumn designs.",
     {"category": "Seamless patterns", "styles": ["gingham", "plaid", "argyle"]}),
    ("Elegant invitation frames", "Decorative frames serve weddings, certificates and invitations.",
     {"category": "Badges, frames, dividers", "styles": ["frame"], "mood": "luxury"}),
    ("Blank labels and badges", "Blank tags, banners and badges are templates designers reuse.",
     {"category": "Badges, frames, dividers", "styles": ["labels", "badges"]}),
    ("Party confetti", "Celebration backgrounds sell all year for birthdays and events.",
     {"category": "Abstract backgrounds", "styles": ["confetti", "bokeh"], "mood": "bold"}),
    ("Single icons from every sheet", "Each icon is also sold on its own - turn on single icons in Sites & output.",
     {"category": "Icon sets", "styles": ["line", "circle", "ring"], "params": {"theme": "web essentials"}}),
    ("Arrows and UI icons", "Interface icons are bought by app and web designers every day.",
     {"category": "Icon sets", "styles": ["line", "ring"], "params": {"theme": "arrows and ui"}}),
    ("Cute animal patterns", "Kids, nursery and baby products need cute repeat patterns.",
     {"category": "Seamless patterns", "styles": ["animals"], "mood": "pastel"}),
    ("Mandalas", "Mandalas sell for yoga, wellness, coloring and decor.",
     {"category": "Badges, frames, dividers", "styles": ["mandala"]}),
    ("Floral wedding frames", "Wedding and invitation frames with flowers are steady sellers.",
     {"category": "Badges, frames, dividers", "styles": ["floralframe"], "mood": "pastel"}),
    ("Blueprint grid paper", "Grid and blueprint textures suit engineering, education and planning.",
     {"category": "Abstract backgrounds", "styles": ["gridpaper"]}),
]


def seasonal(month=None, lo=None, hi=None):
    """Recipes for the seasons the calendar says to make now."""
    month = month or datetime.date.today().month
    out = []

    def months_ahead(key):
        return min((m - month) % 12 for m in seasons.SEASONS[key]["peak"])
    for key in sorted(seasons.make_now(month, lo, hi), key=months_ahead):
        lab = seasons.SEASONS[key]["label"]
        out.append((f"{lab}: seamless patterns", f"{lab} is coming up; stock buyers shop months ahead.",
                    {"category": "Seamless patterns", "styles": ["scatter"], "season": key}))
        out.append((f"{lab}: backgrounds with copy space", f"Banners and cards for {lab}.",
                    {"category": "Abstract backgrounds", "styles": ["festive"], "season": key}))
        out.append((f"{lab}: icon set", f"{lab} icons for web and print.",
                    {"category": "Icon sets", "styles": ["line", "circle"], "season": key}))
    return out


def all_ideas(month=None, lo=None, hi=None):
    return [("Coming up", r) for r in seasonal(month, lo, hi)] + [("Evergreen best sellers", r) for r in EVERGREEN]
