# Cities of Stonksland, 1800

Drawn 2026-12-14 by the mediator (Claude) at Fnanew's request. **Status: MEDIATOR PROPOSAL.** The GM can rename or move any city.

## Files
- [stonksland-cities-1800.png](stonksland-cities-1800.png): the nation map with every city and town named, a capitals list and a Koingrad inset. Use it as the base for war maps.
- [stonksland-base-clean.png](stonksland-base-clean.png): the same map (1860 x 1870 px) with the number badges and labels removed, for drawing war maps on.
- [stonksland-cities-1800.json](stonksland-cities-1800.json): every city with its pixel position, nation, type and source, for scripts.
- tools/cities.py and tools/render_cities.py: the list and the script that draws the map. Edit cities.py and rerun to change a name or position.

Coordinates are pixels on map/named-map.png and stonksland-base-clean.png (same frame; 1 px = 1.5 km). The Warsava Pocket map uses the pre-war map, whose pixel x,y convert as named = 0.82 x pre-war - 208, 0.82 x pre-war - 124.

## How it was made
- **Positions:** the yellow city dots on the GM's pre-war regions map, the town dots on the post-war road map and the Koingrad city map, lined up on the nation map by matching coastlines. 63 of 96 places sit on a GM dot.
- **Added places (33):** where a nation had no dots on any GM map (Bellarus, Hauswitz, Belkuke, Winchester, most of Everest, Alandic's on-map part) or very few, the mediator added a capital and one to four towns.
- **Names:** Koingrad's come from its city map. Names already in the lore are kept (Sovion, Krakycow, Warsava, Golgrad, Smokleningrad, Motovilikha, Nuenberg, the Bomblandia, Alteran, Frankish and Gordunsturn placeholders). The other 45 names are new, in each nation's naming style from world/stonksland-nations.md. Sovion's names follow the republic each city sits in (from the GM's republic sketch): Serbian for Belyostok, Bulgarian for Bogaria, Bosnian for Herpesgovinia, Sorbian for Sorboya, Czech for Chervolka, Slovak for Sovalka, Belarusian and Russian for Borussia, and Polish for Polania.

## Choices the GM should check
1. **Nuenberg (capital)** is put on the eastern of the two south-coast dots. The western one, **Hafenburg**, is the south-coast road hub. Kielmünde is the naval base on the southern peninsula.
2. **Sovion (capital)** is the central dot; Golgrad and Smokleningrad are the western dots, in Sovalka and Chervolka.
3. **Alteran:** Port-Royal is the north-coast dot nearest the Sovion border, and Lutèce is a new dot in the middle of the country.
4. **Gordunsturn:** Gordenstadt is the central dot and Südhafen the south-west coast dot; Westerburg is placed in the Westmark, on the road to Nuenberg.
5. **Everest:** the two north-coast dots (Fenmouth, Oilwick) are its oil coast.
6. Aradic's one on-map dot is called Fort Sitkan.

## Gazetteer

### 1. Bomblandia
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Kanazono | Capital | 235, 426 | GM map | lore |
| Kurehama | City | 204, 536 | GM map | lore |
| Maikawa | City | 250, 752 | new (mediator) | lore |
| Tokunoura | City | 385, 610 | new (mediator) | lore |

### 2. Union of Sovion
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Sovion | Capital | 682, 438 | GM map | lore |
| Belyostok | City | 458, 302 | GM map | new (mediator) |
| Varnovo | Town | 532, 299 | GM map | new (mediator) |
| Plovgrad | Town | 522, 329 | GM map | new (mediator) |
| Sarajevac | City | 687, 244 | GM map | new (mediator) |
| Budyšin | City | 792, 204 | GM map | new (mediator) |
| Smokleningrad | City | 484, 411 | GM map | lore |
| Brnovice | City | 457, 482 | GM map | new (mediator) |
| Ružomberg | City | 431, 553 | GM map | new (mediator) |
| Golgrad | City | 481, 600 | GM map | lore |
| Banská Lehota | Town | 633, 619 | GM map | new (mediator) |
| Motovilikha | City | 942, 536 | GM map | lore |
| Krakycow | City | 832, 594 | GM map | lore |
| Warsava | City | 854, 712 | GM map | lore |
| Mogilevka | Town | 800, 430 | new (mediator) | new (mediator) |
| Lwówek | Town | 760, 680 | new (mediator) | new (mediator) |

### 3. Alteran
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Port-Royal | City | 1015, 108 | GM map | lore |
| Saint-Malouin | City | 909, 137 | GM map | new (mediator) |
| Rochebrune | City | 1200, 425 | GM map | new (mediator) |
| Lutèce | Capital | 1040, 320 | new (mediator) | lore |
| Montfaucon | Town | 1100, 500 | new (mediator) | new (mediator) |
| Chóśebuz | Town | 880, 330 | new (mediator) | new (mediator); Sorbian name, a Sorboyan-majority town in Alteran's north |

### 4. Bellarus
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Navahrad | Capital | 1330, 330 | new (mediator) | new (mediator) |
| Palessk | Town | 1400, 440 | new (mediator) | new (mediator) |

