"""Faits de langue anglaise. Colonnes séparées par « | »."""
from .base import lignes

# thème | anglais = français ; ...
_MOTS = {
    'travail et administration': '''employee = un employé ; employer = un employeur ; office = un bureau ; meeting = une réunion ; deadline = une date limite ;
salary = un salaire ; skill = une compétence ; training = une formation ; contract = un contrat ; report = un rapport ; holiday = un jour férié ;
retirement = la retraite ; unemployment = le chômage ; civil servant = un fonctionnaire ; application form = un formulaire de candidature ;
strike = une grève ; trade union = un syndicat ; job interview = un entretien d'embauche ; colleague = un collègue ; manager = un responsable ;
staff = le personnel ; workshop = un atelier ; file = un dossier ; signature = une signature ; stamp = un tampon ; complaint = une réclamation''',
    'économie et droit': '''law = une loi ; tax = un impôt ; budget = un budget ; income = un revenu ; loan = un prêt ; debt = une dette ; bank account = un compte bancaire ;
growth = la croissance ; trade = le commerce ; market = un marché ; customer = un client ; price = un prix ; invoice = une facture ; judge = un juge ;
lawyer = un avocat ; court = un tribunal ; crime = un crime ; fine = une amende ; witness = un témoin ; evidence = une preuve ; right = un droit ;
duty = un devoir ; election = une élection ; citizen = un citoyen ; government = un gouvernement ; mayor = un maire ; freedom = la liberté ;
wealth = la richesse ; poverty = la pauvreté ; development = le développement''',
    'famille et corps': '''brother = un frère ; sister = une sœur ; daughter = une fille (de ses parents) ; son = un fils ; husband = un mari ; wife = une épouse ;
uncle = un oncle ; aunt = une tante ; nephew = un neveu ; niece = une nièce ; child = un enfant ; head = la tête ; hand = la main ; foot = le pied ;
eye = l'œil ; ear = l'oreille ; mouth = la bouche ; tooth = la dent ; heart = le cœur ; back = le dos ; knee = le genou ; shoulder = l'épaule ;
finger = le doigt ; neck = le cou ; skin = la peau ; blood = le sang ; bone = l'os ; illness = une maladie ; nurse = une infirmière ; fever = la fièvre''',
    'vie quotidienne': '''house = une maison ; kitchen = une cuisine ; bedroom = une chambre ; roof = un toit ; window = une fenêtre ; door = une porte ; key = une clé ;
chair = une chaise ; bed = un lit ; spoon = une cuillère ; knife = un couteau ; fork = une fourchette ; bread = le pain ; water = l'eau ; milk = le lait ;
rice = le riz ; meat = la viande ; fish = le poisson ; chicken = le poulet ; egg = un œuf ; fruit = un fruit ; vegetable = un légume ; sugar = le sucre ;
salt = le sel ; breakfast = le petit déjeuner ; dinner = le dîner ; shirt = une chemise ; shoe = une chaussure ; trousers = un pantalon ; hat = un chapeau''',
    'nature et animaux': '''rain = la pluie ; sun = le soleil ; wind = le vent ; cloud = un nuage ; river = une rivière ; sea = la mer ; forest = une forêt ; mountain = une montagne ;
tree = un arbre ; leaf = une feuille ; flower = une fleur ; seed = une graine ; crop = une récolte ; soil = la terre, le sol ; drought = une sécheresse ;
flood = une inondation ; dog = un chien ; cat = un chat ; cow = une vache ; goat = une chèvre ; sheep = un mouton ; horse = un cheval ; bird = un oiseau ;
snake = un serpent ; elephant = un éléphant ; monkey = un singe ; bee = une abeille ; ant = une fourmi ; mosquito = un moustique ; pollution = la pollution''',
    'ville, voyages et école': '''street = une rue ; road = une route ; bridge = un pont ; car = une voiture ; bus = un autobus ; plane = un avion ; boat = un bateau ; train = un train ;
ticket = un billet ; luggage = les bagages ; station = une gare ; airport = un aéroport ; map = une carte ; trip = un voyage ; school = une école ;
teacher = un enseignant ; pupil = un élève ; lesson = une leçon ; book = un livre ; library = une bibliothèque ; bookshop = une librairie ; pen = un stylo ;
pencil = un crayon ; blackboard = un tableau noir ; knowledge = la connaissance ; degree = un diplôme universitaire ; church = une église ; hospital = un hôpital ;
police station = un commissariat ; town hall = une mairie''',
    'adjectifs': '''heavy = lourd ; light = léger ; cheap = bon marché ; expensive = cher ; empty = vide ; full = plein ; hungry = affamé ; thirsty = assoiffé ; tired = fatigué ;
busy = occupé ; careful = prudent ; dangerous = dangereux ; useful = utile ; useless = inutile ; clever = intelligent ; stupid = stupide ; strong = fort ; weak = faible ;
rich = riche ; poor = pauvre ; early = en avance ; late = en retard ; noisy = bruyant ; quiet = silencieux ; dirty = sale ; clean = propre ; sick = malade ; healthy = en bonne santé ;
proud = fier ; angry = en colère ; happy = heureux ; sad = triste ; deep = profond ; wide = large ; narrow = étroit ; thick = épais ; thin = mince ; sharp = tranchant ;
brave = courageux ; lazy = paresseux ; polite = poli ; rude = grossier ; honest = honnête ; available = disponible ; reliable = fiable ; blind = aveugle ; deaf = sourd''',
    'verbes': '''to accept = accepter ; to refuse = refuser ; to borrow = emprunter ; to lend = prêter ; to buy = acheter ; to sell = vendre ; to win = gagner ; to lose = perdre ;
to open = ouvrir ; to close = fermer ; to push = pousser ; to pull = tirer ; to laugh = rire ; to cry = pleurer ; to sleep = dormir ; to wake up = se réveiller ; to teach = enseigner ;
to learn = apprendre ; to build = construire ; to destroy = détruire ; to remember = se souvenir ; to forget = oublier ; to choose = choisir ; to send = envoyer ; to receive = recevoir ;
to improve = améliorer ; to increase = augmenter ; to decrease = diminuer ; to explain = expliquer ; to hire = embaucher ; to dismiss = licencier ; to apply for = postuler à ;
to attend = assister à ; to succeed = réussir ; to fail = échouer ; to avoid = éviter ; to carry = porter ; to wait = attendre ; to walk = marcher ; to swim = nager ; to drive = conduire ;
to steal = voler (dérober) ; to fly = voler (dans les airs) ; to save = économiser ; to spend = dépenser ; to share = partager ; to believe = croire ; to hope = espérer ; to fear = craindre ;
to allow = autoriser ; to forbid = interdire ; to grow = grandir''',
}
VOCABULAIRE = [[c.strip() for c in paire.split('=')] + [theme] for theme, mots in _MOTS.items() for paire in mots.replace('\n', ' ').split(' ; ')]

