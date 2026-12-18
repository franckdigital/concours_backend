"""
Faits de culture générale. Colonnes séparées par « | » ; une case vide n'est utilisée dans aucune question.
Les cas discutés (capitales multiples, monnaies ou langues en cours de changement) sont volontairement laissés vides.
"""
from .base import lignes

# pays | article | capitale | continent | monnaie | habitant | domaine internet | indépendance
PAYS = lignes('''
Afrique du Sud | l' |  | Afrique | Le rand | Sud-Africain | .za |
Algérie | l' | Alger | Afrique | Le dinar algérien | Algérien | .dz | 1962
Angola | l' | Luanda | Afrique | Le kwanza | Angolais | .ao | 1975
Bénin | le | Porto-Novo | Afrique | Le franc CFA | Béninois | .bj | 1960
Botswana | le | Gaborone | Afrique | Le pula | Botswanais | .bw | 1966
Burkina Faso | le | Ouagadougou | Afrique | Le franc CFA | Burkinabè | .bf | 1960
Burundi | le | Gitega | Afrique | Le franc burundais | Burundais | .bi | 1962
Cameroun | le | Yaoundé | Afrique | Le franc CFA | Camerounais | .cm | 1960
Cap-Vert | le | Praia | Afrique | L'escudo cap-verdien | Cap-Verdien | .cv | 1975
Comores | les | Moroni | Afrique | Le franc comorien | Comorien | .km | 1975
Congo-Brazzaville | le | Brazzaville | Afrique | Le franc CFA |  | .cg | 1960
Côte d'Ivoire | la | Yamoussoukro | Afrique | Le franc CFA | Ivoirien | .ci | 1960
Djibouti | - | Djibouti | Afrique | Le franc de Djibouti | Djiboutien | .dj | 1977
Égypte | l' | Le Caire | Afrique | La livre égyptienne | Égyptien | .eg | 1922
Érythrée | l' | Asmara | Afrique | Le nakfa | Érythréen | .er | 1993
Eswatini | l' |  | Afrique | Le lilangeni |  | .sz | 1968
Éthiopie | l' | Addis-Abeba | Afrique | Le birr | Éthiopien | .et |
Gabon | le | Libreville | Afrique | Le franc CFA | Gabonais | .ga | 1960
Gambie | la | Banjul | Afrique | Le dalasi | Gambien | .gm | 1965
Ghana | le | Accra | Afrique | Le cedi | Ghanéen | .gh | 1957
Guinée | la | Conakry | Afrique | Le franc guinéen | Guinéen | .gn | 1958
Guinée équatoriale | la |  | Afrique | Le franc CFA | Équatoguinéen | .gq | 1968
Guinée-Bissau | la | Bissau | Afrique | Le franc CFA | Bissaoguinéen | .gw |
Kenya | le | Nairobi | Afrique | Le shilling kényan | Kényan | .ke | 1963
Lesotho | le | Maseru | Afrique | Le loti | Lésothien | .ls | 1966
Liberia | le | Monrovia | Afrique | Le dollar libérien | Libérien | .lr | 1847
Libye | la | Tripoli | Afrique | Le dinar libyen | Libyen | .ly | 1951
Madagascar | - | Antananarivo | Afrique | L'ariary | Malgache | .mg | 1960
Malawi | le | Lilongwe | Afrique | Le kwacha malawien | Malawien | .mw | 1964
Mali | le | Bamako | Afrique | Le franc CFA | Malien | .ml | 1960
Maroc | le | Rabat | Afrique | Le dirham marocain | Marocain | .ma | 1956
Maurice | - | Port-Louis | Afrique | La roupie mauricienne | Mauricien | .mu | 1968
Mauritanie | la | Nouakchott | Afrique | L'ouguiya | Mauritanien | .mr | 1960
Mozambique | le | Maputo | Afrique | Le metical | Mozambicain | .mz | 1975
Namibie | la | Windhoek | Afrique | Le dollar namibien | Namibien | .na | 1990
Niger | le | Niamey | Afrique | Le franc CFA | Nigérien | .ne | 1960
Nigeria | le | Abuja | Afrique | Le naira | Nigérian | .ng | 1960
Ouganda | l' | Kampala | Afrique | Le shilling ougandais | Ougandais | .ug | 1962
République centrafricaine | la | Bangui | Afrique | Le franc CFA | Centrafricain | .cf | 1960
République démocratique du Congo | la | Kinshasa | Afrique | Le franc congolais |  | .cd | 1960
Rwanda | le | Kigali | Afrique | Le franc rwandais | Rwandais | .rw | 1962
Sao Tomé-et-Principe | - | Sao Tomé | Afrique | Le dobra | Santoméen | .st | 1975
Sénégal | le | Dakar | Afrique | Le franc CFA | Sénégalais | .sn | 1960
Seychelles | les | Victoria | Afrique | La roupie seychelloise | Seychellois | .sc | 1976
Sierra Leone | la | Freetown | Afrique | Le leone | Sierraléonais | .sl | 1961
Somalie | la | Mogadiscio | Afrique | Le shilling somalien | Somalien | .so | 1960
Soudan | le | Khartoum | Afrique | La livre soudanaise | Soudanais | .sd | 1956
Soudan du Sud | le | Djouba | Afrique | La livre sud-soudanaise | Sud-Soudanais | .ss | 2011
Tanzanie | la | Dodoma | Afrique | Le shilling tanzanien | Tanzanien | .tz |
Tchad | le | N'Djamena | Afrique | Le franc CFA | Tchadien | .td | 1960
Togo | le | Lomé | Afrique | Le franc CFA | Togolais | .tg | 1960
Tunisie | la | Tunis | Afrique | Le dinar tunisien | Tunisien | .tn | 1956
Zambie | la | Lusaka | Afrique | Le kwacha zambien | Zambien | .zm | 1964
Zimbabwe | le | Harare | Afrique |  | Zimbabwéen | .zw | 1980
Albanie | l' | Tirana | Europe | Le lek | Albanais | .al | 1912
Allemagne | l' | Berlin | Europe | L'euro | Allemand | .de |
Andorre | - | Andorre-la-Vieille | Europe | L'euro | Andorran | .ad |
Autriche | l' | Vienne | Europe | L'euro | Autrichien | .at |
Belgique | la | Bruxelles | Europe | L'euro | Belge | .be | 1830
Biélorussie | la | Minsk | Europe | Le rouble biélorusse | Biélorusse | .by | 1991
Bosnie-Herzégovine | la | Sarajevo | Europe | Le mark convertible | Bosnien | .ba | 1992
Bulgarie | la | Sofia | Europe |  | Bulgare | .bg |
Croatie | la | Zagreb | Europe | L'euro | Croate | .hr | 1991
Danemark | le | Copenhague | Europe | La couronne danoise | Danois | .dk |
Espagne | l' | Madrid | Europe | L'euro | Espagnol | .es |
Estonie | l' | Tallinn | Europe | L'euro | Estonien | .ee |
Finlande | la | Helsinki | Europe | L'euro | Finlandais | .fi | 1917
France | la | Paris | Europe | L'euro | Français | .fr |
Grèce | la | Athènes | Europe | L'euro | Grec | .gr |
Hongrie | la | Budapest | Europe | Le forint | Hongrois | .hu |
Irlande | l' | Dublin | Europe | L'euro | Irlandais | .ie |
Islande | l' | Reykjavik | Europe | La couronne islandaise | Islandais | .is |
Italie | l' | Rome | Europe | L'euro | Italien | .it |
Lettonie | la | Riga | Europe | L'euro | Letton | .lv |
Liechtenstein | le | Vaduz | Europe | Le franc suisse | Liechtensteinois | .li |
Lituanie | la | Vilnius | Europe | L'euro | Lituanien | .lt |
Luxembourg | le | Luxembourg | Europe | L'euro | Luxembourgeois | .lu |
Macédoine du Nord | la | Skopje | Europe | Le denar | Macédonien | .mk | 1991
Malte | - | La Valette | Europe | L'euro | Maltais | .mt | 1964
Moldavie | la | Chisinau | Europe | Le leu moldave | Moldave | .md | 1991
Monaco | - |  | Europe | L'euro | Monégasque | .mc |
Monténégro | le | Podgorica | Europe | L'euro | Monténégrin | .me | 2006
Norvège | la | Oslo | Europe | La couronne norvégienne | Norvégien | .no | 1905
Pays-Bas | les | Amsterdam | Europe | L'euro | Néerlandais | .nl |
Pologne | la | Varsovie | Europe | Le zloty | Polonais | .pl |
Portugal | le | Lisbonne | Europe | L'euro | Portugais | .pt |
Roumanie | la | Bucarest | Europe | Le leu roumain | Roumain | .ro |
Royaume-Uni | le | Londres | Europe | La livre sterling | Britannique | .uk |
Russie | la | Moscou |  | Le rouble russe | Russe | .ru |
Serbie | la | Belgrade | Europe | Le dinar serbe | Serbe | .rs |
Slovaquie | la | Bratislava | Europe | L'euro | Slovaque | .sk | 1993
Slovénie | la | Ljubljana | Europe | L'euro | Slovène | .si | 1991
Suède | la | Stockholm | Europe | La couronne suédoise | Suédois | .se |
Suisse | la | Berne | Europe | Le franc suisse | Suisse | .ch |
République tchèque | la | Prague | Europe | La couronne tchèque | Tchèque | .cz | 1993
Ukraine | l' | Kiev | Europe | La hryvnia | Ukrainien | .ua | 1991
Argentine | l' | Buenos Aires | Amérique | Le peso argentin | Argentin | .ar | 1816
Bahamas | les | Nassau | Amérique | Le dollar bahaméen | Bahaméen | .bs | 1973
Barbade | la | Bridgetown | Amérique | Le dollar barbadien | Barbadien | .bb | 1966
Belize | le | Belmopan | Amérique | Le dollar bélizien | Bélizien | .bz | 1981
Bolivie | la |  | Amérique | Le boliviano | Bolivien | .bo | 1825
Brésil | le | Brasilia | Amérique | Le real | Brésilien | .br | 1822
Canada | le | Ottawa | Amérique | Le dollar canadien | Canadien | .ca |
Chili | le | Santiago | Amérique | Le peso chilien | Chilien | .cl |
Colombie | la | Bogota | Amérique | Le peso colombien | Colombien | .co | 1810
Costa Rica | le | San José | Amérique | Le colon costaricien | Costaricien | .cr | 1821
Cuba | - | La Havane | Amérique | Le peso cubain | Cubain | .cu |
République dominicaine | la | Saint-Domingue | Amérique | Le peso dominicain | Dominicain | .do |
Équateur | l' | Quito | Amérique | Le dollar américain | Équatorien | .ec |
États-Unis | les | Washington | Amérique | Le dollar américain | Américain | .us | 1776
Guatemala | le | Guatemala | Amérique | Le quetzal | Guatémaltèque | .gt | 1821
Guyana | le | Georgetown | Amérique | Le dollar guyanien | Guyanien | .gy | 1966
Haïti | - | Port-au-Prince | Amérique | La gourde | Haïtien | .ht | 1804
Honduras | le | Tegucigalpa | Amérique | Le lempira | Hondurien | .hn | 1821
Jamaïque | la | Kingston | Amérique | Le dollar jamaïcain | Jamaïcain | .jm | 1962
Mexique | le | Mexico | Amérique | Le peso mexicain | Mexicain | .mx |
Nicaragua | le | Managua | Amérique | Le cordoba | Nicaraguayen | .ni | 1821
Panama | le | Panama | Amérique |  | Panaméen | .pa |
Paraguay | le | Asuncion | Amérique | Le guarani | Paraguayen | .py | 1811
Pérou | le | Lima | Amérique | Le sol | Péruvien | .pe | 1821
Salvador | le | San Salvador | Amérique |  | Salvadorien | .sv | 1821
Suriname | le | Paramaribo | Amérique | Le dollar surinamais | Surinamais | .sr | 1975
Trinité-et-Tobago | - | Port-d'Espagne | Amérique | Le dollar de Trinité-et-Tobago | Trinidadien | .tt | 1962
Uruguay | l' | Montevideo | Amérique | Le peso uruguayen | Uruguayen | .uy | 1825
Venezuela | le | Caracas | Amérique | Le bolivar | Vénézuélien | .ve | 1811
Afghanistan | l' | Kaboul | Asie | L'afghani | Afghan | .af | 1919
Arabie saoudite | l' | Riyad | Asie | Le riyal saoudien | Saoudien | .sa |
Arménie | l' | Erevan |  | Le dram | Arménien | .am | 1991
Azerbaïdjan | l' | Bakou |  | Le manat azerbaïdjanais | Azerbaïdjanais | .az | 1991
Bahreïn | - | Manama | Asie | Le dinar bahreïnien | Bahreïnien | .bh | 1971
Bangladesh | le | Dacca | Asie | Le taka | Bangladais | .bd | 1971
Bhoutan | le | Thimphou | Asie | Le ngultrum | Bhoutanais | .bt |
Birmanie | la | Naypyidaw | Asie | Le kyat | Birman | .mm | 1948
Brunei | le | Bandar Seri Begawan | Asie | Le dollar de Brunei | Brunéien | .bn | 1984
Cambodge | le | Phnom Penh | Asie | Le riel | Cambodgien | .kh | 1953
Chine | la | Pékin | Asie | Le yuan | Chinois | .cn |
Chypre | - | Nicosie |  | L'euro | Chypriote | .cy | 1960
Corée du Nord | la | Pyongyang | Asie | Le won nord-coréen | Nord-Coréen | .kp |
Corée du Sud | la | Séoul | Asie | Le won sud-coréen | Sud-Coréen | .kr |
Émirats arabes unis | les | Abou Dabi | Asie | Le dirham des Émirats | Émirien | .ae | 1971
Géorgie | la | Tbilissi |  | Le lari | Géorgien | .ge | 1991
Inde | l' | New Delhi | Asie | La roupie indienne | Indien | .in | 1947
Indonésie | l' |  | Asie | La roupie indonésienne | Indonésien | .id | 1945
Irak | l' | Bagdad | Asie | Le dinar irakien | Irakien | .iq | 1932
Iran | l' | Téhéran | Asie | Le rial iranien | Iranien | .ir |
Japon | le | Tokyo | Asie | Le yen | Japonais | .jp |
Jordanie | la | Amman | Asie | Le dinar jordanien | Jordanien | .jo | 1946
Kazakhstan | le | Astana |  | Le tenge | Kazakhstanais | .kz | 1991
Kirghizistan | le | Bichkek | Asie | Le som kirghize | Kirghizistanais | .kg | 1991
Koweït | le | Koweït | Asie | Le dinar koweïtien | Koweïtien | .kw | 1961
Laos | le | Vientiane | Asie | Le kip | Laotien | .la | 1953
Liban | le | Beyrouth | Asie | La livre libanaise | Libanais | .lb | 1943
Malaisie | la | Kuala Lumpur | Asie | Le ringgit | Malaisien | .my | 1957
Maldives | les | Malé | Asie | La rufiyaa | Maldivien | .mv | 1965
Mongolie | la | Oulan-Bator | Asie | Le tugrik | Mongol | .mn |
Népal | le | Katmandou | Asie | La roupie népalaise | Népalais | .np |
Oman | - | Mascate | Asie | Le rial omanais | Omanais | .om |
Ouzbékistan | l' | Tachkent | Asie | Le sum ouzbek | Ouzbékistanais | .uz | 1991
Pakistan | le | Islamabad | Asie | La roupie pakistanaise | Pakistanais | .pk | 1947
Philippines | les | Manille | Asie | Le peso philippin | Philippin | .ph |
Qatar | le | Doha | Asie | Le riyal qatari | Qatari | .qa | 1971
Singapour | - | Singapour | Asie | Le dollar de Singapour | Singapourien | .sg | 1965
Sri Lanka | le |  | Asie | La roupie srilankaise | Sri-Lankais | .lk | 1948
Syrie | la | Damas | Asie | La livre syrienne | Syrien | .sy | 1946
Tadjikistan | le | Douchanbé | Asie | Le somoni | Tadjikistanais | .tj | 1991
Thaïlande | la | Bangkok | Asie | Le baht | Thaïlandais | .th |
Timor oriental | le | Dili | Asie | Le dollar américain | Timorais | .tl | 2002
Turkménistan | le | Achgabat | Asie | Le manat turkmène | Turkmène | .tm | 1991
Turquie | la | Ankara |  | La livre turque | Turc | .tr |
Vietnam | le | Hanoï | Asie | Le dong | Vietnamien | .vn | 1945
Australie | l' | Canberra | Océanie | Le dollar australien | Australien | .au |
Fidji | les | Suva | Océanie | Le dollar fidjien | Fidjien | .fj | 1970
Nouvelle-Zélande | la | Wellington | Océanie | Le dollar néo-zélandais | Néo-Zélandais | .nz |
Papouasie-Nouvelle-Guinée | la | Port Moresby | Océanie | Le kina | Papouasien | .pg | 1975
Samoa | les | Apia | Océanie | Le tala | Samoan | .ws | 1962
Salomon | les îles | Honiara | Océanie | Le dollar des Salomon | Salomonais | .sb | 1978
Tonga | les | Nuku'alofa | Océanie | Le pa'anga | Tongien | .to | 1970
Vanuatu | le | Port-Vila | Océanie | Le vatu | Vanuatais | .vu | 1980
''')

