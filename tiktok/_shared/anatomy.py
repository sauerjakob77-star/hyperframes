"""Reusable anatomical torso (frontal view, textbook style) for body explainers.

Coordinates: body midline x~570, neck base y~1050, rectum y~2600.
Head is drawn separately (side view) by the video script.
"""

LINE = "#2a1016"

DEFS = '''
  <radialGradient id="an-lung" cx="45%" cy="40%" r="70%"><stop offset="0" stop-color="#f6c2c0" /><stop offset="0.7" stop-color="#e29a9e" /><stop offset="1" stop-color="#c06c78" /></radialGradient>
  <pattern id="an-alv" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="2.6" fill="#b25f6c" opacity="0.35" /><circle cx="11" cy="10" r="2" fill="#fbe0de" opacity="0.4" /></pattern>
  <radialGradient id="an-heart" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#d9474e" /><stop offset="0.65" stop-color="#a5222f" /><stop offset="1" stop-color="#6c0f1b" /></radialGradient>
  <radialGradient id="an-liver" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#a8473a" /><stop offset="0.6" stop-color="#7c2a20" /><stop offset="1" stop-color="#561811" /></radialGradient>
  <radialGradient id="an-stom" cx="60%" cy="35%" r="75%"><stop offset="0" stop-color="#f3bfb3" /><stop offset="0.7" stop-color="#df978c" /><stop offset="1" stop-color="#b96a62" /></radialGradient>
  <linearGradient id="an-dia" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c25563" /><stop offset="1" stop-color="#8e2f3e" /></linearGradient>
  <pattern id="an-panc" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="4" fill="#d9a85c" opacity="0.6" /></pattern>
'''

# viewer-left lung = body's right lung (3 lobes); viewer-right = body's left lung (2 lobes, cardiac notch)
LUNG_R = "M520,1180 Q470,1150 420,1190 Q330,1270 300,1420 Q285,1560 300,1640 Q380,1610 450,1620 Q510,1630 542,1600 L546,1300 Q546,1210 520,1180 Z"
LUNG_L = "M622,1180 Q672,1150 722,1190 Q812,1270 842,1420 Q857,1560 842,1640 Q772,1612 712,1626 Q700,1590 676,1572 Q640,1540 650,1490 Q662,1450 630,1430 L618,1300 Q615,1210 622,1180 Z"
HEART = "M560,1430 Q562,1372 632,1376 Q712,1372 748,1432 Q792,1512 774,1580 Q758,1630 748,1652 Q700,1642 642,1612 Q578,1572 563,1512 Q553,1472 560,1430 Z"
LIVER = "M282,1680 Q420,1640 570,1676 Q640,1688 712,1700 Q660,1760 604,1802 Q520,1880 420,1902 Q330,1914 296,1862 Q270,1780 282,1680 Z"
STOMACH = "M600,1740 Q615,1690 690,1680 Q800,1670 850,1760 Q890,1860 850,1960 Q800,2060 690,2070 Q610,2075 565,2030 L545,2010 L560,1985 Q600,2010 660,2005 Q720,1995 735,1940 Q745,1880 700,1830 Q660,1790 625,1770 Z"
STOMACH_IN = "M632,1748 Q652,1706 700,1703 Q790,1700 826,1770 Q862,1860 830,1946 Q792,2036 695,2046 Q628,2050 592,2016 Q632,2033 682,2029 Q752,2020 766,1946 Q776,1870 722,1815 Q682,1776 642,1762 Z"
DUODENUM = "M552,2010 Q500,2020 495,2070 Q495,2130 560,2140 Q620,2145 640,2120"
SMALL = ("M640,2120 Q700,2170 690,2200 Q660,2230 600,2210 Q530,2185 470,2205 Q410,2230 430,2270 Q460,2300 540,2280 "
         "Q620,2260 700,2275 Q760,2290 740,2330 Q715,2365 640,2345 Q560,2325 490,2345 Q420,2365 435,2400 Q455,2435 540,2420 "
         "Q620,2405 680,2425 Q720,2440 700,2460 Q650,2480 560,2460 Q450,2440 380,2470 L345,2470")
COLON = ("M340,2470 L340,2170 Q340,2120 390,2118 Q570,2150 760,2112 Q812,2105 812,2160 L812,2420 Q812,2480 740,2480 "
         "Q660,2470 620,2500 Q585,2530 585,2600")