# base | prétérit | participe passé | 3e personne | -ing | français
IRREGULIERS = lignes('''
be | was | been | is | being | être
become | became | become | becomes | becoming | devenir
begin | began | begun | begins | beginning | commencer
bite | bit | bitten | bites | biting | mordre
blow | blew | blown | blows | blowing | souffler
break | broke | broken | breaks | breaking | casser
bring | brought | brought | brings | bringing | apporter
build | built | built | builds | building | construire
buy | bought | bought | buys | buying | acheter
catch | caught | caught | catches | catching | attraper
choose | chose | chosen | chooses | choosing | choisir
come | came | come | comes | coming | venir
cost | cost | cost | costs | costing | coûter
cut | cut | cut | cuts | cutting | couper
deal | dealt | dealt | deals | dealing | traiter
dig | dug | dug | digs | digging | creuser
do | did | done | does | doing | faire
draw | drew | drawn | draws | drawing | dessiner
drink | drank | drunk | drinks | drinking | boire
drive | drove | driven | drives | driving | conduire
eat | ate | eaten | eats | eating | manger
fall | fell | fallen | falls | falling | tomber
feed | fed | fed | feeds | feeding | nourrir
feel | felt | felt | feels | feeling | ressentir
fight | fought | fought | fights | fighting | combattre
find | found | found | finds | finding | trouver
fly | flew | flown | flies | flying | voler (dans les airs)
forbid | forbade | forbidden | forbids | forbidding | interdire
forget | forgot | forgotten | forgets | forgetting | oublier
forgive | forgave | forgiven | forgives | forgiving | pardonner
freeze | froze | frozen | freezes | freezing | geler
give | gave | given | gives | giving | donner
go | went | gone | goes | going | aller
grow | grew | grown | grows | growing | grandir
have | had | had | has | having | avoir
hear | heard | heard | hears | hearing | entendre
hide | hid | hidden | hides | hiding | cacher
hold | held | held | holds | holding | tenir
keep | kept | kept | keeps | keeping | garder
know | knew | known | knows | knowing | savoir, connaître
lead | led | led | leads | leading | mener
leave | left | left | leaves | leaving | quitter
lend | lent | lent | lends | lending | prêter
lose | lost | lost | loses | losing | perdre
make | made | made | makes | making | fabriquer
meet | met | met | meets | meeting | rencontrer
pay | paid | paid | pays | paying | payer
put | put | put | puts | putting | mettre
read | read | read | reads | reading | lire
ride | rode | ridden | rides | riding | monter (à cheval, à vélo)
ring | rang | rung | rings | ringing | sonner
rise | rose | risen | rises | rising | s'élever
run | ran | run | runs | running | courir
say | said | said | says | saying | dire
see | saw | seen | sees | seeing | voir
sell | sold | sold | sells | selling | vendre
send | sent | sent | sends | sending | envoyer
shake | shook | shaken | shakes | shaking | secouer
shoot | shot | shot | shoots | shooting | tirer (avec une arme)
sing | sang | sung | sings | singing | chanter
sink | sank | sunk | sinks | sinking | couler
sit | sat | sat | sits | sitting | s'asseoir
sleep | slept | slept | sleeps | sleeping | dormir
speak | spoke | spoken | speaks | speaking | parler
spend | spent | spent | spends | spending | dépenser
stand | stood | stood | stands | standing | se tenir debout
steal | stole | stolen | steals | stealing | voler (dérober)
swim | swam | swum | swims | swimming | nager
take | took | taken | takes | taking | prendre
teach | taught | taught | teaches | teaching | enseigner
tear | tore | torn | tears | tearing | déchirer
tell | told | told | tells | telling | raconter
think | thought | thought | thinks | thinking | penser
throw | threw | thrown | throws | throwing | lancer
understand | understood | understood | understands | understanding | comprendre
wake | woke | woken | wakes | waking | réveiller
wear | wore | worn | wears | wearing | porter (un vêtement)
win | won | won | wins | winning | gagner
write | wrote | written | writes | writing | écrire
''')