# pays africain | pays frontaliers (tous)
FRONTIERES = lignes('''
Côte d'Ivoire | Liberia, Guinée, Mali, Burkina Faso, Ghana
Ghana | Côte d'Ivoire, Burkina Faso, Togo
Togo | Ghana, Burkina Faso, Bénin
Bénin | Togo, Burkina Faso, Niger, Nigeria
Burkina Faso | Mali, Niger, Bénin, Togo, Ghana, Côte d'Ivoire
Mali | Algérie, Niger, Burkina Faso, Côte d'Ivoire, Guinée, Sénégal, Mauritanie
Niger | Algérie, Libye, Tchad, Nigeria, Bénin, Burkina Faso, Mali
Nigeria | Bénin, Niger, Tchad, Cameroun
Sénégal | Mauritanie, Mali, Guinée, Guinée-Bissau, Gambie
Guinée | Guinée-Bissau, Sénégal, Mali, Côte d'Ivoire, Liberia, Sierra Leone
Liberia | Sierra Leone, Guinée, Côte d'Ivoire
Sierra Leone | Guinée, Liberia
Mauritanie | Algérie, Mali, Sénégal
Cameroun | Nigeria, Tchad, République centrafricaine, Congo-Brazzaville, Gabon, Guinée équatoriale
Tchad | Libye, Soudan, République centrafricaine, Cameroun, Nigeria, Niger
Gabon | Guinée équatoriale, Cameroun, Congo-Brazzaville
Congo-Brazzaville | Gabon, Cameroun, République centrafricaine, République démocratique du Congo, Angola
République centrafricaine | Tchad, Soudan, Soudan du Sud, République démocratique du Congo, Congo-Brazzaville, Cameroun
République démocratique du Congo | Congo-Brazzaville, République centrafricaine, Soudan du Sud, Ouganda, Rwanda, Burundi, Tanzanie, Zambie, Angola
Rwanda | Ouganda, Tanzanie, Burundi, République démocratique du Congo
Burundi | Rwanda, Tanzanie, République démocratique du Congo
Ouganda | Soudan du Sud, Kenya, Tanzanie, Rwanda, République démocratique du Congo
Kenya | Éthiopie, Somalie, Tanzanie, Ouganda, Soudan du Sud
Tanzanie | Kenya, Ouganda, Rwanda, Burundi, République démocratique du Congo, Zambie, Malawi, Mozambique
Éthiopie | Érythrée, Djibouti, Somalie, Kenya, Soudan du Sud, Soudan
Somalie | Djibouti, Éthiopie, Kenya
Soudan | Égypte, Libye, Tchad, République centrafricaine, Soudan du Sud, Éthiopie, Érythrée
Égypte | Libye, Soudan
Libye | Tunisie, Algérie, Niger, Tchad, Soudan, Égypte
Tunisie | Algérie, Libye
Algérie | Maroc, Tunisie, Libye, Niger, Mali, Mauritanie
Angola | Namibie, Zambie, République démocratique du Congo, Congo-Brazzaville
Zambie | Angola, République démocratique du Congo, Tanzanie, Malawi, Mozambique, Zimbabwe, Botswana, Namibie
Zimbabwe | Zambie, Mozambique, Afrique du Sud, Botswana
Mozambique | Tanzanie, Malawi, Zambie, Zimbabwe, Afrique du Sud, Eswatini
Malawi | Tanzanie, Mozambique, Zambie
Namibie | Angola, Zambie, Botswana, Afrique du Sud
Botswana | Namibie, Zambie, Zimbabwe, Afrique du Sud
''')