### 5. Koingrad
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Kalinenberg | City | 380, 707 | GM map | lore |
| Vänersborg | City | 406, 676 | GM map | lore |
| Henån | Town | 388, 687 | GM map | lore |
| Munkedal | Town | 437, 659 | GM map | lore |
| Gunnarn | Town | 470, 669 | GM map | lore |
| Køge | Town | 477, 700 | GM map | lore |
| Orust | Town | 349, 735 | GM map | lore |
| Borås | City | 380, 740 | GM map | lore |
| Visby | Town | 438, 794 | GM map | lore |
| Söderhamn | City | 476, 799 | GM map | lore |
| Solna | City | 424, 814 | GM map | lore |
| Malmö | City | 425, 841 | GM map | lore |
| Gothenburg | City | 259, 831 | GM map | lore |
| Mölndal | City | 235, 831 | GM map | lore |
| Åsa | Town | 239, 823 | GM map | lore |
| Hovås | Town | 257, 843 | GM map | lore |
| Barnarp | Town | 337, 826 | GM map | lore |
| Jönköping | City | 356, 850 | GM map | lore |
| Varberg | Town | 224, 886 | GM map | lore |
| Taberg | Town | 341, 888 | GM map | lore |
| Fårö | Town | 441, 888 | GM map | lore |
| Nar | Town | 463, 879 | GM map | lore |
| Helsingborg | City | 220, 904 | GM map | lore |
| Koingrad | Capital | 458, 918 | GM map | lore |
| Rønne | City | 401, 933 | GM map | lore |
| Stege | Town | 385, 940 | GM map | lore |
| Nysted | Town | 375, 951 | GM map | lore |
| Höllviken | City | 320, 956 | GM map | lore |
| Rødby | City | 473, 957 | GM map | lore |
| Binz | Town | 270, 945 | GM map | lore |
| City Rügen | City | 274, 962 | GM map | lore |

### 6. Nuenberg
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Nuenberg | Capital | 690, 889 | GM map | lore |
| Hafenburg | City | 597, 885 | GM map | new (mediator) |
| Kielmünde | City | 605, 965 | GM map | new (mediator) |
| Grenzfeld | Town | 600, 740 | new (mediator) | new (mediator) |
| Ostmarkt | Town | 738, 785 | new (mediator) | new (mediator) |

### 7. Asvanii Republic
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Asvanbourg | Capital | 1126, 663 | GM map | new (mediator) |
| Courtenbeek | Town | 1065, 740 | new (mediator) | new (mediator) |

### 8. Frankish Republic
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Aarenbourg | Capital | 1280, 818 | GM map | lore |
| Nordhaven | City | 1227, 631 | GM map | lore |
| Havrebourg | City | 1440, 780 | new (mediator) | lore |
| Kesselmünde | City | 1380, 965 | new (mediator) | lore |
| Valmont | Town | 1180, 930 | new (mediator) | new (mediator) |

### 9. Gordunsturn
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Gordenstadt | Capital | 874, 894 | GM map | lore |
| Südhafen | City | 766, 933 | GM map | lore |
| Westerburg | Town | 790, 840 | new (mediator) | lore |
| Dortheim | Town | 1010, 880 | new (mediator) | new (mediator) |
| Essenbruck | Town | 930, 1000 | new (mediator) | new (mediator) |

### 10. Hauswitz
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Innsbrugg | Capital | 1110, 1010 | new (mediator) | new (mediator) |
| Kemptal | Town | 1185, 1050 | new (mediator) | new (mediator) |

### 11. Belkuke
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Zagorac | Capital | 1290, 1060 | new (mediator) | new (mediator) |
| Splitovo | City | 1390, 1075 | new (mediator) | new (mediator) |

### 12. Sharnhorst
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Weserhafen | City | 752, 1122 | GM map | new (mediator) |
| Harzburg | City | 913, 1181 | GM map | new (mediator) |
| Kasselberg | Capital | 1110, 1190 | new (mediator) | new (mediator) |
| Erfurtal | Town | 1300, 1200 | new (mediator) | new (mediator) |
| Ostkap | City | 1420, 1310 | new (mediator) | new (mediator) |

### 13. Everest and New Wetlands
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Fenmouth | City | 734, 1220 | GM map | new (mediator) |
| Oilwick | City | 830, 1240 | GM map | new (mediator) |
| Pembury | Capital | 640, 1400 | new (mediator) | new (mediator) |
| Marshton | Town | 820, 1480 | new (mediator) | new (mediator) |
| Kingsbridge | Town | 620, 1560 | new (mediator) | new (mediator) |

### 14. Winchester
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Winchester | Capital | 1180, 1420 | new (mediator) | new (mediator) |
| Dunmere | City | 1000, 1460 | new (mediator) | new (mediator) |
| Halbrook | Town | 1450, 1460 | new (mediator) | new (mediator) |
| Eastholme | City | 1660, 1520 | new (mediator) | new (mediator) |

### 15. Alandic
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Kailani | Town | 60, 1180 | new (mediator) | new (mediator) |

### 16. Aradic
| Name | Type | x, y | Position | Name from |
|---|---|---|---|---|
| Fort Sitkan | Town | 455, 26 | GM map | new (mediator) |