# mot | contraire
CONTRAIRES = lignes('''
big | small
hot | cold
young | old
easy | difficult
heavy | light
rich | poor
early | late
open | closed
full | empty
fast | slow
strong | weak
clean | dirty
cheap | expensive
safe | dangerous
true | false
wet | dry
high | low
long | short
wide | narrow
thick | thin
deep | shallow
noisy | quiet
happy | sad
polite | rude
brave | cowardly
lazy | hardworking
generous | selfish
guilty | innocent
useful | useless
careful | careless
possible | impossible
legal | illegal
regular | irregular
patient | impatient
honest | dishonest
public | private
modern | ancient
married | single
alive | dead
asleep | awake
beautiful | ugly
sharp | blunt
temporary | permanent
victory | defeat
war | peace
success | failure
strength | weakness
friend | enemy
beginning | end
question | answer
wealth | poverty
truth | lie
birth | death
entrance | exit
increase | decrease
accept | refuse
buy | sell
win | lose
push | pull
remember | forget
arrive | depart
build | destroy
laugh | cry
borrow | lend
love | hate
start | finish
raise | lower
allow | forbid
attack | defend
always | never
before | after
above | below
inside | outside
upstairs | downstairs
nothing | everything
''')

# mot | synonyme
SYNONYMES = lignes('''
begin | start
big | large
buy | purchase
clever | intelligent
end | finish
fast | quick
glad | happy
help | assist
ill | sick
important | significant
job | occupation
reply | answer
rich | wealthy
right | correct
shut | close
speak | talk
wrong | incorrect
error | mistake
choose | select
need | require
permit | allow
get | obtain
keep | retain
strange | odd
quiet | silent
difficult | hard
famous | well-known
gather | collect
hide | conceal
huge | enormous
lucky | fortunate
angry | furious
attempt | try
brave | courageous
amusing | funny
repair | mend
rubbish | garbage
salary | wage
seaside | coast
illness | disease
freedom | liberty
start | commence
vanish | disappear
annual | yearly
entire | whole
modern | contemporary
tremble | shake
unhappy | sad
present | gift
holiday | vacation
''')

# singulier | pluriel
PLURIELS = lignes('''
child | children
man | men
woman | women
foot | feet
tooth | teeth
mouse | mice
goose | geese
ox | oxen
person | people
knife | knives
wife | wives
life | lives
leaf | leaves
wolf | wolves
shelf | shelves
thief | thieves
half | halves
loaf | loaves
city | cities
country | countries
baby | babies
lady | ladies
story | stories
family | families
party | parties
duty | duties
day | days
key | keys
boy | boys
monkey | monkeys
toy | toys
box | boxes
bus | buses
watch | watches
church | churches
dish | dishes
glass | glasses
tax | taxes
potato | potatoes
tomato | tomatoes
hero | heroes
piano | pianos
photo | photos
roof | roofs
chief | chiefs
sheep | sheep
deer | deer
series | series
species | species
crisis | crises
analysis | analyses
basis | bases
phenomenon | phenomena
criterion | criteria
''')