# Région | chef-lieu
REGIONS_CI = lignes('''
Agnéby-Tiassa | Agboville
Bafing | Touba
Bagoué | Boundiali
Bélier | Toumodi
Béré | Mankono
Bounkani | Bouna
Cavally | Guiglo
Folon | Minignan
Gbêkê | Bouaké
Gbôklé | Sassandra
Gôh | Gagnoa
Gontougo | Bondoukou
Grands-Ponts | Dabou
Guémon | Duékoué
Hambol | Katiola
Haut-Sassandra | Daloa
Iffou | Daoukro
Indénié-Djuablin | Abengourou
Kabadougou | Odienné
La Mé | Adzopé
Lôh-Djiboua | Divo
Marahoué | Bouaflé
Moronou | Bongouanou
N'Zi | Dimbokro
Nawa | Soubré
Poro | Korhogo
Sud-Comoé | Aboisso
Tchologo | Ferkessédougou
Tonkpi | Man
Worodougou | Séguéla
''')

# élément | symbole | numéro atomique
ELEMENTS = lignes('''
Hydrogène | H | 1
Hélium | He | 2
Lithium | Li | 3
Béryllium | Be | 4
Bore | B | 5
Carbone | C | 6
Azote | N | 7
Oxygène | O | 8
Fluor | F | 9
Néon | Ne | 10
Sodium | Na | 11
Magnésium | Mg | 12
Aluminium | Al | 13
Silicium | Si | 14
Phosphore | P | 15
Soufre | S | 16
Chlore | Cl | 17
Argon | Ar | 18
Potassium | K | 19
Calcium | Ca | 20
Scandium | Sc | 21
Titane | Ti | 22
Vanadium | V | 23
Chrome | Cr | 24
Manganèse | Mn | 25
Fer | Fe | 26
Cobalt | Co | 27
Nickel | Ni | 28
Cuivre | Cu | 29
Zinc | Zn | 30
Gallium | Ga | 31
Germanium | Ge | 32
Arsenic | As | 33
Sélénium | Se | 34
Brome | Br | 35
Krypton | Kr | 36
Rubidium | Rb | 37
Strontium | Sr | 38
Yttrium | Y | 39
Zirconium | Zr | 40
Molybdène | Mo | 42
Palladium | Pd | 46
Argent | Ag | 47
Cadmium | Cd | 48
Indium | In | 49
Étain | Sn | 50
Antimoine | Sb | 51
Tellure | Te | 52
Iode | I | 53
Xénon | Xe | 54
Césium | Cs | 55
Baryum | Ba | 56
Tungstène | W | 74
Platine | Pt | 78
Or | Au | 79
Mercure | Hg | 80
Thallium | Tl | 81
Plomb | Pb | 82
Bismuth | Bi | 83
Polonium | Po | 84
Astate | At | 85
Radon | Rn | 86
Francium | Fr | 87
Radium | Ra | 88
Actinium | Ac | 89
Thorium | Th | 90
Uranium | U | 92
Neptunium | Np | 93
Plutonium | Pu | 94
''')

# œuvre | auteur | nature
OEUVRES = lignes('''
Climbié | Bernard Dadié | livre
Un Nègre à Paris | Bernard Dadié | livre
Le Pagne noir | Bernard Dadié | livre
Les Soleils des indépendances | Ahmadou Kourouma | roman
Allah n'est pas obligé | Ahmadou Kourouma | roman
En attendant le vote des bêtes sauvages | Ahmadou Kourouma | roman
Monnè, outrages et défis | Ahmadou Kourouma | roman
La Carte d'identité | Jean-Marie Adiaffi | roman
Reine Pokou | Véronique Tadjo | livre
L'Enfant noir | Camara Laye | roman
Le Regard du roi | Camara Laye | roman
Une si longue lettre | Mariama Bâ | roman
Un chant écarlate | Mariama Bâ | roman
L'Aventure ambiguë | Cheikh Hamidou Kane | roman
Les Bouts de bois de Dieu | Ousmane Sembène | roman
Xala | Ousmane Sembène | roman
Le Mandat | Ousmane Sembène | livre
Chants d'ombre | Léopold Sédar Senghor | recueil de poèmes
Éthiopiques | Léopold Sédar Senghor | recueil de poèmes
Hosties noires | Léopold Sédar Senghor | recueil de poèmes
La Grève des bàttu | Aminata Sow Fall | roman
Les Contes d'Amadou Koumba | Birago Diop | recueil de contes
Le Vieux Nègre et la Médaille | Ferdinand Oyono | roman
Une vie de boy | Ferdinand Oyono | roman
Ville cruelle | Mongo Beti | roman
Le Pauvre Christ de Bomba | Mongo Beti | roman
Mission terminée | Mongo Beti | roman
L'Étrange Destin de Wangrin | Amadou Hampâté Bâ | livre
Amkoullel, l'enfant peul | Amadou Hampâté Bâ | livre
Soundjata ou l'épopée mandingue | Djibril Tamsir Niane | livre
Nations nègres et culture | Cheikh Anta Diop | essai
Le monde s'effondre | Chinua Achebe | roman
L'Hibiscus pourpre | Chimamanda Ngozi Adichie | roman
Americanah | Chimamanda Ngozi Adichie | roman
La Vie et demie | Sony Labou Tansi | roman
Verre cassé | Alain Mabanckou | roman
Mémoires de porc-épic | Alain Mabanckou | roman
Le Ventre de l'Atlantique | Fatou Diome | roman
Trois Femmes puissantes | Marie NDiaye | roman
Batouala | René Maran | roman
Cahier d'un retour au pays natal | Aimé Césaire | livre
Discours sur le colonialisme | Aimé Césaire | essai
La Tragédie du roi Christophe | Aimé Césaire | pièce de théâtre
Peau noire, masques blancs | Frantz Fanon | essai
Les Damnés de la terre | Frantz Fanon | essai
Gouverneurs de la rosée | Jacques Roumain | roman
Karim | Ousmane Socé Diop | roman
Maïmouna | Abdoulaye Sadji | roman
Les Misérables | Victor Hugo | roman
Notre-Dame de Paris | Victor Hugo | roman
Les Contemplations | Victor Hugo | recueil de poèmes
Hernani | Victor Hugo | pièce de théâtre
Germinal | Émile Zola | roman
L'Assommoir | Émile Zola | roman
Au Bonheur des Dames | Émile Zola | roman
Madame Bovary | Gustave Flaubert | roman
Salammbô | Gustave Flaubert | roman
Le Père Goriot | Honoré de Balzac | roman
Eugénie Grandet | Honoré de Balzac | roman
Le Rouge et le Noir | Stendhal | roman
La Chartreuse de Parme | Stendhal | roman
Bel-Ami | Guy de Maupassant | roman
Les Trois Mousquetaires | Alexandre Dumas | roman
Le Comte de Monte-Cristo | Alexandre Dumas | roman
Vingt Mille Lieues sous les mers | Jules Verne | roman
Le Tour du monde en quatre-vingts jours | Jules Verne | roman
Les Fleurs du mal | Charles Baudelaire | recueil de poèmes
Une saison en enfer | Arthur Rimbaud | recueil de poèmes
Alcools | Guillaume Apollinaire | recueil de poèmes
Paroles | Jacques Prévert | recueil de poèmes
L'Avare | Molière | pièce de théâtre
Le Malade imaginaire | Molière | pièce de théâtre
Le Bourgeois gentilhomme | Molière | pièce de théâtre
Le Cid | Pierre Corneille | pièce de théâtre
Andromaque | Jean Racine | pièce de théâtre
Phèdre | Jean Racine | pièce de théâtre
Candide | Voltaire | livre
Zadig | Voltaire | livre
Du contrat social | Jean-Jacques Rousseau | essai
Les Confessions | Jean-Jacques Rousseau | livre
De l'esprit des lois | Montesquieu | essai
Lettres persanes | Montesquieu | roman
Le Mariage de Figaro | Beaumarchais | pièce de théâtre
Discours de la méthode | René Descartes | essai
Pensées | Blaise Pascal | livre
Essais | Michel de Montaigne | livre
Gargantua | François Rabelais | roman
La Princesse de Clèves | Madame de La Fayette | roman
L'Étranger | Albert Camus | roman
La Peste | Albert Camus | roman
Huis clos | Jean-Paul Sartre | pièce de théâtre
La Nausée | Jean-Paul Sartre | roman
Le Deuxième Sexe | Simone de Beauvoir | essai
Le Petit Prince | Antoine de Saint-Exupéry | livre
Vol de nuit | Antoine de Saint-Exupéry | roman
Voyage au bout de la nuit | Louis-Ferdinand Céline | roman
À la recherche du temps perdu | Marcel Proust | roman
La Cantatrice chauve | Eugène Ionesco | pièce de théâtre
En attendant Godot | Samuel Beckett | pièce de théâtre
Roméo et Juliette | William Shakespeare | pièce de théâtre
Hamlet | William Shakespeare | pièce de théâtre
Macbeth | William Shakespeare | pièce de théâtre
Don Quichotte | Miguel de Cervantès | roman
La Divine Comédie | Dante | poème
Le Prince | Nicolas Machiavel | essai
Faust | Goethe | pièce de théâtre
Guerre et Paix | Léon Tolstoï | roman
Anna Karénine | Léon Tolstoï | roman
Crime et Châtiment | Fiodor Dostoïevski | roman
Oliver Twist | Charles Dickens | roman
Robinson Crusoé | Daniel Defoe | roman
Les Voyages de Gulliver | Jonathan Swift | roman
1984 | George Orwell | roman
La Ferme des animaux | George Orwell | roman
Le Vieil Homme et la Mer | Ernest Hemingway | roman
Cent Ans de solitude | Gabriel García Márquez | roman
L'Alchimiste | Paulo Coelho | roman
Beloved | Toni Morrison | roman
Orgueil et Préjugés | Jane Austen | roman
Frankenstein | Mary Shelley | roman
La Richesse des nations | Adam Smith | essai
Le Capital | Karl Marx | essai
L'Origine des espèces | Charles Darwin | livre
La République | Platon | dialogue
L'Odyssée | Homère | poème
L'Énéide | Virgile | poème
Un long chemin vers la liberté | Nelson Mandela | livre
''')