# the route food takes after the stomach: pylorus -> duodenum -> small intestine -> large intestine
GUT_ROUTE = ("M780,1985 Q700,2030 600,2010 L552,2010 Q500,2020 495,2070 Q495,2130 560,2140 Q620,2145 640,2120 "
             + SMALL[len("M640,2120 "):] + " " + COLON.replace("M340,2470", "L340,2470"))


def tube(d, outer, fill, width, hi="#ffffff", hi_op=0.35, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{outer}" stroke-width="{width + 10}" stroke-linecap="round" stroke-linejoin="round" />'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" />'
            f'{extra}'
            f'<path d="{d}" fill="none" stroke="{hi}" stroke-width="{max(4, width // 6)}" stroke-linecap="round" stroke-linejoin="round" opacity="{hi_op}" transform="translate(-{width // 5} -{width // 5})" />')


def torso():
    """Everything below the neck that sits behind the food pipe."""
    ribs = "".join(
        f'<path d="M560,{y} C420,{y - 34} 300,{y} 292,{y + 96}" fill="none" stroke="#f3e4d6" stroke-width="11" opacity="0.2" />'
        f'<path d="M580,{y} C720,{y - 34} 840,{y} 848,{y + 96}" fill="none" stroke="#f3e4d6" stroke-width="11" opacity="0.2" />'
        for y in range(1180, 1640, 64))
    bronchi = ('<g fill="none" stroke="#f4d9d3" stroke-linecap="round" opacity="0.75">'
               '<path d="M600,1284 Q560,1310 505,1338" stroke-width="13" /><path d="M640,1284 Q680,1310 712,1338" stroke-width="13" />'
               '<path d="M505,1338 Q440,1360 380,1420 M505,1338 Q470,1420 420,1530 M505,1338 Q500,1450 480,1590 M440,1370 Q400,1330 370,1300" stroke-width="6" />'
               '<path d="M712,1338 Q770,1360 810,1420 M712,1338 Q760,1430 800,1540 M712,1338 Q720,1430 740,1580 M770,1370 Q790,1320 780,1280" stroke-width="6" />'
               '</g>')
    lungs = (f'<path d="{LUNG_R}" fill="url(#an-lung)" stroke="#8e3d4a" stroke-width="5" />'
             f'<path d="{LUNG_L}" fill="url(#an-lung)" stroke="#8e3d4a" stroke-width="5" />'
             f'<path d="{LUNG_R}" fill="url(#an-alv)" /><path d="{LUNG_L}" fill="url(#an-alv)" />'
             '<path d="M300,1420 Q420,1400 546,1432 M332,1296 Q430,1480 472,1626 M824,1320 Q728,1460 694,1624" fill="none" stroke="#8e3d4a" stroke-width="4" opacity="0.7" />'
             + bronchi)
    vessels = ('<path d="M644,1390 Q636,1282 596,1282 Q560,1284 562,1336" fill="none" stroke="#b8323d" stroke-width="34" stroke-linecap="round" />'
               '<path d="M606,1290 L604,1226 M624,1288 L630,1222 M640,1300 L656,1236" stroke="#b8323d" stroke-width="11" stroke-linecap="round" />'
               '<path d="M552,1228 L552,1424" stroke="#5e2440" stroke-width="28" stroke-linecap="round" />'
               '<path d="M672,1392 Q690,1330 730,1320" fill="none" stroke="#c46a6a" stroke-width="24" stroke-linecap="round" />')
    heart = (f'<path d="{HEART}" fill="url(#an-heart)" stroke="#4a0a12" stroke-width="5" />'
             '<path d="M612,1392 Q650,1480 730,1628" fill="none" stroke="#f0cf73" stroke-width="12" stroke-linecap="round" opacity="0.8" />'
             '<path d="M612,1392 Q650,1480 730,1628 M640,1470 Q690,1470 740,1500 M580,1460 Q590,1540 640,1600" fill="none" stroke="#e8505a" stroke-width="4" stroke-linecap="round" />'
             '<ellipse cx="610" cy="1430" rx="26" ry="16" fill="#ffffff" opacity="0.12" />')
    diaphragm = '<path d="M268,1652 Q420,1580 570,1650 Q720,1580 872,1652 L872,1678 Q720,1608 570,1676 Q420,1608 268,1678 Z" fill="url(#an-dia)" stroke="#5e1a26" stroke-width="3" />'
    spleen = '<path d="M850,1700 Q904,1712 908,1792 Q902,1862 858,1872 Q882,1790 850,1700 Z" fill="#5a1a3c" stroke="#330a20" stroke-width="4" />'
    liver = (f'<path d="{LIVER}" fill="url(#an-liver)" stroke="#3e0e09" stroke-width="5" />'
             '<path d="M560,1678 Q540,1760 522,1864" fill="none" stroke="#3e0e09" stroke-width="4" opacity="0.55" />'
             '<ellipse cx="400" cy="1730" rx="80" ry="24" fill="#ffffff" opacity="0.08" transform="rotate(-8 400 1730)" />'
             '<path d="M468,1880 Q500,1868 512,1904 Q508,1946 482,1942 Q458,1922 468,1880 Z" fill="#5f8c3c" stroke="#2f4a1c" stroke-width="3" />')
    pancreas = ('<path d="M560,2050 Q620,2030 700,2045 Q780,2060 850,2030 Q862,2052 842,2076 Q760,2092 690,2082 Q610,2076 566,2082 Z" fill="#e8c27a" stroke="#a8803a" stroke-width="3" />'
                '<path d="M560,2050 Q620,2030 700,2045 Q780,2060 850,2030 Q862,2052 842,2076 Q760,2092 690,2082 Q610,2076 566,2082 Z" fill="url(#an-panc)" />')
    duo = tube(DUODENUM, "#a8706a", "#e3b0a0", 34)
    small = ('<ellipse cx="565" cy="2322" rx="200" ry="160" fill="#a85f66" />'
             + tube(SMALL, "#a0505c", "#e7a4a4", 36, "#fbd6d6", 0.55))
    colon = tube(COLON, "#7c4630", "#d29f7c", 54, "#f1caa8", 0.45,
                 f'<path d="{COLON}" fill="none" stroke="#a87554" stroke-width="54" stroke-dasharray="5 24" />')
    appendix = '<path d="M336,2482 Q318,2522 344,2546" fill="none" stroke="#7c4630" stroke-width="18" stroke-linecap="round" /><path d="M336,2482 Q318,2522 344,2546" fill="none" stroke="#d29f7c" stroke-width="10" stroke-linecap="round" />'
    skin = ('<path d="M470,1050 Q330,1068 232,1108 Q170,1140 176,1240 L200,1700 Q215,1900 250,2150 Q270,2400 300,2640 L840,2640 Q870,2400 890,2150 Q925,1900 940,1700 L964,1240 Q970,1140 908,1108 Q810,1068 650,1050 Z" fill="#e9b98f" stroke="#2a1016" stroke-width="6" />'
            '<path d="M300,1150 Q570,1100 840,1150 L870,1650 Q880,2000 850,2300 L822,2600 L318,2600 L290,2300 Q260,2000 270,1650 Z" fill="#2b0f13" />')
    return (skin + spleen + lungs + vessels + heart + ribs
            + '<rect x="558" y="1160" width="24" height="400" rx="10" fill="#f3e4d6" opacity="0.16" />'
            + diaphragm + liver + pancreas + duo + small + colon + appendix)


def stomach(bubbles=""):
    """Stomach cut open: wall, mucosa with folds (rugae), acid pooled at the bottom."""
    rugae = ('<g fill="none" stroke="#c2606f" stroke-width="5" stroke-linecap="round" opacity="0.9">'
             '<path d="M690,1724 Q760,1780 792,1880" /><path d="M672,1756 Q730,1820 752,1912" /><path d="M806,1770 Q836,1860 806,1960" />'
             '<path d="M720,1716 Q800,1740 818,1820" /><path d="M760,1990 Q720,2028 650,2034" /></g>')
    return (f'<clipPath id="an-stin"><path d="{STOMACH_IN}" /></clipPath>'
            f'<path d="{STOMACH}" fill="url(#an-stom)" stroke="#6e2b2b" stroke-width="6" />'
            f'<path d="{STOMACH_IN}" fill="#8c3644" />' + rugae +
            '<g clip-path="url(#an-stin)"><path d="M560,1952 Q620,1940 680,1952 T800,1952 T920,1952 L920,2110 L560,2110 Z" fill="#c6f24e" opacity="0.72" />'
            + bubbles + '</g>')