# adjectif | comparatif | superlatif
COMPARATIFS = lignes('''
good | better | the best
bad | worse | the worst
big | bigger | the biggest
small | smaller | the smallest
tall | taller | the tallest
short | shorter | the shortest
old | older | the oldest
young | younger | the youngest
fast | faster | the fastest
slow | slower | the slowest
cheap | cheaper | the cheapest
strong | stronger | the strongest
weak | weaker | the weakest
rich | richer | the richest
poor | poorer | the poorest
hot | hotter | the hottest
cold | colder | the coldest
thin | thinner | the thinnest
fat | fatter | the fattest
long | longer | the longest
high | higher | the highest
deep | deeper | the deepest
easy | easier | the easiest
happy | happier | the happiest
heavy | heavier | the heaviest
busy | busier | the busiest
dirty | dirtier | the dirtiest
noisy | noisier | the noisiest
lucky | luckier | the luckiest
early | earlier | the earliest
large | larger | the largest
wide | wider | the widest
safe | safer | the safest
nice | nicer | the nicest
expensive | more expensive | the most expensive
difficult | more difficult | the most difficult
beautiful | more beautiful | the most beautiful
important | more important | the most important
interesting | more interesting | the most interesting
dangerous | more dangerous | the most dangerous
comfortable | more comfortable | the most comfortable
intelligent | more intelligent | the most intelligent
careful | more careful | the most careful
modern | more modern | the most modern
useful | more useful | the most useful
popular | more popular | the most popular
''')

# phrase à trou | réponse | autres
PREPOSITIONS = lignes('''
She is good ___ mathematics. | at | in ; on ; for
He is interested ___ politics. | in | at ; on ; for
They depend ___ their parents. | on | of ; at ; in
I am looking ___ my keys; I have lost them. | for | to ; in ; by
We are waiting ___ the bus. | for | to ; on ; by
Listen ___ the teacher, please. | to | at ; for ; on
She is afraid ___ snakes. | of | from ; by ; at
He is married ___ a doctor. | to | with ; at ; by
This book belongs ___ me. | to | at ; for ; of
The office opens ___ eight o'clock. | at | on ; in ; to
The meeting is ___ Monday. | on | in ; at ; by
Independence Day is ___ August. | in | on ; at ; to
He was born ___ 1990. | in | on ; at ; since
She has lived here ___ 2010. | since | for ; during ; from
She has lived here ___ ten years. | for | since ; during ; from
They travelled ___ plane. | by | with ; in ; at
The letter was written ___ the manager. | by | with ; from ; of
He congratulated me ___ my success. | on | at ; to ; by
I agree ___ you. | with | to ; at ; of
He apologised ___ being late. | for | of ; to ; with
She is responsible ___ the budget. | for | of ; to ; at
He succeeded ___ passing the exam. | in | to ; at ; for
They arrived ___ the airport on time. | at | to ; on ; for
They arrived ___ Abidjan yesterday. | in | to ; at ; on
He is capable ___ doing it. | of | to ; for ; at
She is proud ___ her son. | of | for ; by ; with
Thank you ___ your help. | for | of ; to ; with
He insisted ___ paying. | on | to ; for ; at
The picture is ___ the wall. | on | in ; at ; to
We have lunch ___ noon. | at | on ; in ; to
They suffer ___ malaria. | from | of ; by ; with
He was accused ___ theft. | of | for ; by ; with
The cat is hiding ___ the table, on the floor. | under | on ; above ; into
He walked ___ the room and sat down. | into | at ; on ; of
''')

# verbe à particule | sens
PARTICULES = lignes('''
to give up | abandonner
to look after | s'occuper de
to look for | chercher
to look forward to | attendre avec impatience
to put off | reporter
to put on | enfiler (un vêtement)
to take off | décoller
to turn on | allumer
to turn off | éteindre
to turn down | refuser (une offre)
to get up | se lever
to wake up | se réveiller
to sit down | s'asseoir
to fill in | remplir (un formulaire)
to find out | découvrir
to carry on | continuer
to carry out | exécuter (une tâche)
to call off | annuler
to set up | créer (une entreprise)
to run out of | ne plus avoir de
to break down | tomber en panne
to bring up | élever (un enfant)
to come back | revenir
to go out | sortir
to grow up | grandir
to hurry up | se dépêcher
to throw away | jeter (à la poubelle)
to get on with | bien s'entendre avec
to keep on | persister à
to deal with | traiter (un problème)
to pick up | ramasser
to slow down | ralentir
to speak up | parler plus fort
to try on | essayer (un vêtement)
to write down | noter
''')