# sigle | signification
SIGLES = lignes('''
ONU | Organisation des Nations unies
UA | Union africaine
OUA | Organisation de l'unité africaine
CEDEAO | Communauté économique des États de l'Afrique de l'Ouest
UEMOA | Union économique et monétaire ouest-africaine
BCEAO | Banque centrale des États de l'Afrique de l'Ouest
BAD | Banque africaine de développement
BOAD | Banque ouest-africaine de développement
CEMAC | Communauté économique et monétaire de l'Afrique centrale
OHADA | Organisation pour l'harmonisation en Afrique du droit des affaires
OMS | Organisation mondiale de la santé
OMC | Organisation mondiale du commerce
OIT | Organisation internationale du travail
FMI | Fonds monétaire international
BIRD | Banque internationale pour la reconstruction et le développement
PNUD | Programme des Nations unies pour le développement
PNUE | Programme des Nations unies pour l'environnement
PAM | Programme alimentaire mondial
HCR | Haut-Commissariat des Nations unies pour les réfugiés
CPI | Cour pénale internationale
CIJ | Cour internationale de justice
OTAN | Organisation du traité de l'Atlantique Nord
OCDE | Organisation de coopération et de développement économiques
OPEP | Organisation des pays exportateurs de pétrole
OIF | Organisation internationale de la francophonie
OMPI | Organisation mondiale de la propriété intellectuelle
OAPI | Organisation africaine de la propriété intellectuelle
OACI | Organisation de l'aviation civile internationale
OMI | Organisation maritime internationale
OMM | Organisation météorologique mondiale
AIEA | Agence internationale de l'énergie atomique
UE | Union européenne
BCE | Banque centrale européenne
CICR | Comité international de la Croix-Rouge
CIO | Comité international olympique
FIFA | Fédération internationale de football association
CAF | Confédération africaine de football
ASECNA | Agence pour la sécurité de la navigation aérienne en Afrique et à Madagascar
CNPS | Caisse nationale de prévoyance sociale
CIE | Compagnie ivoirienne d'électricité
SODECI | Société de distribution d'eau de la Côte d'Ivoire
SOTRA | Société des transports abidjanais
CEPICI | Centre de promotion des investissements en Côte d'Ivoire
ENA | École nationale d'administration
PIB | Produit intérieur brut
PNB | Produit national brut
IDH | Indice de développement humain
TVA | Taxe sur la valeur ajoutée
PME | Petites et moyennes entreprises
ONG | Organisation non gouvernementale
SIDA | Syndrome d'immunodéficience acquise
VIH | Virus de l'immunodéficience humaine
ADN | Acide désoxyribonucléique
ARN | Acide ribonucléique
OGM | Organisme génétiquement modifié
OVNI | Objet volant non identifié
SMIG | Salaire minimum interprofessionnel garanti
RTI | Radiodiffusion télévision ivoirienne
INP-HB | Institut national polytechnique Félix Houphouët-Boigny
CHU | Centre hospitalier universitaire
CEPE | Certificat d'études primaires élémentaires
BEPC | Brevet d'études du premier cycle
BTS | Brevet de technicien supérieur
DUT | Diplôme universitaire de technologie
BRVM | Bourse régionale des valeurs mobilières
AGOA | African Growth and Opportunity Act
PACS | Pacte civil de solidarité
SIM | Subscriber Identity Module
PDF | Portable Document Format
GPS | Global Positioning System
URL | Uniform Resource Locator
USB | Universal Serial Bus
RAM | Random Access Memory
HTML | HyperText Markup Language
''')

# événement | année
EVENEMENTS = lignes('''
La chute de l'Empire romain d'Occident | 476
La prise de Constantinople par les Ottomans | 1453
L'arrivée de Christophe Colomb en Amérique | 1492
L'édit de Nantes | 1598
La déclaration d'indépendance des États-Unis | 1776
La prise de la Bastille | 1789
Le sacre de Napoléon Ier | 1804
La bataille de Waterloo | 1815
L'abolition définitive de l'esclavage dans les colonies françaises | 1848
L'abolition de l'esclavage au Brésil | 1888
L'ouverture du canal de Suez | 1869
L'ouverture de la conférence de Berlin sur l'Afrique | 1884
La création de la colonie de Côte d'Ivoire | 1893
La victoire éthiopienne d'Adoua contre l'Italie | 1896
La création de l'Afrique-Occidentale française | 1895
Le transfert de la capitale ivoirienne à Bingerville | 1900
Le début de la Première Guerre mondiale | 1914
La révolution russe d'Octobre | 1917
L'armistice de la Première Guerre mondiale | 1918
La signature du traité de Versailles | 1919
Le krach boursier de Wall Street | 1929
L'arrivée d'Hitler au pouvoir en Allemagne | 1933
Le transfert de la capitale ivoirienne à Abidjan | 1934
Le début de la Seconde Guerre mondiale | 1939
Le débarquement de Normandie | 1944
Le bombardement atomique d'Hiroshima | 1945
La création de l'ONU | 1945
La création du Rassemblement démocratique africain à Bamako | 1946
La loi Houphouët-Boigny abolissant le travail forcé | 1946
L'adoption de la Déclaration universelle des droits de l'homme | 1948
La création de l'OTAN | 1949
La proclamation de la République populaire de Chine | 1949
L'inauguration du port d'Abidjan | 1951
La conférence de Bandung | 1955
La loi-cadre Defferre | 1956
Le traité de Rome créant la Communauté économique européenne | 1957
Le lancement de Spoutnik 1 | 1957
Le référendum sur la Communauté française | 1958
La proclamation de la République de Côte d'Ivoire | 1958
L'indépendance de la Côte d'Ivoire | 1960
La construction du mur de Berlin | 1961
Le premier vol humain dans l'espace | 1961
La crise des missiles de Cuba | 1962
Les accords d'Évian | 1962
La création de l'OUA | 1963
L'assassinat du président Kennedy | 1963
Le discours « I have a dream » de Martin Luther King | 1963
Les premiers pas de l'homme sur la Lune | 1969
La création de la CEDEAO | 1975
La mort de Mao Zedong | 1976
L'apparition de l'euro en pièces et en billets | 2002
Le choix de Yamoussoukro comme capitale ivoirienne | 1983
La catastrophe de Tchernobyl | 1986
L'assassinat de Thomas Sankara | 1987
La chute du mur de Berlin | 1989
Le rétablissement du multipartisme en Côte d'Ivoire | 1990
La libération de Nelson Mandela | 1990
La dissolution de l'URSS | 1991
La première victoire de la Côte d'Ivoire à la CAN de football | 1992
Le décès de Félix Houphouët-Boigny | 1993
La dévaluation du franc CFA | 1994
L'élection de Nelson Mandela à la présidence | 1994
Le génocide des Tutsi au Rwanda | 1994
La création de l'UEMOA | 1994
La création de l'Organisation mondiale du commerce | 1995
L'adoption du protocole de Kyoto | 1997
Le coup d'État du général Robert Guéï | 1999
Les attentats du World Trade Center | 2001
Le lancement officiel de l'Union africaine | 2002
Le début de la rébellion en Côte d'Ivoire | 2002
L'accord politique de Ouagadougou | 2007
L'élection de Barack Obama à la présidence | 2008
Le séisme de Port-au-Prince | 2010
La première Coupe du monde de football en Afrique | 2010
La deuxième victoire de la Côte d'Ivoire à la CAN de football | 2015
L'adoption de l'accord de Paris sur le climat | 2015
L'adoption de l'actuelle Constitution ivoirienne, créant la IIIe République | 2016
Le début de la pandémie de Covid-19 déclaré par l'OMS | 2020
L'entrée en vigueur de la ZLECAf | 2019
La mort de la reine Élisabeth II | 2022
''')

# découverte ou invention | auteur
INVENTIONS = lignes('''
Le vaccin contre la rage | Louis Pasteur
Le vaccin contre la variole | Edward Jenner
La pénicilline | Alexander Fleming
Le bacille de la tuberculose | Robert Koch
La loi de la gravitation universelle | Isaac Newton
La théorie de la relativité | Albert Einstein
Le radium et le polonium | Pierre et Marie Curie
Les rayons X | Wilhelm Röntgen
Le tableau périodique des éléments | Dmitri Mendeleïev
La pile électrique | Alessandro Volta
Le paratonnerre | Benjamin Franklin
La dynamite | Alfred Nobel
L'imprimerie à caractères mobiles en Europe | Johannes Gutenberg
Le cinématographe | Les frères Lumière
Le premier vol motorisé | Les frères Wright
La montgolfière | Les frères Montgolfier
Le phonographe | Thomas Edison
L'écriture tactile pour aveugles | Louis Braille
La poussée exercée par un liquide sur un corps plongé | Archimède
Les lois du mouvement des planètes | Johannes Kepler
Le système plaçant le Soleil au centre | Nicolas Copernic
Le Web | Tim Berners-Lee
Les lois de l'hérédité | Gregor Mendel
Les groupes sanguins | Karl Landsteiner
La machine à calculer appelée « pascaline » | Blaise Pascal
La psychanalyse | Sigmund Freud
Le vaccin BCG | Calmette et Guérin
Le baromètre à mercure | Evangelista Torricelli
L'alphabet bété, un système d'écriture ivoirien | Frédéric Bruly Bouabré
Le virus du sida | L'équipe de Luc Montagnier
''')

