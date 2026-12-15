"""Isle Rugen places and military sites. Coordinates are km from the terrain grid's
top-left corner (terrain.py: 20 m per pixel). Map frame shows x 4-54, y 4-54 km."""

# name, (x, y), kind (city/town/village), label side, source
TOWNS = [
    ('City Rügen', (27.6, 42.6), 'city', 'r', 'lore'),
    ('Binz', (25.0, 14.4), 'town', 'l', 'lore'),
    ('Bergen', (27.6, 29.6), 'town', 'r', 'new'),
    ('Sassnitz', (44.0, 24.6), 'town', 'l', 'new'),
    ('Sellin', (44.6, 33.4), 'village', 'l', 'new'),
    ('Göhren', (40.8, 46.2), 'village', 'l', 'new'),
    ('Putbus', (21.4, 45.2), 'village', 'l', 'new'),
    ('Lauterbach', (24.2, 49.4), 'village', 'l', 'new'),
    ('Garz', (15.6, 41.2), 'village', 'l', 'new'),
    ('Gingst', (14.0, 30.0), 'village', 'r', 'new'),
    ('Samtens', (20.0, 34.2), 'village', 'r', 'new'),
    ('Wiek', (15.6, 12.4), 'village', 'r', 'new'),
    ('Glowe', (33.0, 18.6), 'village', 'r', 'new'),
    ('Dranske', (11.4, 24.6), 'village', 'r', 'new'),
    ('Lietzow', (34.6, 25.4), 'village', 'r', 'new'),
    ('Zirkow', (36.4, 37.2), 'village', 'r', 'new'),
]
TOWN_R = {'city': 1.9, 'town': 0.95, 'village': 0.45}

# airfields: name, centre, runways [(length km, bearing deg)], note
AIRFIELDS = [
    ('Rügen Naval Air Station', (32.4, 31.6), [(2.2, 100), (1.8, 40)],
     'J23AS Städ torpedo bomber sqn (24); JB6/JB6B detachment; 1 AA Arty Bn, Bofors Bn'),
    ('Garz Airfield', (17.8, 43.2), [(1.8, 75)],
     'Garrison airfield: 18 R4D-8, 8 J18B recon, 6 H-5 helicopters'),
]

# rivers: (spring, mouth)
RIVERS = [((24.5, 24.5), (27.0, 44.4)), ((40.0, 38.6), (45.8, 34.6)),
          ((37.5, 22.5), (35.4, 18.4)), ((20.0, 31.0), (10.2, 31.0)),
          ((19.5, 39.5), (19.4, 48.6)), ((31.0, 39.0), (27.0, 44.4))]

# roads: polylines through waypoints. class: E (E3 trunk), main, minor
ROADS = [
    ('E', ['Wiek', 'Binz', 'Bergen', 'City Rügen']),
    ('main', ['Sassnitz', 'Lietzow', 'Bergen']),
    ('main', ['Bergen', 'Samtens', 'Garz', 'Putbus', 'City Rügen']),
    ('main', ['Bergen', 'Zirkow', 'Göhren', 'City Rügen']),
    ('main', ['Zirkow', 'Sellin', 'Sassnitz']),
    ('minor', ['Binz', 'Glowe', 'Lietzow']),
    ('minor', ['Samtens', 'Gingst', 'Dranske', 'Wiek']),
    ('minor', ['Putbus', 'Lauterbach']),
    ('minor', ['Gingst', 'Garz']),
]
RAIL = [['Sassnitz', 'Lietzow', 'Bergen', 'City Rügen'], ['Bergen', 'Binz'],
        ['City Rügen', 'Putbus', 'Garz']]

FORESTS = [('STUBNITZ', (39.2, 23.0)), ('GRANITZ', (40.4, 38.6)), ('RÜGEN HILLS', (21.6, 25.4)),
           ('GARZ RIDGE', (17.0, 38.0))]
WATERS = [('SOUTHERN SEA', (36, 53), 60), ('RÜGEN SOUND', (36, 8), 48), ('Wieker Bodden (lagoon)', (14.0, 23.2), 24),
          ('Rügen Bay', (28.9, 47.6), 24), ('Tromper Bight', (29.4, 12.0), 30),
          ('Prorer Bight', (49.5, 30.0), 30), ('Western Shallows', (6.4, 44.0), 26)]

# beaches: code, name, start, end, note
BEACHES = [
    ('N1', 'BINZ STRAND', (22.8, 12.2), (26.8, 14.6), ''),
    ('N2', 'GLOWE BEACH', (28.6, 15.8), (32.6, 18.0), 'SS99 landing'),
    ('W1', 'DRANSKE BEACH', (9.4, 26.6), (9.8, 30.6), ''),
    ('E1', 'SELLIN BEACH', (46.4, 28.6), (46.6, 32.4), ''),
    ('SE1', 'GÖHREN BEACH', (37.0, 48.6), (40.0, 47.4), ''),
    ('S1', 'LAUTERBACH BEACH', (19.8, 48.6), (23.6, 50.4), ''),
]
