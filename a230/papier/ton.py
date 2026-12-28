# Tonliste „Das Reise-Leporello“ (Zeiten wie in ablauf.js). Geräusch genau auf dem Bild: t = Zeitpunkt - Lage der Spitze in der Datei.
T=1.4795; E0=3.30
SP=dict(card1=.084,card2=.152,card3=.353,card4=.175,rustle1=.244,rustle3=.724,papers2=.151,coverShuts=.294,coverLies=.519,coverCloses=1.204,hand=.449,page1=1.359,page3=.177,pop1=.097,pop2=.299,flutter=.207,whoosh=.242,letter=.126,doves=.7)
def auf(z,n,db=0,**k): return dict(t=z-SP[n],n=n,db=db,**k)
VS=2*T; Z=E0+15*T   # Z = Schlussakkord = Stempel
SCHNITT=E0+4*T   # Musikschnitt auf einem Taktstrich: 12 Takte übersprungen, davor und danach dieselben Harmonien (Ähnlichkeit .99/.98)
ton=[
 dict(t=.40,n='music',ab=27.45-(E0-.40),bis=SCHNITT+.12,db=-1,ein=.9,aus=.24),
 dict(t=SCHNITT-.12,n='music',ab=67.39-(Z-SCHNITT)-.12,bis=29.7,db=-1,ein=.24,aus=2.6),
 # Tipp, dann fünf Falten: das große Blatt klingt tief und breit, das kleine hell und trocken
 auf(.36,'letter',-9), auf(.72,'whoosh',-6), auf(1.00,'rustle3',-1), auf(1.05,'coverLies',-5,tempo=.86),
 auf(1.52,'rustle1',-2), auf(1.55,'card3',-3,tempo=.84), auf(1.99,'card2',-1,tempo=.90), auf(1.96,'papers2',-7), auf(2.38,'card4',0,tempo=1.0,lr=-.1), auf(2.74,'card1',0,tempo=1.06), auf(2.95,'coverShuts',-2,tempo=1.15),
 dict(t=.7,n='wind',db=-3,bis=3.6,ein=.9,aus=1.4),
 dict(t=2.3,n='summerHills',db=0,bis=7.0,ein=1.2,aus=1.2),
 dict(t=6.0,n='crickets',db=-4,bis=7.8,ein=.5,aus=.8),
 dict(t=7.2,n='songbirds',db=1,bis=11.3,ein=.9,aus=1.2),
 dict(t=10.4,n='cityBells',db=1,bis=15.2,ein=.9,aus=1.6), dict(t=10.8,n='square',db=-6,bis=14.8,ein=1,aus=1.4),
 auf(11.51,'pop2',-3), auf(11.49,'rustle1',-6), auf(12.75,'doves',-10,lr=.3),
 dict(t=14.1,n='wind',db=-6,bis=16.6,ein=.8,aus=1.0),
 dict(t=15.4,n='evening',db=0,bis=22.4,ein=1.2,aus=1.4), dict(t=16.0,n='brook',db=-5,bis=19.8,ein=1,aus=1.2), dict(t=18.7,n='crickets',db=-1,bis=23.0,ein=1,aus=1.0),
 dict(t=22.9,n='cabin',db=-5,bis=29.7,ein=1.2,aus=1.4)]
# Tafeln gehen auf: jede Achtel eine, von rechts nach links, immer weiter weg
for i in range(11): ton.append(auf(E0+i*T/8+.215,f'card{[1,2,4,3][i%4]}',-3-.95*i,lr=.45-.09*i,tempo=.96+.018*i))
# Tafeln gehen zu: immer schneller (Zeiten wie ZU in ablauf.js)
for i in range(11): ton.append(auf(18.12+VS+2.02*(1-(1-i/10)**1.65)+.34,f'card{[2,1,3,4][i%4]}',-7+.55*i,lr=.25-.03*i,tempo=.95+.02*i))
ton+=[auf(20.50+VS,'coverShuts',-4,tempo=1.1), auf(20.72+VS,'flutter',-3), auf(21.62+VS,'card2',0,tempo=.92), auf(21.63+VS,'hand',-5),
 # Stempel auf dem Schlussakkord
 auf(Z,'coverShuts',6,tempo=.80), auf(Z+.005,'coverLies',4,tempo=.72), auf(Z+.33,'letter',-6),
 auf(24.32+VS,'coverCloses',-1), auf(28.1,'page1',-5)]