# personnalité | qualité
PERSONNES = lignes('''
Félix Houphouët-Boigny | Premier président de la Côte d'Ivoire
Léopold Sédar Senghor | Premier président du Sénégal
Kwame Nkrumah | Premier président du Ghana
Ahmed Sékou Touré | Premier président de la Guinée
Modibo Keïta | Premier président du Mali
Hamani Diori | Premier président du Niger
Maurice Yaméogo | Premier président de la Haute-Volta
Hubert Maga | Premier président du Dahomey
Sylvanus Olympio | Premier président du Togo
Ahmadou Ahidjo | Premier président du Cameroun
Léon Mba | Premier président du Gabon
François Tombalbaye | Premier président du Tchad
David Dacko | Premier président de la République centrafricaine
Fulbert Youlou | Premier président du Congo-Brazzaville
Joseph Kasa-Vubu | Premier président du Congo-Léopoldville
Patrice Lumumba | Chef du premier gouvernement du Congo-Léopoldville, assassiné en 1961
Philibert Tsiranana | Premier président de Madagascar
Moktar Ould Daddah | Premier président de la Mauritanie
Jomo Kenyatta | Premier président du Kenya
Julius Nyerere | Premier président de la Tanzanie
Kenneth Kaunda | Premier président de la Zambie
Agostinho Neto | Premier président de l'Angola
Samora Machel | Premier président du Mozambique
Sam Nujoma | Premier président de la Namibie
Habib Bourguiba | Premier président de la Tunisie
Ahmed Ben Bella | Premier président de l'Algérie
Aristides Pereira | Premier président du Cap-Vert
Nelson Mandela | Premier président noir de l'Afrique du Sud
Ellen Johnson Sirleaf | Première femme élue présidente d'un pays africain
George Washington | Premier président des États-Unis
Charles de Gaulle | Premier président de la Ve République française
Youri Gagarine | Premier homme dans l'espace
Neil Armstrong | Premier homme à marcher sur la Lune
Valentina Terechkova | Première femme dans l'espace
Marie Curie | Première femme à recevoir un prix Nobel
Wole Soyinka | Premier Africain prix Nobel de littérature
Kofi Annan | Secrétaire général de l'ONU originaire du Ghana
Boutros Boutros-Ghali | Secrétaire général de l'ONU originaire d'Égypte
Trygve Lie | Premier secrétaire général de l'ONU
Wangari Maathai | Première femme africaine prix Nobel de la paix
Mahatma Gandhi | Figure de la non-violence et de l'indépendance indienne
Martin Luther King | Pasteur américain engagé pour les droits civiques
Toussaint Louverture | Chef de la révolution haïtienne
Simon Bolivar | Libérateur de plusieurs pays d'Amérique du Sud
Samory Touré | Chef de l'empire du Wassoulou, opposé à la conquête française
Soundiata Keïta | Fondateur de l'empire du Mali
Chaka | Roi fondateur de la puissance zouloue
Béhanzin | Roi du Dahomey vaincu par la France
Ménélik II | Empereur d'Éthiopie vainqueur à Adoua
Ernesto Djédjé | Musicien ivoirien surnommé le « Gnoantré national »
Alpha Blondy | Chanteur ivoirien de reggae
Miriam Makeba | Chanteuse sud-africaine surnommée « Mama Africa »
Fela Kuti | Musicien nigérian créateur de l'afrobeat
Bob Marley | Chanteur jamaïcain de reggae
Gabriel Tiacoh | Premier médaillé olympique ivoirien
Cheick Sallah Cissé | Champion olympique ivoirien de taekwondo en 2016
Henri Dunant | Fondateur de la Croix-Rouge
Pierre de Coubertin | Rénovateur des Jeux olympiques modernes
''')

# organisation ou institution | ville du siège
SIEGES = lignes('''
Union africaine | Addis-Abeba
CEDEAO | Abuja
UEMOA | Ouagadougou
BCEAO | Dakar
Banque africaine de développement | Abidjan
BOAD | Lomé
OHADA (secrétariat permanent) | Yaoundé
Cour commune de justice et d'arbitrage de l'OHADA | Abidjan
BRVM | Abidjan
ONU | New York
UNESCO | Paris
Organisation mondiale de la santé | Genève
Organisation internationale du travail | Genève
Organisation mondiale du commerce | Genève
FAO | Rome
Programme alimentaire mondial | Rome
Fonds monétaire international | Washington
Banque mondiale | Washington
Cour internationale de justice | La Haye
Cour pénale internationale | La Haye
OTAN | Bruxelles
Organisation internationale de la francophonie | Paris
OCDE | Paris
OPEP | Vienne
Agence internationale de l'énergie atomique | Vienne
Programme des Nations unies pour l'environnement | Nairobi
Organisation de l'aviation civile internationale | Montréal
Organisation maritime internationale | Londres
Banque centrale européenne | Francfort
Parlement européen | Strasbourg
Comité international olympique | Lausanne
FIFA | Zurich
Confédération africaine de football | Le Caire
Ligue arabe | Le Caire
Interpol | Lyon
Commission africaine des droits de l'homme et des peuples | Banjul
Cour africaine des droits de l'homme et des peuples | Arusha
Union internationale des télécommunications | Genève
BEAC | Yaoundé
Organisation africaine de la propriété intellectuelle | Yaoundé
''')

# lieu | pays
LIEUX = lignes('''
La tour Eiffel | France
Le Colisée | Italie
La tour de Pise | Italie
Le Parthénon | Grèce
La Sagrada Familia | Espagne
L'Alhambra | Espagne
Big Ben | Royaume-Uni
Stonehenge | Royaume-Uni
La porte de Brandebourg | Allemagne
Le Kremlin | Russie
La statue de la Liberté | États-Unis
Le Grand Canyon | États-Unis
Le mont Rushmore | États-Unis
Le Christ rédempteur | Brésil
Le Machu Picchu | Pérou
Chichén Itzá | Mexique
L'île de Pâques | Chili
Le Taj Mahal | Inde
La Cité interdite | Chine
L'armée de terre cuite | Chine
Le mont Fuji | Japon
Angkor Vat | Cambodge
Pétra | Jordanie
Le Burj Khalifa | Émirats arabes unis
Les pyramides de Gizeh | Égypte
La vallée des Rois | Égypte
Abou Simbel | Égypte
Les églises rupestres de Lalibela | Éthiopie
L'île de Gorée | Sénégal
Le monument de la Renaissance africaine | Sénégal
La grande mosquée de Djenné | Mali
Les falaises de Bandiagara | Mali
Tombouctou | Mali
La basilique Notre-Dame de la Paix | Côte d'Ivoire
Le parc national de Taï | Côte d'Ivoire
Le parc national de la Comoé | Côte d'Ivoire
Le château d'Elmina | Ghana
Les palais royaux d'Abomey | Bénin
Ganvié | Bénin
Le Kilimandjaro | Tanzanie
Le parc du Serengeti | Tanzanie
Le parc du Masai Mara | Kenya
La montagne de la Table | Afrique du Sud
Robben Island | Afrique du Sud
Le parc Kruger | Afrique du Sud
La médina de Fès | Maroc
La place Jemaa el-Fna | Maroc
La mosquée Hassan II | Maroc
Les ruines de Carthage | Tunisie
Leptis Magna | Libye
L'allée des baobabs | Madagascar
Le Grand Zimbabwe | Zimbabwe
Le mont Cameroun | Cameroun
Le désert d'Atacama | Chili
L'opéra de Sydney | Australie
Uluru | Australie
Le canal de Suez | Égypte
Le mont Nimba | Côte d'Ivoire
Le pont du Golden Gate | États-Unis
Le Louvre | France
Le mont Saint-Michel | France
Le château de Versailles | France
Le château de Neuschwanstein | Allemagne
Le temple de Borobudur | Indonésie
La baie d'Along | Vietnam
La mosquée Bleue | Turquie
Persépolis | Iran
''')

# tableau, sculpture ou musique | auteur
ARTS = lignes('''
La Joconde | Léonard de Vinci
La Cène (à Milan) | Léonard de Vinci
Guernica | Pablo Picasso
Les Demoiselles d'Avignon | Pablo Picasso
La Nuit étoilée | Vincent van Gogh
Les Tournesols | Vincent van Gogh
Impression, soleil levant | Claude Monet
Les Nymphéas | Claude Monet
Le Cri | Edvard Munch
La Liberté guidant le peuple | Eugène Delacroix
Le Radeau de La Méduse | Théodore Géricault
Le Penseur | Auguste Rodin
Le Baiser (sculpture de marbre) | Auguste Rodin
La Naissance de Vénus | Sandro Botticelli
La Ronde de nuit | Rembrandt
La Jeune Fille à la perle | Johannes Vermeer
Le plafond de la chapelle Sixtine | Michel-Ange
Le David de marbre de Florence | Michel-Ange
L'École d'Athènes | Raphaël
Les Ménines | Diego Vélasquez
Le Déjeuner sur l'herbe | Édouard Manet
La Persistance de la mémoire | Salvador Dali
Le Baiser (tableau doré) | Gustav Klimt
Le Boléro | Maurice Ravel
Les Quatre Saisons | Antonio Vivaldi
La Flûte enchantée | Wolfgang Amadeus Mozart
L'Hymne à la joie (IXe symphonie) | Ludwig van Beethoven
Carmen | Georges Bizet
La Traviata | Giuseppe Verdi
Le Lac des cygnes | Piotr Ilitch Tchaïkovski
Le Beau Danube bleu | Johann Strauss
La Marseillaise | Rouget de Lisle
''')

