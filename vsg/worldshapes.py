"""Country outlines for world maps: Natural Earth 1:110m (public domain, naturalearthdata.com),
simplified to ~0.1 degree. Antarctica left out. Coordinates are (lon, lat) in degrees."""
import base64
import struct
import zlib

_META = """FJI|Oceania|Fiji|5,9
TZA|Africa|Tanzania|28
ESH|Africa|W. Sahara|22
CAN|North America|Canada|202,7,8,6,6,6,8,22,7,6,29,17,63,10,7,8,8,13,12,20,35,15,6,13,19,49,8,8,6,8
USA|North America|United States of America|150,7,4,5,4,6,7,108,7
KAZ|Asia|Kazakhstan|103
UZB|Asia|Uzbekistan|44
PNG|Oceania|Papua New Guinea|27,10,17,9
IDN|Asia|Indonesia|34,7,6,37,7,6,13,42,6,8,8,19,25
ARG|South America|Argentina|9,99
CHL|South America|Chile|13,81
COD|Africa|Dem. Rep. Congo|80
SOM|Africa|Somalia|16
KEN|Africa|Kenya|27
SDN|Africa|Sudan|61
TCD|Africa|Chad|44
HTI|North America|Haiti|16
DOM|North America|Dominican Rep.|20
RUS|Europe|Russia|5,395,11,6,9,6,7,10,7,23,19,22,5
BHS|North America|Bahamas|5,6,8
FLK|South America|Falkland Is.|10
NOR|Europe|Norway|17,43,11,8
GRL|North America|Greenland|105
ATF|Seven seas (open ocean)|Fr. S. Antarctic Lands|7
TLS|Asia|Timor-Leste|7
ZAF|Africa|South Africa|56,10
LSO|Africa|Lesotho|10
MEX|North America|Mexico|100
URY|South America|Uruguay|16
BRA|South America|Brazil|155
BOL|South America|Bolivia|48
PER|South America|Peru|62
COL|South America|Colombia|75
PAN|North America|Panama|35
CRI|North America|Costa Rica|23
NIC|North America|Nicaragua|24
HND|North America|Honduras|23
SLV|North America|El Salvador|8
GTM|North America|Guatemala|18
BLZ|North America|Belize|9
VEN|South America|Venezuela|71
GUY|South America|Guyana|32
SUR|South America|Suriname|20
FRA|Europe|France|14,45,7
ECU|South America|Ecuador|28
PRI|North America|Puerto Rico|6
JAM|North America|Jamaica|9
CUB|North America|Cuba|30
ZWE|Africa|Zimbabwe|20
BWA|Africa|Botswana|29
NAM|Africa|Namibia|30
SEN|Africa|Senegal|26
MLI|Africa|Mali|51
MRT|Africa|Mauritania|31
BEN|Africa|Benin|20
NER|Africa|Niger|48
NGA|Africa|Nigeria|39
CMR|Africa|Cameroon|35
TGO|Africa|Togo|16
GHA|Africa|Ghana|16
CIV|Africa|Cote d'Ivoire|29
GIN|Africa|Guinea|36
GNB|Africa|Guinea-Bissau|9
LBR|Africa|Liberia|16
SLE|Africa|Sierra Leone|12
BFA|Africa|Burkina Faso|29
CAF|Africa|Central African Rep.|40
COG|Africa|Congo|36
GAB|Africa|Gabon|20
GNQ|Africa|Eq. Guinea|6
ZMB|Africa|Zambia|42
MWI|Africa|Malawi|23
MOZ|Africa|Mozambique|52
SWZ|Africa|eSwatini|8
AGO|Africa|Angola|7,42
BDI|Africa|Burundi|9
ISR|Asia|Israel|15
LBN|Asia|Lebanon|8
MDG|Africa|Madagascar|32
PSE|Asia|Palestine|8
GMB|Africa|Gambia|11
TUN|Africa|Tunisia|26
DZA|Africa|Algeria|44
JOR|Asia|Jordan|14
ARE|Asia|United Arab Emirates|16
QAT|Asia|Qatar|9
KWT|Asia|Kuwait|7
IRQ|Asia|Iraq|27
OMN|Asia|Oman|29,5
VUT|Oceania|Vanuatu|5,5
KHM|Asia|Cambodia|16
THA|Asia|Thailand|54
LAO|Asia|Laos|34
MMR|Asia|Myanmar|58
VNM|Asia|Vietnam|38
PRK|Asia|North Korea|30
KOR|Asia|South Korea|17
MNG|Asia|Mongolia|60
IND|Asia|India|110
BGD|Asia|Bangladesh|30
BTN|Asia|Bhutan|11
NPL|Asia|Nepal|13
PAK|Asia|Pakistan|55
AFG|Asia|Afghanistan|54
TJK|Asia|Tajikistan|35
KGZ|Asia|Kyrgyzstan|32
TKM|Asia|Turkmenistan|46
IRN|Asia|Iran|62
SYR|Asia|Syria|19
ARM|Asia|Armenia|14
SWE|Europe|Sweden|34
BLR|Europe|Belarus|29
UKR|Europe|Ukraine|67
POL|Europe|Poland|34
AUT|Europe|Austria|27
HUN|Europe|Hungary|18
MDA|Europe|Moldova|14
ROU|Europe|Romania|28
LTU|Europe|Lithuania|16
LVA|Europe|Latvia|18
EST|Europe|Estonia|14
DEU|Europe|Germany|45
BGR|Europe|Bulgaria|22
GRC|Europe|Greece|10,33
TUR|Asia|Turkey|46,12
ALB|Europe|Albania|15
HRV|Europe|Croatia|31
CHE|Europe|Switzerland|19
LUX|Europe|Luxembourg|6
BEL|Europe|Belgium|11
NLD|Europe|Netherlands|13
PRT|Europe|Portugal|23
ESP|Europe|Spain|37
IRL|Europe|Ireland|11
NCL|Oceania|New Caledonia|8
SLB|Oceania|Solomon Is.|5,6,6,5,6
NZL|Oceania|New Zealand|29,23
AUS|Oceania|Australia|14,150
LKA|Asia|Sri Lanka|8
CHN|Asia|China|9,198
TWN|Asia|Taiwan|8
ITA|Europe|Italy|54,8,10
DNK|Europe|Denmark|16,6
GBR|Europe|United Kingdom|7,41
ISL|Europe|Iceland|18
AZE|Asia|Azerbaijan|28,5
GEO|Asia|Georgia|18
PHL|Asia|Philippines|6,10,24,6,31,7,13
MYS|Asia|Malaysia|19,32
BRN|Asia|Brunei|6
SVN|Europe|Slovenia|14
FIN|Europe|Finland|34
SVK|Europe|Slovakia|15
CZE|Europe|Czechia|20
ERI|Africa|Eritrea|19
JPN|Asia|Japan|36,14,12
PRY|South America|Paraguay|23
YEM|Asia|Yemen|27
SAU|Asia|Saudi Arabia|50
CYN|Asia|N. Cyprus|7
CYP|Asia|Cyprus|6
MAR|Africa|Morocco|45
EGY|Africa|Egypt|27
LBY|Africa|Libya|42
ETH|Africa|Ethiopia|44
DJI|Africa|Djibouti|12
SOL|Africa|Somaliland|10
UGA|Africa|Uganda|17
RWA|Africa|Rwanda|10
BIH|Europe|Bosnia and Herz.|14
MKD|Europe|North Macedonia|8
SRB|Europe|Serbia|30
MNE|Europe|Montenegro|10
-99|Europe|Kosovo|8
TTO|North America|Trinidad and Tobago|6
SSD|Africa|S. Sudan|48"""
_DATA = (
    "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"
    "tg+hXRinaRrBrQ/QeK2P1k3rqHXVOs+y+WmILYuyYCdiq4XlKx1Kj9Kl9M0N81UMaVBalCalTWlUWjWf5lc8vZD+b1spTKttoPOh"
    "zos6P+o8qfPl6bfzp86jOp/qvKrzq86zOk51vOq41fGr41jHs845OvfoHKR9Rtte21TbVttY21rLUxsptZV6DbsptZ9SOyq1p1K7"
    "KrWvUjsrtbdaQ9noP/T/mZj5p2A86PjQcaLjZRjGgo4dtZ2Z+taWRm1q1LZGbWzU1kZtbtT2Rm1w1BZHbXLUVkltltR2KYY8MeSJ"
    "YLeXALux5FwspE3LVZsvtf1SGzC1BVObMLUNUxsxtRVTmzG1HVMbMrUl6wrOtUd4K9S0PV1Ea14HJ28j/AFWvdt2EN3CKvsMa3cc"
    "VkfCGE8MDiYFB5Ng5kmBuSdNOO51/Gtdtc5ad6WlNf57ADSt5tG8b3DEhTgVd8+3ZWmZWrbSoLT8SPdsTbRefbRUa4xUxaVzS+sQ"
    "EpGG1wM+DVObPX2roAJeD/iOx9hvYZNXEfZ65bkb9kftEf4nbPt+C/dOuofSvZTuqXRvpXss3d+8wv5D9xy3qQps9eoD/sb/3/YR"
    "7PjUnk/t+tS+T+381N5P7f7U/k/tANUeUO0C1T5Q7QTVXvCN3eCM0I4wK8+3/0ejvqug7yu8eWehN9y/bD1AQ25rf2aMQOzrGnJ9"
    "+yPXtDX5R1sLYdX5d/s9twrronXSumkdta5aZ8Wr+PT9Bn3HoT3iOvJQ2w2gbzvoGw+jeCRs4drYsdzCDgP+gdg7tuPKti6XsHWw"
    "p2vAeexP2M81BvzEqeC+axtxMtCRCGWK/Qq6ja85FpTjuFCfoXqNUthbqu5D9566B9W9qO5JdW+qe1TlufJeadc6aF20Tlo3raPW"
    "VeusdVceKC/e8GSwVfyqP1E9iupTVK+i+hXVs2ic2kKqTaTaRqqNpPZh7csarnaTaj+pdpRqT6l2lWpfqXaWam+pdpdqf6l2mGqP"
    "qXaZap+pdppqr6l2m2q/qW3/mP4J+8G5EOqH/UP3p7pP1f2q7lt1/6r7WN3P/onZsCP9bv/GDgv6UNsffaY/dk7dMeP1wuz4N8rs"
    "SFtCGt+8oXExfFMjewiXQrvKXHzN5sHbGhr/M3/NjbgsN+AvYeNVGm4puJ9yPYZlIH8C+B/8ObkGF+Pa+K/P33ITrsiaT139b8RV"
    "uSlifwO05B+4GX8fxj3invYFeP4S7RTlpvY1N4K/gX3GTewT+J9hfMD6wj7i6hY3M+0pjmd3MuH0GLFLcM5Ygr6yFP1mFee1G7gU"
    "wssBvrfr0caH+Cd7AW17mf+wl9Bvr3E7e5u74JTZ097HCyFattKv9dD6vKlX6bCeWl+N0/1347f7cd2X6/683dv9uu7bdf+u+3hN"
    "V58+5jqwnKxAFXEWro5zdB2uRo34e1hhVoNFZn1qy01gndmEWnFLWG22QlhzxDWHdWYL+pl/o7qwrqwBK8vv8Y8eCzx/hJaZZbkx"
    "rDAbwwJWy9A98lzMHvoiyn6bF/vlArBcLcLn7aewXi0JS9MysJD9Ai+ifI1zdjl+iF5/F6PrOVrS2l84GbXEGbo1VpFWXBp0KG1v"
    "aGwU0qy0ax20Lj9RDlh+JuB65HEjCqgRRbFLfI6d0kusWE/CPaXuLXWPqXtNPWfoeUPPHXr+UFqVl9oXfucvYEtYifvx59wGvO3M"
    "BWB/mBf2h3nQHz4A73OE/Uj7k+Zx5SlF5BngMSWFP4M8oQLicSFYAxSWKH0M+Ajx+RGeRx4B7lEOuULxobHXvD6/phhb2Py6sEr0"
    "gE8AeDREXkKi8DKMv4zyr/P7sJjJCFuarLCYyQYbmnys4Uqn0juea/K/3JgnoffOh8XjKm4Ly8k2vJn/hNVkUz6A2h1EL9/NdfBf"
    "Df/lgeNLWE2WBN6iwKVQAHY4eULcWsYm1Hc6xstI9DctJxcsWbQOWhetk9ZN61gM9SiF8G/lPqwWrtEPqN8PconKyX4qKwfoc9lL"
    "ZWQDfQooKrA1lWWUD5BbFgPm0wcyj94HvCuzwZeN4M9uxJ8nLU/5qPwsDMuGIhIv5Gu/SEM7JFLHDsQbP/0iP1r97xVpZHtEWtq+"
    "kV9tf/j1X9yOZJ0+FHGH0LvuP5TBHUofuAMptzucCiKssNuXCrmdKKv7J+VwWyK+BdI1o0Ruc9K8ml7zaX7Fo2FRpys9BjzF/x3A"
    "bacTXXYaA+rSLcADpzzivqTXzhdknFIU55Sg505xegb/Pedz5ClDN5yydM0pR2ecanTKqUQn4Z51sD922gNPN7oE65OTsDI544yj"
    "C840OuispqPOWqTdQRedncCxH+XswZ2WbfQC8BTxz5xFKG8FkbsM9MIW111Fyd2VlMZdSGndGZTZnUiZ3BFhnbTuygPlhf5ruMZr"
    "Ok2v+TS/4lF8ilfxazlanpar5Ssdz2El8sI5jnoeB28uUQDrkfjuYUoJSOvuohTudkrmbqH33HX0oTuLCriTwfexIQ2aX+uj9dL6"
    "aT21vlpvrb/yQfmhfFH+nHF+pfNOGzrt/AV/Tzrh9KPDzlTc9ZmLuz6TaKEzhZY4C2iRs5JmO1tpLvBOh7XLRFizTIClz2QH52Dn"
    "PM0AndOdazQTFjEznSe0wHlES2HdstTxabXj8ionIW933uF9TjIANP9OGtjevcfHACfxf855F+DwESeG8h/ROeC44EAuBkuZy84F"
    "uu+cBl/OhrzROmqf0r6lfUz7mvY57Xtv+uDYkCfKG+WR8kp5prxTHiovlaeOe41Sudcpo3sXOG5SHvg/dC/SR+5ZKu6exv8hyubu"
    "pCzuJuCdTZ+4U6mMO46+dPtQWbct5XebgoYfgLcuymkU0pTemxPaPqb1cD/WmwIYxxFvOMfcIRzn9mPH64EpqRu/cv/mZ25Hfuh2"
    "4DtuJ74B9zrcS24XuD35mtuLb7oD+Jw7FP7RSDeBX7jTYBc5GfknM3szODnKSuktZC1T8Sg+xav4tZzEXjtO5v0OaMyJvPoIrwca"
    "avETtyY/duvxU/dnfuC2At7WYf6WzoPQ9lFtINUWUm0i1TZSbSTVVlJtJtV2Um0o1ZZSbSrVtlJtLNXWUm0u1fZSbTDVFlNtMt/Y"
    "Zl7h3u4FHuhe4lFwJ+F/JtyF7knGvToeDRjqHuZ+7h7u4O7gVu5mru9u41ruBv7RXcGV3QVc1p3LRQDZ3Zmc3p3CqdzpnAAQh7vO"
    "j53/+BrcbXA3Okt4jbOWlznrGf2VBzs7eICzh4c4J7ivc4E7OFf4d+dmWFftf9oPtT9qv9T+qf1U+6v2W+2/2o+1P2u/1v6t/Vz7"
    "+zjnPo0BjEL4Pw52bEgzBjDRiaOejqEewNEV0M6Jz20cQbk+/eFEqbXzgto7T6kt8nZEv+7gnKEmGEdNMJ4aOnupKuaBrx3cAYAl"
    "XVFnFqzJJsNCbgzcHrAu6wBoSumcX2A9V5/SYm5M5tSCBVlViudUpkBq0QtpTQ/kb7otw+mSTCHYhtNJWLPtlsO0BRaTy+UCrcZa"
    "sgJWlPNgVbdYnsPC7Tltx/q4CevARknAqyQJ7h+nxT3kNHwblvq3Ybn/BJb8d+QbviI1cKe8Dr+UWsxOHdi/NuJUTg1O6XzHaZ3y"
    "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"
    "7+mrLFdluirbVRmvynpV5quyX5UBqyxYZcIqG972VlasMmOVHasMWWXJKlNW2bLKmFXWrDJnlT2rDFpl0SqTVtm0yqhVVq0ya5Vd"
    "qwx75luZ9qi3Mm6VdavMW2Xf+j6BvlOg7xXouwX6foG+Y6DvGei7Bjvd1OEbB/rWgb55oG8f6BsI+haCvomgbyPoGwn6VoK+maBv"
    "J+gbCvqWgr6poG8r6BsL6UN4ow9QvYDqB1RPoPoC1Ruo/kB1CQfcQbwDeoh1bm/eDP3CRugldroj4R/H8xE/y+3PExE/BjqISdBF"
    "zIROYqbbDnX9k1fDv8Vtz7sBe6AzWAfdwUq3GeIa8xzoE5ZCr7DSrcTb3JKAIrzBLcSb3Hwo70PkS4/06Xi6+wJvB16nztC9tIOu"
    "pY2LHZx7AW8NnkY/OEmV3X30LeAb9yjck1TSPRPqYlQno7oZ1dGorkZ1Nqq7UR2O6shUV6Y6M9URqa5IdUaqO1IdkuqSVKekuiXV"
    "MamuSXVOqntSmbLKllXGrLJmlTmr7FlluMPeynRVtqsyXpVXq5xW5bUqt1X5bRnk+5+TL5Tnqrxb5d4q/1Y5uMrDVS6u8nGVgaos"
    "VGWiKuNTWZ/K/FT2p/I2lbup/O3+W1mcyuRUNqcyOpXVqcxOx8RW9zmtcs/jzUPc53Tvw/+CNrmGtrtxpHFN355N9YyqZ1U9sw7A"
    "nqo/9lEDsf/qib1XJ5zdOuFM1xV2+32xpx+E/cAY7PUnA6ZhnziZJuNsPRJ7u+G8ioZgrzcC58+RPAP++TSA/6Pe2Lf14qnUGfu4"
    "Tkiv/j7Y//2Ds89EnHkmofw5OPMsgM3DKq6FM6TeD9B7AnpfQO8N6P0BvUeg9wl0X6f7O93n6X5P9326/9N9oO4HtU4j8erWBJwB"
    "xmLvPw62C2Ngy9CZ/kIduoRxNXCGqIuyf8LZoSHODHUBNUFnNbjVQPv32N9omkZvz0t6bqoCzXsVKgL/J/IjNOnNoVFvBvcXKo63"
    "AoriHFVEfsUZsynOmA2QVvN2xv/flFc6AEdLyI9aQGuvYVvDfU/Gt/uenLLB5pJd8Gv4FZtartkMch7/h+0HcgDxR2weOWg/kt02"
    "N6CQbLPFZKf9HGHlBbaccsp+JvdtGblriyN/frlnP5YXyP//ijrbGKuKOw7PHOZg3wPV2BBJjMSkhmpTiKCFLdgFXFzddQOCDaCi"
    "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"
)
_cache = None


def countries():
    """[(iso, continent, name, [ring, ...])], ring = [(lon, lat), ...]."""
    global _cache
    if _cache is None:
        raw = zlib.decompress(base64.b64decode("".join(_DATA)))
        vals = struct.unpack("<%dh" % (len(raw) // 2), raw)
        out, k = [], 0
        for line in _META.splitlines():
            iso, cont, name, lens = line.split("|")
            rings = []
            for n in map(int, lens.split(",")):
                rings.append([(vals[k + 2 * i] / 10, vals[k + 2 * i + 1] / 10) for i in range(n)])
                k += 2 * n
            out.append((iso, cont, name, rings))
        _cache = out
    return _cache


CONTINENTS = ["North America", "South America", "Europe", "Africa", "Asia", "Oceania"]
