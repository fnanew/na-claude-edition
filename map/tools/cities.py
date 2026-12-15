# name, x, y (named-map px), nation#, type C/M/T, source map/lore/new
K=lambda x,y:(round(x*0.27+176),round(y*0.27+616))
C=[]
def add(n,xy,nat,t,src): C.append(dict(name=n,x=xy[0],y=xy[1],nation=nat,type=t,src=src))
# Bomblandia
add('Kanazono',(235,426),1,'C','map'); add('Kurehama',(204,536),1,'M','map')
add('Maikawa',(250,752),1,'M','new'); add('Tokunoura',(385,610),1,'M','new')
# Sovion
for n,xy,t,s in [('Sovion',(682,438),'C','map'),('Belyostok',(458,302),'M','map'),('Varnovo',(532,299),'T','map'),('Plovgrad',(522,329),'T','map'),
 ('Sarajevac',(687,244),'M','map'),('Budyšin',(792,204),'M','map'),('Smokleningrad',(484,411),'M','map'),('Brnovice',(457,482),'M','map'),
 ('Ružomberg',(431,553),'M','map'),('Golgrad',(481,600),'M','map'),('Banská Lehota',(633,619),'T','map'),('Motovilikha',(942,536),'M','map'),
 ('Krakycow',(832,594),'M','map'),('Warsava',(854,712),'M','map'),('Mogilevka',(800,430),'T','new'),('Lwówek',(760,680),'T','new'),]:
    add(n,xy,2,t,s)
# Alteran
add('Port-Royal',(1015,108),3,'M','map'); add('Saint-Malouin',(909,137),3,'M','map'); add('Rochebrune',(1200,425),3,'M','map')
add('Lutèce',(1040,320),3,'C','new'); add('Montfaucon',(1100,500),3,'T','new'); add('Chóśebuz',(880,330),3,'T','new')
# Bellarus
add('Navahrad',(1330,330),4,'C','new'); add('Palessk',(1400,440),4,'T','new')
# Koingrad (koingrad-cities-map)
for n,p,t in [('Kalinenberg',(754,336),'M'),('Vänersborg',(853,222),'M'),('Henån',(786,263),'T'),('Munkedal',(968,160),'T'),('Gunnarn',(1090,197),'T'),
 ('Køge',(1115,310),'T'),('Orust',(641,440),'T'),('Borås',(757,459),'M'),('Visby',(972,660),'T'),('Söderhamn',(1112,679),'M'),('Solna',(920,732),'M'),
 ('Malmö',(924,832),'M'),('Gothenburg',(306,796),'M'),('Mölndal',(220,796),'M'),('Åsa',(235,767),'T'),('Hovås',(299,842),'T'),('Barnarp',(598,778),'T'),
 ('Jönköping',(667,866),'M'),('Varberg',(176,999),'T'),('Taberg',(611,1006),'T'),('Fårö',(981,1008),'T'),('Nar',(1062,975),'T'),('Helsingborg',(163,1066),'M'),
 ('Koingrad',(1044,1118),'C'),('Rønne',(832,1174),'M'),('Stege',(775,1199),'T'),('Nysted',(737,1241),'T'),('Höllviken',(535,1259),'M'),('Rødby',(1100,1262),'M'),
 ('Binz',(350,1218),'T'),('City Rügen',(363,1282),'M')]:
    add(n,K(*p),5,t,'lore')
# Nuenberg
add('Nuenberg',(690,889),6,'C','map'); add('Hafenburg',(597,885),6,'M','map'); add('Kielmünde',(605,965),6,'M','map')
add('Grenzfeld',(600,740),6,'T','new'); add('Ostmarkt',(738,785),6,'T','new')
# Asvanii
add('Asvanbourg',(1126,663),7,'C','map'); add('Courtenbeek',(1065,740),7,'T','new')
# Frankish Republic
add('Aarenbourg',(1280,818),8,'C','map'); add('Nordhaven',(1227,631),8,'M','map')
add('Havrebourg',(1440,780),8,'M','new'); add('Kesselmünde',(1380,965),8,'M','new'); add('Valmont',(1180,930),8,'T','new')
# Gordunsturn
add('Gordenstadt',(874,894),9,'C','map'); add('Südhafen',(766,933),9,'M','map'); add('Westerburg',(790,840),9,'T','new')
add('Dortheim',(1010,880),9,'T','new'); add('Essenbruck',(930,1000),9,'T','new')
# Hauswitz, Belkuke
add('Innsbrugg',(1110,1010),10,'C','new'); add('Kemptal',(1185,1050),10,'T','new')
add('Zagorac',(1290,1060),11,'C','new'); add('Splitovo',(1390,1075),11,'M','new')
# Sharnhorst
add('Weserhafen',(752,1122),12,'M','map'); add('Harzburg',(913,1181),12,'M','map')
add('Kasselberg',(1110,1190),12,'C','new'); add('Erfurtal',(1300,1200),12,'T','new'); add('Ostkap',(1420,1310),12,'M','new')
# Everest and New Wetlands
add('Fenmouth',(734,1220),13,'M','map'); add('Oilwick',(830,1240),13,'M','map')
add('Pembury',(640,1400),13,'C','new'); add('Marshton',(820,1480),13,'T','new'); add('Kingsbridge',(620,1560),13,'T','new')
# Winchester
add('Winchester',(1180,1420),14,'C','new'); add('Dunmere',(1000,1460),14,'M','new'); add('Halbrook',(1450,1460),14,'T','new'); add('Eastholme',(1660,1520),14,'M','new')
# Alandic, Aradic
add('Kailani',(60,1180),15,'T','new'); add('Fort Sitkan',(455,26),16,'T','map')

LAB={'Belyostok':'l','Hafenburg':'l','Kalinenberg':'l','Vänersborg':'l','Solna':'l','Jönköping':'b','Malmö':'r','Gothenburg':'t','Mölndal':'l',
 'Helsingborg':'l','Rønne':'b','Höllviken':'b','City Rügen':'l','Tokunoura':'l','Ostmarkt':'l','Maikawa':'l','Lutèce':'b','Port-Royal':'r','Saint-Malouin':'l','Rochebrune':'l','Navahrad':'b','Palessk':'l'}
for c in C:
    if c['name'] in LAB: c['lab']=LAB[c['name']]