# question | bonne réponse | trois mauvaises réponses séparées par « ; »
SCIENCES = lignes('''
Quel gaz les plantes absorbent-elles pour la photosynthèse ? | Le dioxyde de carbone | L'azote ; L'hélium ; L'ozone
Quel est l'organe qui pompe le sang ? | Le cœur | Le foie ; Le poumon ; Le rein
Quel organe filtre le sang et produit l'urine ? | Le rein | La rate ; L'estomac ; Le pancréas
Quel organe produit la bile ? | Le foie | Le pancréas ; La rate ; L'intestin
Quelle glande produit l'insuline ? | Le pancréas | La thyroïde ; L'hypophyse ; La surrénale
Quel est l'os le plus long du corps humain ? | Le fémur | Le tibia ; L'humérus ; Le radius
Combien le corps humain adulte compte-t-il d'os, en général ? | 206 | 106 ; 306 ; 412
Combien de paires de chromosomes possède une cellule humaine ordinaire ? | 23 | 21 ; 24 ; 46
Quelle vitamine la peau fabrique-t-elle grâce au soleil ? | La vitamine D | La vitamine A ; La vitamine C ; La vitamine K
Quelle maladie est due à un manque de vitamine C ? | Le scorbut | Le rachitisme ; Le goitre ; Le béribéri
Quelle maladie est due à un manque de vitamine D chez l'enfant ? | Le rachitisme | Le scorbut ; Le paludisme ; La jaunisse
Quel insecte transmet le paludisme ? | L'anophèle femelle | La mouche tsé-tsé ; La puce ; La simulie
Quel insecte transmet la maladie du sommeil ? | La mouche tsé-tsé | L'anophèle ; Le pou ; La simulie
Quel insecte transmet l'onchocercose, ou cécité des rivières ? | La simulie | La mouche tsé-tsé ; L'abeille ; La punaise
Quel moustique transmet la dengue et la fièvre jaune ? | L'aèdes | L'anophèle ; Le culex ; Le phlébotome
Quelle est la planète la plus proche du Soleil ? | Mercure | Vénus ; Mars ; La Terre
Quelle est la plus grande planète du système solaire ? | Jupiter | Saturne ; Neptune ; Uranus
Quelle planète est surnommée la planète rouge ? | Mars | Vénus ; Mercure ; Jupiter
Quelle planète est célèbre pour ses anneaux bien visibles ? | Saturne | Mars ; Vénus ; Mercure
Combien de planètes compte le système solaire ? | Huit | Sept ; Neuf ; Dix
Quel est le satellite naturel de la Terre ? | La Lune | Titan ; Europe ; Phobos
En combien de temps la Terre tourne-t-elle sur elle-même ? | Environ 24 heures | Environ 12 heures ; Environ 30 jours ; Environ 365 jours
Quelle est l'unité de la force ? | Le newton | Le joule ; Le watt ; Le pascal
Quelle est l'unité de l'énergie dans le système international ? | Le joule | Le newton ; Le volt ; L'ohm
Quelle est l'unité de la puissance ? | Le watt | Le joule ; Le newton ; L'ampère
Quelle est l'unité de la tension électrique ? | Le volt | L'ampère ; L'ohm ; Le watt
Quelle est l'unité de l'intensité électrique ? | L'ampère | Le volt ; Le coulomb ; Le hertz
Quelle est l'unité de la résistance électrique ? | L'ohm | Le volt ; Le farad ; Le tesla
Quelle est l'unité de la fréquence ? | Le hertz | Le décibel ; Le pascal ; Le lumen
Quelle est l'unité de la pression ? | Le pascal | Le newton ; Le kelvin ; Le watt
Quel appareil mesure la température ? | Le thermomètre | Le baromètre ; L'hygromètre ; L'anémomètre
Quel appareil mesure la pression atmosphérique ? | Le baromètre | Le thermomètre ; L'anémomètre ; Le sismographe
Quel appareil mesure la vitesse du vent ? | L'anémomètre | L'hygromètre ; Le baromètre ; L'altimètre
Quel appareil enregistre les tremblements de terre ? | Le sismographe | L'oscilloscope ; Le baromètre ; Le télescope
Quel appareil mesure l'humidité de l'air ? | L'hygromètre | L'anémomètre ; Le pluviomètre ; Le densimètre
Quel appareil mesure la quantité de pluie ? | Le pluviomètre | L'hygromètre ; Le débitmètre ; Le baromètre
À quelle température l'eau pure bout-elle au niveau de la mer ? | 100 °C | 80 °C ; 90 °C ; 120 °C
À quelle température l'eau pure gèle-t-elle ? | 0 °C | 4 °C ; -10 °C ; 10 °C
Quelle est la formule chimique de l'eau ? | H2O | CO2 ; NaCl ; O2
Quelle est la formule chimique du sel de cuisine ? | NaCl | KCl ; H2O ; CaCO3
Quelle est la formule chimique du dioxyde de carbone ? | CO2 | CO ; O3 ; CH4
Quel gaz est le plus abondant dans l'air ? | L'azote | L'oxygène ; Le dioxyde de carbone ; L'argon
Quel est le pH d'une solution neutre à 25 °C ? | 7 | 0 ; 5 ; 14
Quel métal est liquide à température ambiante ? | Le mercure | Le plomb ; L'étain ; Le zinc
Comment appelle-t-on le passage de l'état solide à l'état liquide ? | La fusion | La condensation ; La sublimation ; La solidification
Comment appelle-t-on le passage de l'état liquide à l'état solide ? | La solidification | La fusion ; La vaporisation ; La sublimation
Comment appelle-t-on le passage direct de l'état solide à l'état gazeux ? | La sublimation | La fusion ; L'ébullition ; La liquéfaction
Quelle couche de l'atmosphère nous protège des rayons ultraviolets ? | La couche d'ozone | La couche d'azote ; La couche d'argon ; La couche de vapeur
Comment appelle-t-on l'étude des tremblements de terre ? | La sismologie | La géométrie ; La météorologie ; La minéralogie
Comment appelle-t-on l'étude des êtres vivants ? | La biologie | La géologie ; La physique ; L'astronomie
Comment appelle-t-on l'étude des champignons ? | La mycologie | L'ornithologie ; L'entomologie ; La virologie
Comment appelle-t-on l'étude des insectes ? | L'entomologie | L'étymologie ; La mycologie ; L'ornithologie
Comment appelle-t-on l'étude des oiseaux ? | L'ornithologie | L'entomologie ; L'ichtyologie ; La paléontologie
Comment appelle-t-on l'étude des poissons ? | L'ichtyologie | L'herpétologie ; La botanique ; L'ornithologie
Comment appelle-t-on l'étude des fossiles ? | La paléontologie | L'archéologie ; La minéralogie ; La spéléologie
Quel médecin soigne les maladies du cœur ? | Le cardiologue | Le dermatologue ; Le neurologue ; Le pneumologue
Quel médecin soigne les maladies de la peau ? | Le dermatologue | Le cardiologue ; L'urologue ; Le rhumatologue
Quel médecin soigne les enfants ? | Le pédiatre | Le gériatre ; Le podologue ; Le psychiatre
Quel médecin soigne les yeux ? | L'ophtalmologue | L'oto-rhino-laryngologiste ; L'orthopédiste ; L'oncologue
Quel médecin soigne les cancers ? | L'oncologue | L'ophtalmologue ; Le radiologue ; L'urologue
Quel médecin soigne les personnes âgées ? | Le gériatre | Le pédiatre ; Le généticien ; L'allergologue
Quel groupe sanguin est dit donneur universel pour les globules rouges ? | O négatif | AB positif ; A positif ; B négatif
Quel groupe sanguin est dit receveur universel pour les globules rouges ? | AB positif | O négatif ; A négatif ; B négatif
Quelles cellules du sang transportent l'oxygène ? | Les globules rouges | Les globules blancs ; Les plaquettes ; Les neurones
Quelles cellules du sang défendent l'organisme ? | Les globules blancs | Les globules rouges ; Les plaquettes ; Les ostéocytes
Quel est le plus grand organe du corps humain par sa surface visible ? | La peau | Le foie ; Le cerveau ; L'estomac
Quel animal terrestre est le plus rapide à la course ? | Le guépard | Le lion ; L'antilope ; Le cheval
Quel est le plus gros animal de la planète ? | La baleine bleue | L'éléphant d'Afrique ; Le requin-baleine ; La girafe
Quel animal terrestre est le plus haut ? | La girafe | L'éléphant ; Le chameau ; L'autruche
Combien de pattes a une araignée ? | Huit | Six ; Dix ; Douze
Combien de pattes a un insecte adulte ? | Six | Quatre ; Huit ; Dix
Quel mammifère est capable de voler activement ? | La chauve-souris | L'écureuil volant ; Le galago ; Le pangolin
Comment appelle-t-on un animal qui mange des végétaux ? | Un herbivore | Un carnivore ; Un omnivore ; Un insectivore
Comment appelle-t-on un animal qui mange de tout ? | Un omnivore | Un herbivore ; Un carnivore ; Un granivore
Quel instrument permet d'observer les astres ? | Le télescope | Le microscope ; Le stéthoscope ; Le périscope
Quel instrument permet d'observer les microbes ? | Le microscope | Le télescope ; La loupe de poche ; Le stroboscope
Que montre l'aiguille d'une boussole ? | Le nord magnétique | L'est ; Le zénith ; L'équateur
Quelle force attire les objets vers la Terre ? | La pesanteur | Le magnétisme ; Le frottement ; La tension
Quelle est la vitesse approximative de la lumière dans le vide ? | 300 000 km/s | 30 000 km/s ; 3 000 km/s ; 340 m/s
Quelle est la vitesse approximative du son dans l'air ? | 340 m/s | 34 m/s ; 3 400 m/s ; 300 000 km/s
Quel est l'élément principal de l'acier ? | Le fer | Le cuivre ; L'aluminium ; Le zinc
De quels métaux le bronze est-il principalement composé ? | Cuivre et étain | Cuivre et zinc ; Fer et carbone ; Plomb et argent
De quels métaux le laiton est-il composé ? | Cuivre et zinc | Cuivre et étain ; Fer et nickel ; Or et argent
Quel est le composant principal du verre ? | La silice | Le calcaire ; L'argile ; Le plomb
Comment appelle-t-on la partie centrale de l'atome ? | Le noyau | L'électron ; La molécule ; L'orbite
Quelle particule porte une charge négative ? | L'électron | Le proton ; Le neutron ; Le photon
Quelle particule porte une charge positive ? | Le proton | L'électron ; Le neutron ; Le photon
Quel système d'exploitation a été créé par Linus Torvalds ? | Linux | Windows ; Android ; macOS
Dans un ordinateur, combien de bits contient un octet ? | 8 | 2 ; 10 ; 16
Quel est le système de numération utilisé par les ordinateurs ? | Le binaire | Le décimal ; Le romain ; Le duodécimal
''')