# pays | nationalité
NATIONALITES = lignes('''
France | French
Germany | German
Spain | Spanish
Italy | Italian
Portugal | Portuguese
Ireland | Irish
Scotland | Scottish
England | English
Wales | Welsh
Switzerland | Swiss
Belgium | Belgian
the Netherlands | Dutch
Denmark | Danish
Sweden | Swedish
Norway | Norwegian
Finland | Finnish
Poland | Polish
Greece | Greek
Turkey | Turkish
Russia | Russian
China | Chinese
Japan | Japanese
India | Indian
Pakistan | Pakistani
Thailand | Thai
Vietnam | Vietnamese
Egypt | Egyptian
Morocco | Moroccan
Nigeria | Nigerian
Ghana | Ghanaian
Côte d'Ivoire | Ivorian
Senegal | Senegalese
Mali | Malian
Kenya | Kenyan
Ethiopia | Ethiopian
South Africa | South African
Canada | Canadian
Mexico | Mexican
Brazil | Brazilian
Peru | Peruvian
Cuba | Cuban
Australia | Australian
''')

# phrase ou question | réponse | autres
USAGES = lignes('''
How ___ water do you drink every day? | much | many ; lot ; few
How ___ students are there in the class? | many | much ; long ; often
There isn't ___ sugar left. | any | some ; no ; many
Would you like ___ tea? | some | many ; few ; a
He speaks English very ___. | well | good ; goodly ; best
She works very ___ to pass her exam. | hard | hardly ; hardness ; harder than
He is the man ___ lives next door. | who | which ; whose ; whom
This is the house ___ I was born. | where | which ; who ; when
The woman ___ car was stolen called the police. | whose | who ; whom ; which
The book ___ is on the table is mine. | which | who ; whose ; where
___ is your name? | What | Who ; Where ; How
___ old are you? | How | What ; Who ; Which
___ do you live? — In Abidjan. | Where | When ; Who ; Why
___ are you late? — Because of the traffic. | Why | Where ; Who ; What
___ do you go to the gym? — Twice a week. | How often | How long ; How far ; How much
___ is it from here to Bouaké? — 350 km. | How far | How long ago ; How often ; How many
This pen is not yours, it is ___. | mine | my ; me ; I
Give it to ___, please. They are waiting. | them | they ; their ; theirs
He hurt ___ while playing football. | himself | herself ; itself ; themselves
Neither Koffi ___ Awa came to the party. | nor | or ; and ; but
Either you leave ___ I call the police. | or | nor ; and ; but
He is rich, ___ he is not happy. | but | so ; because ; or
It was raining, ___ I took an umbrella. | so | but ; because ; although
___ it was raining, we went out. | Although | Because of ; Despite ; So
___ the rain, we went out. | Despite | Although ; Because ; So
I stayed at home ___ I was sick. | because | so ; although ; but
He is ___ tired to work. | too | enough ; so much ; very much
He is not old ___ to vote. | enough | too ; so ; very
She sings as well ___ her sister. | as | than ; like ; that
This exercise is the same ___ yesterday's. | as | than ; like that ; with
I have ___ finished my work; I don't need more time. | already | yet ; ever ; still not
Have you ___ been to Ghana? | ever | never ; yet ; still
I haven't finished ___. | yet | already ; still ; ever
He ___ smokes; he hates tobacco. | never | always ; often ; usually
There ___ two chairs in the room. | are | is ; has ; have
There ___ a problem with the printer. | is | are ; has ; have
Let's ___ to the cinema. | go | to go ; going ; goes
I enjoy ___ books. | reading | read ; to reading ; reads
I want ___ a doctor. | to become | become ; becoming ; became
He made me ___ for an hour. | wait | to wait ; waiting ; waited
She avoided ___ the question. | answering | to answer ; answer ; answered
He decided ___ early. | to leave | leaving ; leave ; left
Stop ___ so much noise! | making | to making ; make ; made
I am used to ___ up early. | getting | get ; got ; gets
Would you mind ___ the window? | opening | to open ; open ; opened
''')