# question | bonne réponse | mauvaises réponses : institutions, économie et société, d'abord ivoiriennes
CIVISME = lignes('''
Quelle est la devise de la Côte d'Ivoire ? | Union - Discipline - Travail | Unité - Travail - Progrès ; Un peuple - Un but - Une foi ; Liberté - Égalité - Fraternité
Quel est l'hymne national de la Côte d'Ivoire ? | L'Abidjanaise | La Concorde ; Le Ditanyè ; La Renaissance
Quelles sont, dans l'ordre depuis la hampe, les couleurs du drapeau ivoirien ? | Orange, blanc, vert | Vert, blanc, orange ; Orange, vert, blanc ; Blanc, orange, vert
Quel animal figure sur les armoiries de la Côte d'Ivoire ? | L'éléphant | Le lion ; Le crocodile ; L'aigle
Quel jour célèbre-t-on l'indépendance de la Côte d'Ivoire ? | Le 7 août | Le 1er mai ; Le 4 avril ; Le 7 décembre
Quelle est la capitale économique de la Côte d'Ivoire ? | Abidjan | Bouaké ; San-Pédro ; Daloa
Quel fut le premier chef-lieu de la colonie de Côte d'Ivoire ? | Grand-Bassam | Bingerville ; Abidjan ; Assinie
Quelles sont les deux chambres du Parlement ivoirien ? | L'Assemblée nationale et le Sénat | L'Assemblée nationale et le Conseil constitutionnel ; Le Sénat et la Cour des comptes ; Le Sénat et le Conseil d'État
Quelle est la durée du mandat présidentiel en Côte d'Ivoire ? | Cinq ans | Quatre ans ; Six ans ; Sept ans
Qui promulgue les lois en Côte d'Ivoire ? | Le président de la République | Le président du Sénat ; Le maire ; Le préfet
Quel pouvoir vote les lois ? | Le pouvoir législatif | Le pouvoir exécutif ; Le pouvoir judiciaire ; Le pouvoir réglementaire
Quel pouvoir rend la justice ? | Le pouvoir judiciaire | Le pouvoir législatif ; Le pouvoir exécutif ; Le pouvoir traditionnel
Quel pouvoir exécute les lois ? | Le pouvoir exécutif | Le pouvoir législatif ; Le pouvoir judiciaire ; Le pouvoir constituant
Quel penseur est associé à la séparation des pouvoirs ? | Montesquieu | Voltaire ; Pascal ; Diderot
Quelle juridiction ivoirienne contrôle la conformité des lois à la Constitution ? | Le Conseil constitutionnel | La Cour des comptes ; Le Conseil d'État ; La Cour d'assises
Quelle institution contrôle la gestion des finances publiques ? | La Cour des comptes | Le Conseil constitutionnel ; La Cour de cassation ; Le Médiateur
Quelle est la plus haute juridiction administrative ivoirienne ? | Le Conseil d'État | La Cour de cassation ; La Cour des comptes ; Le tribunal de commerce
Quelle est la plus haute juridiction ivoirienne en matière civile et pénale ? | La Cour de cassation | Le Conseil d'État ; La Cour d'appel ; Le Conseil constitutionnel
Qui représente l'État dans un département ? | Le préfet | Le maire ; Le député ; Le sénateur
Qui dirige la commune ? | Le maire | Le préfet ; Le sous-préfet ; Le procureur
Comment appelle-t-on le transfert de compétences de l'État à des collectivités élues ? | La décentralisation | La déconcentration ; La centralisation ; La privatisation
Comment appelle-t-on la délégation de pouvoirs à des représentants locaux de l'État ? | La déconcentration | La décentralisation ; La nationalisation ; La dérégulation
Comment appelle-t-on le document qui prévoit les recettes et les dépenses de l'État ? | Le budget | Le bilan ; Le cadastre ; Le décret
Quel texte est au sommet de la hiérarchie des normes internes ? | La Constitution | Le décret ; L'arrêté ; La circulaire
Qui prend un arrêté municipal ? | Le maire | Le député ; Le juge ; Le président de l'Assemblée nationale
Quel est l'âge de la majorité électorale en Côte d'Ivoire ? | 18 ans | 16 ans ; 20 ans ; 21 ans
Comment appelle-t-on une consultation directe du peuple sur un texte ? | Un référendum | Un recensement ; Un sondage ; Un plébiscite royal
Comment appelle-t-on l'opération qui consiste à compter la population ? | Le recensement | Le référendum ; Le cadastre ; L'inventaire
De quel produit agricole la Côte d'Ivoire est-elle le premier producteur mondial ? | Le cacao | Le café ; Le coton ; Le riz
Quel grand port ivoirien se trouve au sud-ouest du pays ? | San-Pédro | Grand-Bassam ; Dabou ; Jacqueville
Quel fleuve ivoirien a pour affluents la Marahoué et le N'Zi ? | Le Bandama | La Comoé ; Le Sassandra ; Le Cavally
Quel barrage a été mis en service en 2017 sur le Sassandra ? | Soubré | Kossou ; Ayamé ; Taabo
Quel barrage a créé le plus grand lac artificiel de Côte d'Ivoire ? | Kossou | Ayamé ; Soubré ; Fayé
Quelle ville ivoirienne est surnommée la « cité des 18 montagnes » ? | Man | Odienné ; Korhogo ; Touba
Quelle ville ivoirienne est au cœur du pays sénoufo ? | Korhogo | Gagnoa ; Aboisso ; Sassandra
Quelle ville ivoirienne est classée au patrimoine mondial de l'UNESCO depuis 2012 ? | Grand-Bassam | Bingerville ; Korhogo ; Dabou
Quelle danse de masques sénoufo est surnommée « danse de l'homme-panthère » ? | Le boloye | Le zaouli ; Le goli ; Le zouglou
De quel peuple vient le masque zaouli, inscrit au patrimoine immatériel ? | Les Gouro | Les Baoulé ; Les Agni ; Les Lobi
Quel genre musical ivoirien est né chez les étudiants d'Abidjan vers 1990 ? | Le zouglou | Le mbalax ; Le highlife ; Le soukous
Quel plat ivoirien est fait de semoule de manioc fermentée ? | L'attiéké | Le foutou ; Le placali ; Le kédjénou
Quelle fête traditionnelle est célébrée par les N'Zima de Grand-Bassam ? | L'Abissa | La Tabaski ; Le Dipri ; Le Popo carnaval
Quelle ville ivoirienne accueille le Popo carnaval ? | Bonoua | Bouaké ; Adzopé ; Tiassalé
Quelle reine est liée à l'origine légendaire du peuple baoulé ? | Abla Pokou | Amina de Zaria ; Ranavalona ; Yaa Asantewaa
À quel groupe ethnolinguistique appartiennent les Baoulé et les Agni ? | Akan | Krou ; Gour ; Mandé
À quel groupe ethnolinguistique appartiennent les Bété ? | Krou | Akan ; Gour ; Mandé
À quel groupe ethnolinguistique appartiennent les Sénoufo ? | Gour | Krou ; Akan ; Mandé
À quel groupe ethnolinguistique appartiennent les Dan, ou Yacouba ? | Mandé | Akan ; Krou ; Gour
Quel océan ou golfe borde la Côte d'Ivoire au sud ? | Le golfe de Guinée | La mer Rouge ; L'océan Indien ; La Méditerranée
Quelle est la superficie approximative de la Côte d'Ivoire ? | 322 000 km² | 122 000 km² ; 522 000 km² ; 1 220 000 km²
Quel est le point culminant de la Côte d'Ivoire ? | Le mont Nimba | Le mont Tonkpi ; Le mont Korhogo ; Le mont Niangbo
Comment appelle-t-on la hausse générale et durable des prix ? | L'inflation | La déflation ; La récession ; La dévaluation
Comment appelle-t-on la baisse générale et durable des prix ? | La déflation | L'inflation ; La croissance ; La spéculation
Comment appelle-t-on la diminution de la valeur officielle d'une monnaie ? | La dévaluation | La réévaluation ; L'inflation ; La déflation
Comment appelle-t-on l'excédent des exportations sur les importations ? | Un excédent commercial | Un déficit commercial ; Un déficit budgétaire ; Une récession
Comment appelle-t-on l'achat de marchandises à l'étranger ? | L'importation | L'exportation ; La délocalisation ; Le transit
Quel impôt est payé par le consommateur lors de ses achats ? | La TVA | L'impôt foncier ; La patente ; L'impôt sur les sociétés
Quel service perçoit les droits à l'entrée des marchandises ? | La douane | La mairie ; La poste ; Le cadastre
Quel document constate la naissance d'une personne ? | L'acte de naissance | Le passeport ; Le casier judiciaire ; Le permis de conduire
Quel service public enregistre naissances, mariages et décès ? | L'état civil | Le cadastre ; Le greffe ; La douane
Combien de membres permanents compte le Conseil de sécurité de l'ONU ? | Cinq | Quatre ; Dix ; Quinze
Combien de membres au total compte le Conseil de sécurité de l'ONU ? | Quinze | Cinq ; Dix ; Vingt
Lequel de ces pays est membre permanent du Conseil de sécurité ? | La Chine | L'Allemagne ; Le Japon ; L'Inde
Quel jour célèbre-t-on la Journée internationale des droits des femmes ? | Le 8 mars | Le 1er mai ; Le 25 mai ; Le 10 décembre
Quel jour célèbre-t-on la Journée des droits de l'homme ? | Le 10 décembre | Le 8 mars ; Le 16 juin ; Le 1er décembre
Quel jour célèbre-t-on la Journée mondiale de lutte contre le sida ? | Le 1er décembre | Le 25 avril ; Le 7 avril ; Le 31 mai
Quel jour célèbre-t-on la Journée de l'Afrique ? | Le 25 mai | Le 16 juin ; Le 9 juillet ; Le 8 mars
Quel jour célèbre-t-on la Journée de l'enfant africain ? | Le 16 juin | Le 25 mai ; Le 1er juin ; Le 20 octobre
Quel jour célèbre-t-on la fête du Travail ? | Le 1er mai | Le 8 mai ; Le 1er mars ; Le 14 juillet
Quel jour célèbre-t-on la Journée mondiale de l'environnement ? | Le 5 juin | Le 22 avril ; Le 22 mars ; Le 16 octobre
Quel jour célèbre-t-on la Journée mondiale de l'eau ? | Le 22 mars | Le 5 juin ; Le 8 mars ; Le 16 octobre
Quel jour célèbre-t-on la Journée mondiale de la santé ? | Le 7 avril | Le 25 avril ; Le 1er décembre ; Le 12 mai
Quel jour célèbre-t-on la Journée mondiale des enseignants ? | Le 5 octobre | Le 8 septembre ; Le 1er juin ; Le 20 novembre
''')

# question | bonne réponse | mauvaises réponses : géographie physique et sports
GEO_SPORT = lignes('''
Quel est le plus long fleuve d'Afrique ? | Le Nil | Le Niger ; Le Congo ; Le Zambèze
Quel est le plus haut sommet d'Afrique ? | Le Kilimandjaro | Le mont Kenya ; Le mont Cameroun ; Le Ruwenzori
Quel est le plus haut sommet du monde ? | L'Everest | Le K2 ; Le mont Blanc ; L'Aconcagua
Quel est le plus grand désert chaud du monde ? | Le Sahara | Le Kalahari ; Le Gobi ; Le désert du Namib
Quel est le plus grand lac d'Afrique ? | Le lac Victoria | Le lac Tchad ; Le lac Tanganyika ; Le lac Malawi
Quel est le plus vaste océan ? | L'océan Pacifique | L'océan Atlantique ; L'océan Indien ; L'océan Arctique
Quel est le plus grand pays du monde par la superficie ? | La Russie | Le Canada ; La Chine ; Les États-Unis
Quel est le plus petit État du monde ? | Le Vatican | Monaco ; Nauru ; Saint-Marin
Quel est le plus grand pays d'Afrique par la superficie ? | L'Algérie | Le Soudan ; La République démocratique du Congo ; La Libye
Quel est le pays le plus peuplé d'Afrique ? | Le Nigeria | L'Éthiopie ; L'Égypte ; L'Afrique du Sud
Quelle est la plus grande île d'Afrique ? | Madagascar | Zanzibar ; Maurice ; Bioko
Quelle est la plus grande île du monde, hors continents ? | Le Groenland | Madagascar ; Bornéo ; La Nouvelle-Guinée
Quel détroit sépare l'Espagne du Maroc ? | Le détroit de Gibraltar | Le détroit de Béring ; Le Bosphore ; Le détroit d'Ormuz
Quel détroit sépare l'Asie de l'Amérique ? | Le détroit de Béring | Le détroit de Magellan ; Le détroit de Malacca ; Le détroit de Gibraltar
Quel canal relie la mer Rouge à la Méditerranée ? | Le canal de Suez | Le canal de Panama ; Le canal de Kiel ; Le canal de Corinthe
Quel canal relie l'Atlantique au Pacifique ? | Le canal de Panama | Le canal de Suez ; Le canal du Midi ; Le canal de Kiel
Quelle mer sépare l'Europe de l'Afrique ? | La Méditerranée | La mer Noire ; La mer Rouge ; La mer Baltique
Quelle ligne imaginaire partage la Terre en deux hémisphères nord et sud ? | L'équateur | Le méridien de Greenwich ; Le tropique du Cancer ; Le cercle polaire
Dans quel océan se trouve Maurice ? | L'océan Indien | L'océan Atlantique ; L'océan Pacifique ; L'océan Arctique
Quel fleuve traverse Paris ? | La Seine | La Loire ; Le Rhône ; La Garonne
Quel fleuve traverse Londres ? | La Tamise | La Seine ; Le Danube ; Le Rhin
Quel fleuve traverse Budapest et Vienne ? | Le Danube | Le Rhin ; L'Elbe ; La Volga
Quel fleuve traverse Le Caire ? | Le Nil | L'Euphrate ; Le Niger ; Le Jourdain
Quel fleuve traverse Niamey ? | Le Niger | Le Sénégal ; La Volta ; Le Bandama
Quel fleuve sépare Kinshasa de Brazzaville ? | Le Congo | Le Niger ; Le Zambèze ; L'Oubangui
Quel fleuve traverse Bagdad ? | Le Tigre | Le Nil ; L'Indus ; Le Gange
Quel fleuve alimente le lac de barrage d'Akosombo ? | La Volta | Le Niger ; Le Bandama ; La Comoé
Sur quel fleuve se trouvent les chutes Victoria ? | Le Zambèze | Le Congo ; Le Limpopo ; Le Nil
Quel est le plus long fleuve d'Europe ? | La Volga | Le Danube ; Le Rhin ; La Seine
Quelle chaîne de montagnes sépare la France de l'Espagne ? | Les Pyrénées | Les Alpes ; Les Carpates ; Le Jura
Dans quelle chaîne se trouve l'Everest ? | L'Himalaya | Les Andes ; Les Rocheuses ; L'Atlas
Quelle chaîne de montagnes longe l'ouest de l'Amérique du Sud ? | Les Andes | Les Rocheuses ; L'Himalaya ; L'Oural
Quelle chaîne de montagnes traverse le Maroc ? | L'Atlas | Les Andes ; Le Drakensberg ; Le Caucase
Quel pays a organisé la première Coupe du monde de football en 1930 ? | L'Uruguay | Le Brésil ; L'Italie ; La France
Quel pays a remporté la Coupe du monde de football en 1998 ? | La France | Le Brésil ; L'Italie ; L'Allemagne
Quel pays a remporté la Coupe du monde de football en 2002 ? | Le Brésil | L'Allemagne ; La Turquie ; La France
Quel pays a remporté la Coupe du monde de football en 2006 ? | L'Italie | La France ; L'Allemagne ; Le Portugal
Quel pays a remporté la Coupe du monde de football en 2010 ? | L'Espagne | Les Pays-Bas ; L'Allemagne ; L'Uruguay
Quel pays a remporté la Coupe du monde de football en 2014 ? | L'Allemagne | L'Argentine ; Le Brésil ; Les Pays-Bas
Quel pays a remporté la Coupe du monde de football en 2018 ? | La France | La Croatie ; La Belgique ; L'Angleterre
Quel pays a remporté la Coupe du monde de football en 2022 ? | L'Argentine | La France ; La Croatie ; Le Maroc
Quel pays a accueilli la Coupe du monde de football en 2010 ? | L'Afrique du Sud | Le Brésil ; L'Allemagne ; Le Maroc
Quel pays a accueilli la Coupe du monde de football en 2014 ? | Le Brésil | La Russie ; L'Afrique du Sud ; Le Mexique
Quel pays a accueilli la Coupe du monde de football en 2018 ? | La Russie | Le Qatar ; Le Brésil ; La France
Quel pays a accueilli la Coupe du monde de football en 2022 ? | Le Qatar | La Russie ; Les Émirats arabes unis ; L'Arabie saoudite
Quel pays a remporté la CAN de football en 1992 ? | La Côte d'Ivoire | Le Ghana ; Le Nigeria ; Le Cameroun
Quel pays a remporté la CAN de football en 2012 ? | La Zambie | La Côte d'Ivoire ; Le Ghana ; Le Mali
Quel pays a remporté la CAN de football en 2013 ? | Le Nigeria | Le Burkina Faso ; Le Mali ; Le Ghana
Quel pays a remporté la CAN de football en 2015 ? | La Côte d'Ivoire | Le Ghana ; La Guinée équatoriale ; L'Algérie
Quel pays a remporté la CAN de football en 2017 ? | Le Cameroun | L'Égypte ; Le Gabon ; Le Sénégal
Quel pays a remporté la CAN de football en 2019 ? | L'Algérie | Le Sénégal ; L'Égypte ; Le Nigeria
Quel pays a remporté la CAN de football disputée en 2022 au Cameroun ? | Le Sénégal | L'Égypte ; Le Cameroun ; Le Burkina Faso
Quel pays a accueilli et remporté la CAN de football disputée début 2024 ? | La Côte d'Ivoire | Le Nigeria ; Le Sénégal ; Le Maroc
Quelle ville a accueilli les premiers Jeux olympiques modernes en 1896 ? | Athènes | Paris ; Londres ; Rome
Quelle ville a accueilli les Jeux olympiques d'été de 2008 ? | Pékin | Athènes ; Londres ; Sydney
Quelle ville a accueilli les Jeux olympiques d'été de 2012 ? | Londres | Pékin ; Rio de Janeiro ; Paris
Quelle ville a accueilli les Jeux olympiques d'été de 2016 ? | Rio de Janeiro | Tokyo ; Londres ; Buenos Aires
Quelle ville a accueilli les Jeux olympiques d'été de 2024 ? | Paris | Los Angeles ; Tokyo ; Rome
Combien d'anneaux compte le drapeau olympique ? | Cinq | Quatre ; Six ; Sept
Combien de joueurs une équipe de football aligne-t-elle sur le terrain ? | 11 | 10 ; 12 ; 13
Combien de joueurs une équipe de basket-ball aligne-t-elle sur le terrain ? | 5 | 6 ; 7 ; 11
Combien de joueurs une équipe de handball aligne-t-elle sur le terrain ? | 7 | 5 ; 6 ; 11
Combien de joueurs une équipe de volley-ball aligne-t-elle sur le terrain ? | 6 | 5 ; 7 ; 9
Combien de joueurs une équipe de rugby à XV aligne-t-elle ? | 15 | 11 ; 13 ; 7
Quelle est la distance d'un marathon ? | 42,195 km | 40 km ; 21,1 km ; 50 km
Dans quel sport s'affronte-t-on sur un tatami en judogi ? | Le judo | La boxe ; L'escrime ; Le tennis
Dans quel sport utilise-t-on un fleuret ? | L'escrime | Le golf ; Le tir à l'arc ; Le hockey
Dans quel sport peut-on réaliser un « ace » au service ? | Le tennis | Le football ; Le cyclisme ; La natation
''')
