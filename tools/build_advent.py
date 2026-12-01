#!/usr/bin/env python3
"""Builds Lumen/Resources/advent.json: the seasonal Advent Journey, "The Road to the Manger".

Usage: python3 tools/build_advent.py <KJV.json> <SpaRV.json> <web_json_dir>
Same public-domain sources as tools/build_content.py. Scripture text is never typed by hand.

It lives in its own file so the seasonal route can be edited (or retired after Christmas)
without regenerating the main catalog. ContentStore merges every journey file it finds.

24 days, one per day of December up to Christmas Eve, in the four movements of Advent:
watching in hope, preparing the way, rejoicing, and Mary and Joseph's "yes". The checks ask
what a passage means, never to recall a missing word.
"""
import json, re, sys, os

kjv_path, rv_path, web_dir = sys.argv[1:4]
OUT = os.path.join(os.path.dirname(__file__), "..", "Lumen", "Resources", "advent.json")

BOOKS = {"ISA": ("Isaiah", "isaiah"), "MAT": ("Matthew", "matthew"), "MRK": ("Mark", "mark"),
         "LUK": ("Luke", "luke"), "JHN": ("John", "john"), "ROM": ("Romans", "romans"),
         "MAL": ("Malachi", "malachi"), "JAS": ("James", "james"), "2PE": ("II Peter", "2peter"),
         "PHP": ("Philippians", "philippians"), "ZEP": ("Zephaniah", "zephaniah"),
         "PSA": ("Psalms", "psalms"), "REV": ("Revelation of John", "revelation")}

def load_sm(path):
    d = json.load(open(path, encoding="utf-8"))
    return {b["name"]: {c["chapter"]: {v["verse"]: v["text"] for v in c["verses"]} for c in b["chapters"]} for b in d["books"]}

KJV, RV = load_sm(kjv_path), load_sm(rv_path)
_web = {}
def web(code, ch, v):
    f = BOOKS[code][1]
    if f not in _web:
        _web[f] = json.load(open(os.path.join(web_dir, f + ".json"), encoding="utf-8"))
    parts = [x["value"] for x in _web[f] if x.get("chapterNumber") == ch and x.get("verseNumber") == v and "value" in x]
    s = " ".join(p.strip() for p in parts)
    assert s, (code, ch, v)
    return s

def text(code, ch, v1, v2):
    name = BOOKS[code][0]
    out = {}
    for key, fn in (("KJV", lambda v: KJV[name][ch][v]), ("WEB", lambda v: web(code, ch, v)), ("RV1909", lambda v: RV[name][ch][v])):
        s = re.sub(r"\s+", " ", " ".join(fn(v) for v in range(v1, v2 + 1))).strip()
        s = re.sub(r"\s+([,.;:!?])", r"\1", s)
        words = s.split(" ")
        for i in range(min(2, len(words))):  # drop-cap style opening words in RV1909 ("Y SALDRÁ")
            if len(words[i]) > 1 and words[i].isupper():
                words[i] = words[i].capitalize() if i == 0 else words[i].lower()
        s = " ".join(words)
        i = next(n for n, ch in enumerate(s) if ch.isalpha())  # "¿y de dónde..." -> "¿Y de dónde..."
        out[key] = s[:i] + s[i].upper() + s[i + 1:]
    return out

def L(en, es): return {"en": en, "es": es}

def verse(ref, scene, ex, ctx, ap):
    code, ch, v1 = ref[:3]
    v2 = ref[3] if len(ref) > 3 else v1
    return {"type": "verse", "ref": {"book": code, "chapter": ch, "verseStart": v1, "verseEnd": v2},
            "scene": scene, "text": text(code, ch, v1, v2), "explain": ex, "context": ctx, "apply": ap}

def choice(q, options, answer, note):
    return {"type": "choice", "question": q, "options": options, "answer": answer, "note": note}

# Scenes painted for this route (see README, Art). The stable is the destination.
WREATH = "scene_advent_wreath_01"
NIGHT = "scene_bethlehem_night_01"
STABLE = "scene_bethlehem_stable_day_01"
DESERT = "scene_wilderness_dawn_01"
NAZARETH = "scene_nazareth_window_01"
FIELD = "scene_shepherds_field_night_01"

days = []
def day(title, summary, key, cards):
    days.append({"day": len(days) + 1, "title": title, "summary": summary, "keyCard": key, "cards": cards})

# ================================================================ Week 1: watch in hope

day(L("Stay awake", "Velen"), L("Matthew 24, Romans 13", "Mateo 24, Romanos 13"), 2, [
 verse(("MAT", 24, 42), WREATH,
  L("Jesus asks his friends to stay awake: not out of fear, but because the one who is coming is worth waiting for.",
    "Jesús pide a sus amigos que estén despiertos: no por miedo, sino porque el que viene vale la espera."),
  L("Advent means \"coming\". The Church begins its year by looking forward: to Christmas, and to the day Christ comes again.",
    "Adviento significa \"venida\". La Iglesia empieza su año mirando hacia adelante: a la Navidad y al día en que Cristo vuelva."),
  L("Choose one small sign to keep watch this month: a lit candle, a short prayer at night, a Bible on your nightstand.",
    "Elige un pequeño signo para velar este mes: una vela encendida, una oración breve a la noche, la Biblia en tu mesa de luz.")),
 verse(("ROM", 13, 11), NIGHT,
  L("Paul says it is time to wake up: salvation is closer now than when we first believed.",
    "Pablo dice que ya es hora de despertar: la salvación está más cerca que cuando creímos."),
  L("Paul wrote to Christians in Rome who lived as if nothing would change. He reminds them that history is moving toward Christ.",
    "Pablo escribía a cristianos de Roma que vivían como si nada fuera a cambiar. Les recuerda que la historia avanza hacia Cristo."),
  L("What is putting you to sleep spiritually? Name it honestly before God.",
    "¿Qué te está adormeciendo espiritualmente? Nómbralo con honestidad delante de Dios.")),
 verse(("ROM", 13, 12), STABLE,
  L("Night is almost over. So we take off what belongs to the dark and put on light, like clothes for a new day.",
    "La noche está avanzada. Por eso dejamos lo que pertenece a la oscuridad y nos vestimos de luz, como ropa para un día nuevo."),
  L("Saint Augustine read the next verses of this chapter in a garden in Milan, and they changed his life.",
    "San Agustín leyó los versículos siguientes de este capítulo en un jardín de Milán, y le cambiaron la vida."),
  L("Pick one habit of the night to leave behind this Advent.",
    "Elige un hábito de la noche para dejar atrás en este Adviento.")),
 choice(L("Why does Jesus ask us to stay awake?", "¿Por qué Jesús nos pide estar despiertos?"),
  [L("Because the one who comes is worth waiting for", "Porque el que viene vale la espera"),
   L("So we earn God's love by sleeping less", "Para ganarnos el amor de Dios durmiendo menos"),
   L("Because God likes to catch us off guard", "Porque a Dios le gusta tomarnos por sorpresa")], 0,
  L("Watching is the posture of love: you stay awake for someone you are waiting for.",
    "Velar es la postura del amor: uno se queda despierto por alguien a quien espera.")),
])

day(L("A great light", "Una gran luz"), L("Isaiah 9", "Isaías 9"), 0, [
 verse(("ISA", 9, 2), NIGHT,
  L("Isaiah promises that people living in deep darkness will see a great light.",
    "Isaías promete que el pueblo que vive en oscuridad verá una gran luz."),
  L("Isaiah spoke around 700 years before Jesus, when northern Israel had been crushed by Assyria. Matthew sees this light shining in Jesus (Matthew 4:16).",
    "Isaías habló unos 700 años antes de Jesús, cuando el norte de Israel había sido aplastado por Asiria. Mateo ve esta luz brillar en Jesús (Mateo 4:16)."),
  L("Bring to God one dark place in your life or in the world, and ask for his light there.",
    "Lleva a Dios un lugar oscuro de tu vida o del mundo, y pídele su luz allí.")),
 verse(("ISA", 9, 6), STABLE,
  L("The light arrives as a child. Each of his names tells us who he will be for us.",
    "La luz llega como un niño. Cada uno de sus nombres nos dice quién será para nosotros."),
  L("These titles were given to kings, but no king of Israel lived up to them. Christians read them as fulfilled in Jesus.",
    "Estos títulos se daban a los reyes, pero ningún rey de Israel estuvo a su altura. Los cristianos los leen cumplidos en Jesús."),
  L("Which of these names do you need most today? Pray with it.",
    "¿Cuál de estos nombres necesitas más hoy? Reza con él.")),
 choice(L("How does the promised light arrive in Isaiah 9?", "¿Cómo llega la luz prometida en Isaías 9?"),
  [L("As an army", "Como un ejército"), L("As a child who is born", "Como un niño que nace"), L("As a fire from the sky", "Como fuego del cielo")], 1,
  L("God chose the smallest way in: a child. That is the whole surprise of Christmas.",
    "Dios eligió la entrada más pequeña: un niño. Esa es toda la sorpresa de la Navidad.")),
 verse(("ISA", 9, 7), WREATH,
  L("His peace will have no end, and his kingdom will be built on justice.",
    "Su paz no tendrá fin, y su reino se apoyará en la justicia."),
  L("\"The zeal of the Lord will do this\": the promise does not depend on human strength.",
    "\"El celo del Señor hará esto\": la promesa no depende de la fuerza humana."),
  L("Do one concrete thing for peace today, at home or at work.",
    "Haz hoy algo concreto por la paz, en casa o en el trabajo.")),
])

day(L("A shoot from the stump", "Un retoño del tronco"), L("Isaiah 11", "Isaías 11"), 0, [
 verse(("ISA", 11, 1), DESERT,
  L("From a cut-down stump, new life sprouts. God's promise survives when everything seems finished.",
    "De un tronco cortado brota vida nueva. La promesa de Dios sobrevive cuando todo parece terminado."),
  L("Jesse was King David's father. David's royal line had been \"cut down\" by exile, but God promised a new shoot from it.",
    "Isaí era el padre del rey David. La línea real de David había sido \"cortada\" por el destierro, pero Dios prometió un brote nuevo."),
  L("Is there something in you that feels like a dead stump? Ask God to make it sprout.",
    "¿Hay algo en ti que parece un tronco seco? Pídele a Dios que lo haga brotar.")),
 verse(("ISA", 11, 2), STABLE,
  L("The Spirit of the Lord will rest on this king: wisdom, understanding, counsel, strength, knowledge and fear of the Lord.",
    "El Espíritu del Señor reposará sobre este rey: sabiduría, inteligencia, consejo, fortaleza, ciencia y temor del Señor."),
  L("The Church's tradition sees in this verse the gifts of the Holy Spirit, given to Christ and shared with us.",
    "La tradición de la Iglesia ve en este versículo los dones del Espíritu Santo, dados a Cristo y compartidos con nosotros."),
  L("Ask the Holy Spirit for the gift you need most this week.",
    "Pídele al Espíritu Santo el don que más necesitas esta semana.")),
 choice(L("What image does Isaiah use for the coming king?", "¿Qué imagen usa Isaías para el rey que viene?"),
  [L("A great tower", "Una gran torre"), L("A shoot from a cut tree", "Un retoño de un árbol cortado"), L("A lion on a throne", "Un león en un trono")], 1,
  L("New life from what looked dead: that is how God keeps his promises.",
    "Vida nueva de lo que parecía muerto: así cumple Dios sus promesas.")),
 verse(("ISA", 11, 6), NIGHT,
  L("In his kingdom, enemies live side by side: the wolf with the lamb, and a little child leads them.",
    "En su reino, los enemigos conviven: el lobo con el cordero, y un niño pequeño los guía."),
  L("This is a picture of the peace Christ brings, a peace that reaches all of creation.",
    "Es una imagen de la paz que trae Cristo, una paz que alcanza a toda la creación."),
  L("Who is your \"wolf\"? Pray for that person by name.",
    "¿Quién es tu \"lobo\"? Reza por esa persona por su nombre.")),
])

day(L("God with us", "Dios con nosotros"), L("Isaiah 7, Matthew 1 and 28", "Isaías 7, Mateo 1 y 28"), 1, [
 verse(("ISA", 7, 14), WREATH,
  L("God himself gives a sign: a virgin will conceive and bear a son called Emmanuel.",
    "Dios mismo da una señal: la virgen concebirá y dará a luz un hijo llamado Emanuel."),
  L("King Ahaz was afraid and refused to ask God for a sign. God gave one anyway, bigger than Ahaz could imagine.",
    "El rey Acaz tenía miedo y no quiso pedir una señal a Dios. Dios la dio igual, más grande de lo que Acaz podía imaginar."),
  L("Ask God for a sign of his presence today, and keep your eyes open for it.",
    "Pídele a Dios una señal de su presencia hoy, y mantén los ojos abiertos.")),
 verse(("MAT", 1, 23), STABLE,
  L("Matthew explains the name: Emmanuel means \"God with us\".",
    "Mateo explica el nombre: Emanuel significa \"Dios con nosotros\"."),
  L("Matthew wrote for Jewish readers and shows again and again how Jesus fulfils the promises of the prophets.",
    "Mateo escribía para lectores judíos y muestra una y otra vez cómo Jesús cumple las promesas de los profetas."),
  L("Repeat quietly through the day: \"God is with me\".",
    "Repite en silencio durante el día: \"Dios está conmigo\".")),
 choice(L("What does \"Emmanuel\" mean?", "¿Qué significa \"Emanuel\"?"),
  [L("God is far away", "Dios está lejos"), L("God with us", "Dios con nosotros"), L("King of kings", "Rey de reyes")], 1,
  L("Matthew opens his Gospel with \"God with us\" and closes it with Jesus saying \"I am with you always\".",
    "Mateo abre su Evangelio con \"Dios con nosotros\" y lo cierra con Jesús diciendo \"yo estoy con ustedes todos los días\".")),
 verse(("MAT", 28, 20), NIGHT,
  L("The last words of Matthew's Gospel repeat the first promise: Jesus stays with us every day.",
    "Las últimas palabras del Evangelio de Mateo repiten la primera promesa: Jesús se queda con nosotros todos los días."),
  L("The child of Bethlehem and the risen Lord are the same: God who does not leave.",
    "El niño de Belén y el Señor resucitado son el mismo: Dios que no se va."),
  L("Where do you feel most alone? Invite Jesus there.",
    "¿Dónde te sientes más solo? Invita a Jesús allí.")),
])

day(L("Comfort my people", "Consuelen a mi pueblo"), L("Isaiah 40", "Isaías 40"), 2, [
 verse(("ISA", 40, 1), DESERT,
  L("After long suffering, God's first word is tenderness: comfort my people.",
    "Después de mucho sufrimiento, la primera palabra de Dios es ternura: consuelen a mi pueblo."),
  L("This chapter was written for Israel in exile in Babylon. It opens the \"Book of Consolation\" (Isaiah 40 to 55).",
    "Este capítulo fue escrito para Israel desterrado en Babilonia. Abre el \"Libro de la Consolación\" (Isaías 40 a 55)."),
  L("Who around you needs comfort? Send them a kind word today.",
    "¿Quién a tu alrededor necesita consuelo? Envíale hoy una palabra amable.")),
 verse(("ISA", 40, 3), DESERT,
  L("A voice cries out: prepare a road for God in the desert.",
    "Una voz clama: preparen un camino para Dios en el desierto."),
  L("All four Gospels apply this verse to John the Baptist, who prepared the way for Jesus.",
    "Los cuatro Evangelios aplican este versículo a Juan el Bautista, que preparó el camino de Jesús."),
  L("What is blocking the road for God in your life? Clear one obstacle this week.",
    "¿Qué bloquea el camino de Dios en tu vida? Quita un obstáculo esta semana.")),
 verse(("ISA", 40, 11), STABLE,
  L("God comes like a shepherd: he feeds his flock, carries the lambs in his arms and leads gently.",
    "Dios viene como un pastor: apacienta su rebaño, lleva los corderos en brazos y guía con suavidad."),
  L("The God who comes is strong (verse 10) and gentle at once. Jesus will call himself the Good Shepherd.",
    "El Dios que viene es fuerte (versículo 10) y tierno a la vez. Jesús se llamará a sí mismo el Buen Pastor."),
  L("Let yourself be carried today. Tell God what is too heavy for you.",
    "Déjate llevar hoy. Dile a Dios lo que es demasiado pesado para ti.")),
 choice(L("How does Isaiah 40 describe the way God comes?", "¿Cómo describe Isaías 40 la manera en que Dios viene?"),
  [L("Like a shepherd carrying his lambs", "Como un pastor que lleva sus corderos"), L("Like a judge who punishes", "Como un juez que castiga"), L("Like a storm", "Como una tormenta")], 0,
  L("Power and tenderness together: that is the God of Advent.",
    "Poder y ternura juntos: ese es el Dios del Adviento.")),
])

day(L("Those who wait", "Los que esperan"), L("Isaiah 40, Psalm 130", "Isaías 40, Salmo 130"), 1, [
 verse(("ISA", 40, 29), NIGHT,
  L("God gives strength to the tired and power to the weak.",
    "Dios da fuerza al cansado y multiplica las fuerzas del que no tiene ninguna."),
  L("The exiles were exhausted after decades away from home. Isaiah tells them God never grows tired.",
    "Los desterrados estaban agotados después de décadas lejos de casa. Isaías les dice que Dios nunca se cansa."),
  L("Admit to God where you are tired. That is where his strength begins.",
    "Reconoce ante Dios dónde estás cansado. Ahí empieza su fuerza.")),
 verse(("ISA", 40, 31), DESERT,
  L("Those who wait for the Lord renew their strength and rise up like eagles.",
    "Los que esperan en el Señor renuevan sus fuerzas y levantan alas como águilas."),
  L("In Hebrew, \"to wait\" (qavah) is related to a cord pulled tight: waiting is an active, stretched hope.",
    "En hebreo, \"esperar\" (qavah) se relaciona con una cuerda tensa: esperar es una esperanza activa, estirada."),
  L("Wait actively today: offer five minutes of silence to God.",
    "Espera activamente hoy: ofrécele a Dios cinco minutos de silencio.")),
 choice(L("According to Isaiah 40:31, what happens to those who wait for the Lord?", "Según Isaías 40:31, ¿qué les pasa a los que esperan en el Señor?"),
  [L("They are forgotten", "Son olvidados"), L("Their strength is renewed", "Renuevan sus fuerzas"), L("They stop needing God", "Dejan de necesitar a Dios")], 1,
  L("Waiting for God does not drain us. It fills us.", "Esperar en Dios no nos vacía. Nos llena.")),
 verse(("PSA", 130, 5), WREATH,
  L("The psalmist waits for God with his whole soul, and leans on his word.",
    "El salmista espera en Dios con toda su alma, y se apoya en su palabra."),
  L("Psalm 130 is a song of the pilgrims who went up to Jerusalem. It is prayed in the Church's evening prayer.",
    "El Salmo 130 es un canto de los peregrinos que subían a Jerusalén. Se reza en la oración de la tarde de la Iglesia."),
  L("Choose one word of today's reading to lean on until tomorrow.",
    "Elige una palabra de la lectura de hoy para apoyarte en ella hasta mañana.")),
])

day(L("Come, Lord", "Ven, Señor"), L("Isaiah 64, Psalm 80, Revelation 22", "Isaías 64, Salmo 80, Apocalipsis 22"), 3, [
 verse(("ISA", 64, 8), STABLE,
  L("We are the clay and God is the potter. We are all the work of his hands.",
    "Nosotros somos el barro y Dios es el alfarero. Todos somos obra de sus manos."),
  L("This prayer comes from a people who had failed and knew it. Instead of hiding, they call God \"Father\".",
    "Esta oración viene de un pueblo que había fallado y lo sabía. En lugar de esconderse, llama a Dios \"Padre\"."),
  L("Offer God one part of your life to shape, as clay in his hands.",
    "Ofrece a Dios una parte de tu vida para que la moldee, como barro en sus manos.")),
 verse(("PSA", 80, 3), NIGHT,
  L("A short, repeated prayer: turn us again, let your face shine, and we will be saved.",
    "Una oración breve y repetida: restáuranos, haz resplandecer tu rostro, y seremos salvos."),
  L("This line repeats three times in Psalm 80, like a refrain. The Church prays this psalm in Advent.",
    "Esta línea se repite tres veces en el Salmo 80, como un estribillo. La Iglesia reza este salmo en Adviento."),
  L("Make this verse your prayer when you wake up tomorrow.",
    "Haz de este versículo tu oración al despertar mañana.")),
 choice(L("In Isaiah 64:8, what are we compared to?", "En Isaías 64:8, ¿a qué se nos compara?"),
  [L("Clay in the potter's hands", "Barro en manos del alfarero"), L("Stones in a wall", "Piedras de un muro"), L("Sheep without a shepherd", "Ovejas sin pastor")], 0,
  L("Clay cannot shape itself, but it can stay in the potter's hands.",
    "El barro no puede moldearse solo, pero puede quedarse en las manos del alfarero.")),
 verse(("REV", 22, 20), WREATH,
  L("The Bible ends with a promise and a prayer: \"I come quickly\" and \"Come, Lord Jesus\".",
    "La Biblia termina con una promesa y una oración: \"Vengo pronto\" y \"Ven, Señor Jesús\"."),
  L("The first Christians prayed in Aramaic \"Maranatha\": Come, Lord. It is the oldest Advent prayer.",
    "Los primeros cristianos rezaban en arameo \"Maranatha\": Ven, Señor. Es la oración de Adviento más antigua."),
  L("Light a candle, or simply pause, and say: \"Come, Lord Jesus\".",
    "Enciende una vela, o simplemente detente, y di: \"Ven, Señor Jesús\".")),
])

# ================================================================ Week 2: prepare the way

day(L("A voice in the desert", "Una voz en el desierto"), L("Mark 1", "Marcos 1"), 0, [
 verse(("MRK", 1, 3), DESERT,
  L("Mark begins his Gospel with Isaiah's voice crying in the desert.",
    "Marcos empieza su Evangelio con la voz de Isaías que clama en el desierto."),
  L("Mark has no Christmas story. His \"beginning of the Gospel\" is John in the desert, preparing hearts.",
    "Marcos no tiene relato de Navidad. Su \"principio del Evangelio\" es Juan en el desierto, preparando corazones."),
  L("Find a small \"desert\" today: a few minutes without your phone.",
    "Busca hoy un pequeño \"desierto\": unos minutos sin tu teléfono.")),
 verse(("MRK", 1, 4), DESERT,
  L("John preached a baptism of repentance for the forgiveness of sins.",
    "Juan predicaba un bautismo de conversión para el perdón de los pecados."),
  L("Repentance (metanoia) means a change of mind and direction, a turning around toward God.",
    "Conversión (metanoia) significa cambio de mente y de dirección, darse vuelta hacia Dios."),
  L("Advent is a good time for confession. Look for a time to go this month.",
    "El Adviento es un buen tiempo para confesarse. Busca un momento para ir este mes.")),
 choice(L("What does the word \"repentance\" mean in the Bible?", "¿Qué significa la palabra \"conversión\" en la Biblia?"),
  [L("Feeling bad forever", "Sentirse mal para siempre"), L("Turning around toward God", "Darse vuelta hacia Dios"), L("Following stricter rules", "Cumplir reglas más estrictas")], 1,
  L("It is not about guilt. It is about direction.", "No se trata de culpa. Se trata de dirección.")),
 verse(("MRK", 1, 7), STABLE,
  L("John points away from himself: someone greater is coming.",
    "Juan se señala a sí mismo como menor: viene alguien más grande."),
  L("Untying sandals was a slave's job. John says he is not worthy even of that.",
    "Desatar sandalias era tarea de esclavos. Juan dice que no es digno ni siquiera de eso."),
  L("Where can you make yourself smaller today so that Jesus can be seen?",
    "¿Dónde puedes hacerte más pequeño hoy para que se vea Jesús?")),
])

day(L("Make the paths straight", "Allanen los senderos"), L("Luke 3", "Lucas 3"), 1, [
 verse(("LUK", 3, 4), DESERT,
  L("Luke also quotes Isaiah: prepare the way of the Lord, make his paths straight.",
    "Lucas también cita a Isaías: preparen el camino del Señor, enderecen sus sendas."),
  L("Luke places John precisely in history (Luke 3:1-2): God enters real time, with real rulers and places.",
    "Lucas ubica a Juan con precisión en la historia (Lucas 3:1-2): Dios entra en el tiempo real, con gobernantes y lugares reales."),
  L("What is \"crooked\" in your week? Choose one thing to straighten.",
    "¿Qué está \"torcido\" en tu semana? Elige una cosa para enderezar.")),
 verse(("LUK", 3, 5, 6), DESERT,
  L("Valleys filled, mountains lowered, and all people will see God's salvation.",
    "Los valles se rellenan, los montes se abajan, y toda carne verá la salvación de Dios."),
  L("Only Luke continues the quote to \"all flesh\": salvation is for every nation, not one people.",
    "Solo Lucas continúa la cita hasta \"toda carne\": la salvación es para todos los pueblos, no para uno solo."),
  L("Pray today for someone who seems far from God.",
    "Reza hoy por alguien que parece lejos de Dios.")),
 choice(L("In Luke 3, who will see God's salvation?", "En Lucas 3, ¿quién verá la salvación de Dios?"),
  [L("Only priests", "Solo los sacerdotes"), L("All people", "Toda carne, todas las personas"), L("Only those in Jerusalem", "Solo los de Jerusalén")], 1,
  L("Luke loves to show that Jesus comes for everyone, especially the forgotten.",
    "A Lucas le encanta mostrar que Jesús viene para todos, en especial para los olvidados.")),
 verse(("LUK", 3, 11), STABLE,
  L("When the crowds ask \"what should we do?\", John gives a simple answer: share your coat and your food.",
    "Cuando la gente pregunta \"¿qué haremos?\", Juan da una respuesta sencilla: compartan su abrigo y su comida."),
  L("John's preparation is very practical. Conversion shows in how we treat others.",
    "La preparación de Juan es muy práctica. La conversión se nota en cómo tratamos a los demás."),
  L("Give away one coat or some food this week.",
    "Regala un abrigo o algo de comida esta semana.")),
])

day(L("Fruit of conversion", "Frutos de conversión"), L("Matthew 3", "Mateo 3"), 0, [
 verse(("MAT", 3, 2), DESERT,
  L("John's whole message in one line: repent, the kingdom of heaven is near.",
    "Todo el mensaje de Juan en una línea: conviértanse, el reino de los cielos está cerca."),
  L("Jesus will begin his own preaching with the very same words (Matthew 4:17).",
    "Jesús empezará su propia predicación con las mismas palabras (Mateo 4:17)."),
  L("Where is God's kingdom near you today? Look for one sign of it.",
    "¿Dónde está cerca el reino de Dios hoy? Busca una señal.")),
 verse(("MAT", 3, 8), STABLE,
  L("Change is not only words: it bears fruit you can see.",
    "El cambio no es solo de palabras: da frutos que se ven."),
  L("John spoke to religious leaders who trusted in being Abraham's children. God looks at the heart and its fruit.",
    "Juan hablaba a líderes religiosos que confiaban en ser hijos de Abraham. Dios mira el corazón y sus frutos."),
  L("Name one fruit you want to see in your life by Christmas.",
    "Nombra un fruto que quieres ver en tu vida para Navidad.")),
 choice(L("What does John ask for as a sign of real conversion?", "¿Qué pide Juan como señal de una conversión verdadera?"),
  [L("Fruit that shows it", "Frutos que la demuestren"), L("A famous family name", "Un apellido importante"), L("Long prayers in public", "Oraciones largas en público")], 0,
  L("A tree is known by its fruit. So is a heart.", "Al árbol se lo conoce por sus frutos. Al corazón también.")),
 verse(("MAT", 3, 11), WREATH,
  L("John baptizes with water. Jesus will baptize with the Holy Spirit and fire.",
    "Juan bautiza con agua. Jesús bautizará con Espíritu Santo y fuego."),
  L("Fire in the Bible purifies and gives light. At Pentecost the Spirit comes as tongues of fire.",
    "El fuego en la Biblia purifica y da luz. En Pentecostés el Espíritu viene como lenguas de fuego."),
  L("Ask the Holy Spirit to light a fire in you for this Advent.",
    "Pídele al Espíritu Santo que encienda un fuego en ti en este Adviento.")),
])

day(L("The Sun of justice", "El Sol de justicia"), L("Malachi 3 and 4, Luke 1", "Malaquías 3 y 4, Lucas 1"), 1, [
 verse(("MAL", 3, 1), DESERT,
  L("God promises to send a messenger ahead of him to prepare the way.",
    "Dios promete enviar un mensajero delante de él para preparar el camino."),
  L("Malachi is the last book of the Old Testament in most Bibles. After him, four centuries of prophetic silence, until John.",
    "Malaquías es el último libro del Antiguo Testamento en la mayoría de las Biblias. Después de él, cuatro siglos de silencio profético, hasta Juan."),
  L("Thank God for someone who prepared the way of faith for you.",
    "Da gracias a Dios por alguien que te preparó el camino de la fe.")),
 verse(("MAL", 4, 2), STABLE,
  L("For those who honor God, the Sun of justice will rise with healing in its wings.",
    "Para los que temen a Dios, nacerá el Sol de justicia, y en sus alas traerá salvación."),
  L("Christians have long read this \"Sun\" as Christ, born when the nights are longest in the north.",
    "Los cristianos han leído desde antiguo este \"Sol\" como Cristo, que nace cuando las noches son más largas en el norte."),
  L("Go outside at sunrise or sunset and pray this verse.",
    "Sal afuera al amanecer o al atardecer y reza este versículo.")),
 choice(L("Who does the New Testament see as the messenger promised by Malachi?", "¿A quién ve el Nuevo Testamento como el mensajero prometido por Malaquías?"),
  [L("John the Baptist", "Juan el Bautista"), L("King Herod", "El rey Herodes"), L("Peter", "Pedro")], 0,
  L("The angel says it to Zechariah: John will go before the Lord in the spirit of Elijah (Luke 1:17).",
    "El ángel se lo dice a Zacarías: Juan irá delante del Señor con el espíritu de Elías (Lucas 1:17).")),
 verse(("LUK", 1, 17), NIGHT,
  L("John will turn hearts: parents to children, the disobedient to wisdom, to make a people ready.",
    "Juan volverá los corazones: de los padres a los hijos, de los rebeldes a la prudencia, para preparar un pueblo."),
  L("These words echo the very last verses of Malachi (4:5-6). Luke ties the end of the Old Testament to the beginning of the New.",
    "Estas palabras retoman los últimos versículos de Malaquías (4:5-6). Lucas une el final del Antiguo Testamento con el comienzo del Nuevo."),
  L("Is there a family relationship that needs healing? Take one step toward it.",
    "¿Hay una relación familiar que necesita sanar? Da un paso hacia ella.")),
])

day(L("A witness to the light", "Testigo de la luz"), L("John 1", "Juan 1"), 2, [
 verse(("JHN", 1, 6, 7), NIGHT,
  L("John was sent by God for one reason: to bear witness to the light so that all might believe.",
    "Juan fue enviado por Dios para una sola cosa: dar testimonio de la luz para que todos creyeran."),
  L("The Gospel of John opens with the eternal Word, and then, suddenly, a man named John: eternity meets history.",
    "El Evangelio de Juan empieza con la Palabra eterna y, de pronto, un hombre llamado Juan: la eternidad se encuentra con la historia."),
  L("You are also sent to witness. Tell someone today one thing God has done for you.",
    "Tú también eres enviado a dar testimonio. Cuéntale hoy a alguien algo que Dios hizo por ti.")),
 verse(("JHN", 1, 8), WREATH,
  L("John was not the light himself. He came to point to the light.",
    "Juan no era la luz. Vino a señalar la luz."),
  L("Some people in the first century followed John as if he were the Messiah. The Gospel gently corrects them.",
    "Algunos en el siglo primero seguían a Juan como si fuera el Mesías. El Evangelio los corrige con suavidad."),
  L("Is anything in your life pointing to yourself instead of to God? Turn it around.",
    "¿Hay algo en tu vida que te señala a ti en lugar de a Dios? Dale la vuelta.")),
 verse(("JHN", 1, 29), STABLE,
  L("John sees Jesus and says: here is the Lamb of God who takes away the sin of the world.",
    "Juan ve a Jesús y dice: he aquí el Cordero de Dios que quita el pecado del mundo."),
  L("The lamb recalls the Passover lamb that saved Israel. These words are repeated at every Mass before Communion.",
    "El cordero recuerda al cordero de la Pascua que salvó a Israel. Estas palabras se repiten en cada Misa antes de la Comunión."),
  L("The next time you hear these words, remember John pointing to Jesus.",
    "La próxima vez que escuches estas palabras, recuerda a Juan señalando a Jesús.")),
 choice(L("What does John call Jesus in John 1:29?", "¿Cómo llama Juan a Jesús en Juan 1:29?"),
  [L("The Lion of Judah", "El León de Judá"), L("The Lamb of God", "El Cordero de Dios"), L("The new Moses", "El nuevo Moisés")], 1,
  L("A lamb, not a conqueror: the one who comes gives his life.",
    "Un cordero, no un conquistador: el que viene da su vida.")),
])

day(L("The desert will bloom", "El desierto florecerá"), L("Isaiah 35", "Isaías 35"), 0, [
 verse(("ISA", 35, 1), DESERT,
  L("The dry land will rejoice and blossom like a rose.",
    "El desierto y la tierra seca se alegrarán, y florecerá como la rosa."),
  L("Isaiah 35 is a song of return from exile: the road home through the desert becomes a garden.",
    "Isaías 35 es un canto de regreso del destierro: el camino a casa por el desierto se vuelve jardín."),
  L("Notice something beautiful today that you would usually walk past.",
    "Fíjate hoy en algo bello por lo que normalmente pasarías de largo.")),
 verse(("ISA", 35, 4), STABLE,
  L("To fearful hearts God says: be strong, do not fear, your God is coming to save you.",
    "A los de corazón apocado Dios dice: esfuércense, no teman, su Dios viene a salvarlos."),
  L("\"Do not fear\" is one of the most repeated phrases in the Bible. The angels will say it again at Christmas.",
    "\"No teman\" es una de las frases más repetidas de la Biblia. Los ángeles la dirán otra vez en Navidad."),
  L("Name one fear and place it next to these words.", "Nombra un miedo y ponlo al lado de estas palabras.")),
 verse(("ISA", 35, 5, 6), NIGHT,
  L("The blind will see, the deaf will hear, the lame will leap and the mute will sing.",
    "Los ciegos verán, los sordos oirán, el cojo saltará y la lengua del mudo cantará."),
  L("Jesus will use these very signs to answer John the Baptist's question (Matthew 11:5).",
    "Jesús usará estas mismas señales para responder la pregunta de Juan el Bautista (Mateo 11:5)."),
  L("Pray for someone who is sick by name.", "Reza por una persona enferma por su nombre.")),
 choice(L("What happens to the desert in Isaiah 35?", "¿Qué le pasa al desierto en Isaías 35?"),
  [L("It burns", "Se quema"), L("It blossoms with joy", "Florece con alegría"), L("It becomes a sea", "Se convierte en mar")], 1,
  L("Where God comes, even dry places come alive.", "Donde Dios llega, hasta lo seco revive.")),
])

# ================================================================ Week 3: rejoice (Gaudete)

day(L("Rejoice always", "Alégrense siempre"), L("Philippians 4", "Filipenses 4"), 0, [
 verse(("PHP", 4, 4), WREATH,
  L("Paul repeats it twice: rejoice in the Lord always.",
    "Pablo lo repite dos veces: alégrense siempre en el Señor."),
  L("The third Sunday of Advent is called Gaudete, \"rejoice\", from this verse. That is why the third candle is rose.",
    "El tercer domingo de Adviento se llama Gaudete, \"alégrense\", por este versículo. Por eso la tercera vela es rosa."),
  L("Write down three gifts from God this week.", "Anota tres regalos de Dios de esta semana.")),
 verse(("PHP", 4, 5), STABLE,
  L("Let your gentleness be known to everyone, because the Lord is near.",
    "Que su bondad sea conocida por todos, porque el Señor está cerca."),
  L("Paul wrote this letter from prison. His joy did not depend on his circumstances.",
    "Pablo escribió esta carta desde la cárcel. Su alegría no dependía de sus circunstancias."),
  L("Be noticeably gentle with one person today.", "Sé notablemente amable con una persona hoy.")),
 choice(L("Where did Paul write \"rejoice always\" from?", "¿Desde dónde escribió Pablo \"alégrense siempre\"?"),
  [L("From a palace", "Desde un palacio"), L("From prison", "Desde la cárcel"), L("From a feast", "Desde una fiesta")], 1,
  L("Christian joy is not the absence of trouble. It is the presence of the Lord.",
    "La alegría cristiana no es la ausencia de problemas. Es la presencia del Señor.")),
 verse(("PHP", 4, 6), NIGHT,
  L("Do not be anxious about anything: bring everything to God in prayer, with thanksgiving.",
    "No se inquieten por nada: presenten todo a Dios en oración, con acción de gracias."),
  L("The next verse promises that God's peace, beyond understanding, will guard our hearts.",
    "El versículo siguiente promete que la paz de Dios, que supera todo entendimiento, guardará nuestros corazones."),
  L("Turn one worry into a prayer, and add one thank you.", "Convierte una preocupación en oración, y agrega un gracias.")),
])

day(L("God sings over you", "Dios canta por ti"), L("Zephaniah 3, Isaiah 12", "Sofonías 3, Isaías 12"), 1, [
 verse(("ZEP", 3, 14), WREATH,
  L("Sing, shout, rejoice with all your heart, daughter of Zion!",
    "¡Canta, da voces de júbilo, alégrate de todo corazón, hija de Sion!"),
  L("\"Daughter of Zion\" is Jerusalem, God's people. The Church also sees Mary in this joyful daughter.",
    "\"Hija de Sion\" es Jerusalén, el pueblo de Dios. La Iglesia también ve a María en esta hija alegre."),
  L("Sing or listen to an Advent song today.", "Canta o escucha hoy una canción de Adviento.")),
 verse(("ZEP", 3, 17), STABLE,
  L("God is in your midst. He rejoices over you with joy and sings over you.",
    "Dios está en medio de ti. Se gozará sobre ti con alegría y se regocijará sobre ti con cánticos."),
  L("Zephaniah mostly announced judgment, but his book ends with this tender picture of a God who sings.",
    "Sofonías anunció sobre todo juicio, pero su libro termina con esta imagen tierna de un Dios que canta."),
  L("Imagine God rejoicing over you. Stay with that for one minute.",
    "Imagina a Dios alegrándose por ti. Quédate con eso un minuto.")),
 choice(L("What does God do over his people in Zephaniah 3:17?", "¿Qué hace Dios sobre su pueblo en Sofonías 3:17?"),
  [L("He keeps a list of faults", "Lleva una lista de faltas"), L("He rejoices and sings", "Se alegra y canta"), L("He stays silent", "Se queda en silencio")], 1,
  L("Before we sing to God, God sings over us.", "Antes de que cantemos a Dios, Dios canta sobre nosotros.")),
 verse(("ISA", 12, 2), DESERT,
  L("God is my salvation; I will trust and not be afraid.",
    "Dios es mi salvación; confiaré y no temeré."),
  L("The name Jesus (Yeshua) means \"the Lord saves\". This verse almost spells his name.",
    "El nombre Jesús (Yeshúa) significa \"el Señor salva\". Este versículo casi deletrea su nombre."),
  L("Say the name of Jesus slowly, as a prayer.", "Di despacio el nombre de Jesús, como oración.")),
])

day(L("Good news to the poor", "Buenas noticias a los pobres"), L("Isaiah 61, Luke 4", "Isaías 61, Lucas 4"), 0, [
 verse(("ISA", 61, 1), DESERT,
  L("The Spirit of the Lord anoints someone to bring good news to the poor, heal the brokenhearted and free captives.",
    "El Espíritu del Señor unge a alguien para dar buenas noticias a los pobres, sanar a los quebrantados y liberar a los cautivos."),
  L("\"Anointed\" is Messiah in Hebrew and Christ in Greek. This is a job description for the Messiah.",
    "\"Ungido\" es Mesías en hebreo y Cristo en griego. Esta es la descripción del trabajo del Mesías."),
  L("Who is poor or brokenhearted near you? Bring them a bit of good news.",
    "¿Quién está pobre o quebrantado cerca de ti? Llévale un poco de buenas noticias.")),
 verse(("ISA", 61, 10), STABLE,
  L("I rejoice in the Lord: he has clothed me with salvation, like a bride and groom for their wedding.",
    "Me gozo en el Señor: me vistió con vestiduras de salvación, como a un novio y una novia para su boda."),
  L("Isaiah uses wedding images for God's love for his people. Jesus will call himself the bridegroom.",
    "Isaías usa imágenes de boda para el amor de Dios por su pueblo. Jesús se llamará a sí mismo el esposo."),
  L("Thank God for one way he has \"clothed\" you with dignity.",
    "Agradece a Dios una manera en que te \"vistió\" de dignidad.")),
 verse(("LUK", 4, 21), NIGHT,
  L("Jesus reads Isaiah 61 in his hometown synagogue and says: today this is fulfilled.",
    "Jesús lee Isaías 61 en la sinagoga de su pueblo y dice: hoy se cumple esto."),
  L("This is Jesus' first public sermon in Luke, in Nazareth, the town where the angel had visited Mary.",
    "Es la primera predicación pública de Jesús en Lucas, en Nazaret, el pueblo donde el ángel había visitado a María."),
  L("God's promises are for today, not only for someday. Which one do you need today?",
    "Las promesas de Dios son para hoy, no solo para algún día. ¿Cuál necesitas hoy?")),
 choice(L("What does Jesus say after reading Isaiah 61?", "¿Qué dice Jesús después de leer Isaías 61?"),
  [L("This will happen in a thousand years", "Esto pasará dentro de mil años"), L("Today this is fulfilled", "Hoy se cumple esta Escritura"), L("This is only a poem", "Esto es solo un poema")], 1,
  L("In Jesus, the waiting of the prophets becomes \"today\".",
    "En Jesús, la espera de los profetas se vuelve \"hoy\".")),
])

day(L("Are you the one?", "¿Eres tú el que había de venir?"), L("Matthew 11", "Mateo 11"), 1, [
 verse(("MAT", 11, 3), NIGHT,
  L("From prison, John sends a question to Jesus: are you the one, or should we wait for another?",
    "Desde la cárcel, Juan envía una pregunta a Jesús: ¿eres tú el que había de venir, o esperaremos a otro?"),
  L("Even the great prophet had doubts in the dark. Jesus does not scold him.",
    "Hasta el gran profeta tuvo dudas en la oscuridad. Jesús no lo reprende."),
  L("Bring your honest questions to Jesus. He can hold them.",
    "Lleva a Jesús tus preguntas honestas. Él puede recibirlas.")),
 verse(("MAT", 11, 5), DESERT,
  L("Jesus answers with what is happening: the blind see, the lame walk, the poor hear good news.",
    "Jesús responde con lo que está pasando: los ciegos ven, los cojos andan, a los pobres se les anuncia el evangelio."),
  L("These are the signs from Isaiah 35 and 61. Jesus lets John connect the dots himself.",
    "Son las señales de Isaías 35 y 61. Jesús deja que Juan una los puntos por sí mismo."),
  L("Look back on this year: where have you seen Jesus at work?",
    "Mira este año hacia atrás: ¿dónde viste a Jesús obrar?")),
 choice(L("How does Jesus answer John's question?", "¿Cómo responde Jesús la pregunta de Juan?"),
  [L("He points to what he is doing, as the prophets foretold", "Señala lo que está haciendo, como anunciaron los profetas"),
   L("He ignores the question", "Ignora la pregunta"), L("He sends John a letter of rebuke", "Le manda a Juan una carta de reproche")], 0,
  L("Jesus answers doubt with Scripture and with signs of mercy.",
    "Jesús responde a la duda con la Escritura y con señales de misericordia.")),
 verse(("MAT", 11, 6), STABLE,
  L("Blessed is the one who does not stumble because of me.",
    "Bienaventurado el que no halle tropiezo en mí."),
  L("People expected a powerful Messiah. A humble one, born in a stable, could be a stumbling block.",
    "La gente esperaba un Mesías poderoso. Uno humilde, nacido en un establo, podía ser piedra de tropiezo."),
  L("What about God's way surprises or bothers you? Tell him plainly.",
    "¿Qué de la manera de obrar de Dios te sorprende o te molesta? Díselo con sencillez.")),
])

# ================================================================ Week 4: Mary and Joseph say yes

day(L("The Annunciation", "La Anunciación"), L("Luke 1:26-35", "Lucas 1:26-35"), 0, [
 verse(("LUK", 1, 28), NAZARETH,
  L("The angel greets Mary: rejoice, full of grace, the Lord is with you.",
    "El ángel saluda a María: alégrate, llena de gracia, el Señor está contigo."),
  L("Gabriel's greeting \"chaire\" also means \"rejoice\", echoing Zephaniah 3:14. These words begin the Hail Mary.",
    "El saludo de Gabriel, \"jaire\", también significa \"alégrate\", como en Sofonías 3:14. Con estas palabras empieza el Avemaría."),
  L("Pray a Hail Mary slowly today, thinking about this moment.",
    "Reza hoy un Avemaría despacio, pensando en este momento.")),
 verse(("LUK", 1, 30, 31), NAZARETH,
  L("Do not be afraid, Mary. You will conceive and bear a son, and name him Jesus.",
    "No temas, María. Concebirás y darás a luz un hijo, y le pondrás por nombre Jesús."),
  L("God's great plan happens in a small village of Galilee, to a young woman no one in Jerusalem knew.",
    "El gran plan de Dios ocurre en una pequeña aldea de Galilea, a una joven que nadie en Jerusalén conocía."),
  L("God also works in the small places of your life. Look for him there today.",
    "Dios también obra en los lugares pequeños de tu vida. Búscalo ahí hoy.")),
 choice(L("What is the first thing the angel tells Mary after greeting her?", "¿Qué es lo primero que el ángel le dice a María después de saludarla?"),
  [L("Do not be afraid", "No temas"), L("Leave Nazareth", "Deja Nazaret"), L("Prove your faith", "Demuestra tu fe")], 0,
  L("Again: \"do not fear\". Every great call of God begins with peace.",
    "Otra vez: \"no temas\". Todo gran llamado de Dios empieza con paz.")),
 verse(("LUK", 1, 35), NAZARETH,
  L("The Holy Spirit will come upon you, and the power of the Most High will overshadow you.",
    "El Espíritu Santo vendrá sobre ti, y la virtud del Altísimo te hará sombra."),
  L("\"Overshadow\" recalls the cloud of God's presence covering the tent in the desert (Exodus 40:35). Mary becomes the new dwelling of God.",
    "\"Hacer sombra\" recuerda la nube de la presencia de Dios que cubría la tienda en el desierto (Éxodo 40:35). María se vuelve la nueva morada de Dios."),
  L("Ask the Holy Spirit to make room for Jesus in you this Christmas.",
    "Pídele al Espíritu Santo que haga lugar para Jesús en ti esta Navidad.")),
])

day(L("Let it be done", "Hágase en mí"), L("Luke 1:36-38", "Lucas 1:36-38"), 1, [
 verse(("LUK", 1, 37), NAZARETH,
  L("Nothing is impossible for God.", "Nada hay imposible para Dios."),
  L("The angel gives Mary a sign: her elderly relative Elizabeth is expecting a child.",
    "El ángel le da a María una señal: su pariente Isabel, ya mayor, espera un hijo."),
  L("What feels impossible to you right now? Write it down and give it to God.",
    "¿Qué te parece imposible ahora? Escríbelo y entrégaselo a Dios.")),
 verse(("LUK", 1, 38), NAZARETH,
  L("Mary answers: I am the servant of the Lord; let it be done to me according to your word.",
    "María responde: he aquí la sierva del Señor; hágase en mí según tu palabra."),
  L("Mary's \"yes\" (her fiat) is free. God waits for a human answer before entering the world.",
    "El \"sí\" de María (su fiat) es libre. Dios espera una respuesta humana antes de entrar en el mundo."),
  L("Say your own \"yes\" to God about one concrete thing today.",
    "Di tu propio \"sí\" a Dios sobre una cosa concreta hoy.")),
 choice(L("How does Mary answer the angel?", "¿Cómo responde María al ángel?"),
  [L("She asks for more time", "Pide más tiempo"), L("She says yes to God's word", "Dice que sí a la palabra de Dios"), L("She refuses", "Se niega")], 1,
  L("Mary asked a sincere question (verse 34), then gave a full yes. Faith can do both.",
    "María hizo una pregunta sincera (versículo 34) y luego dio un sí completo. La fe puede hacer las dos cosas.")),
 verse(("LUK", 1, 45), STABLE,
  L("Blessed is she who believed that God's promise would be fulfilled.",
    "Bienaventurada la que creyó que se cumplirá lo que le fue dicho de parte del Señor."),
  L("Elizabeth says this to Mary. In contrast, Zechariah doubted the angel and was left mute (Luke 1:20).",
    "Isabel se lo dice a María. En contraste, Zacarías dudó del ángel y quedó mudo (Lucas 1:20)."),
  L("Which promise of God are you being invited to believe this week?",
    "¿Qué promesa de Dios estás invitado a creer esta semana?")),
])

day(L("The Visitation", "La Visitación"), L("Luke 1:39-45", "Lucas 1:39-45"), 1, [
 verse(("LUK", 1, 39, 40), DESERT,
  L("Mary sets out in haste to the hill country to visit Elizabeth.",
    "María se levanta y va de prisa a la montaña a visitar a Isabel."),
  L("The trip from Nazareth to the hills of Judea was over 100 km. Mary's first reaction to grace is to serve.",
    "El viaje de Nazaret a las montañas de Judea era de más de 100 km. La primera reacción de María ante la gracia es servir."),
  L("Visit or call someone who is alone this week.", "Visita o llama esta semana a alguien que está solo.")),
 verse(("LUK", 1, 41, 42), NAZARETH,
  L("When Mary greets her, the baby leaps in Elizabeth's womb, and Elizabeth, filled with the Spirit, blesses Mary and her child.",
    "Cuando María la saluda, la criatura salta en el vientre de Isabel, e Isabel, llena del Espíritu, bendice a María y a su hijo."),
  L("John recognizes Jesus before either is born. Elizabeth's words became the second part of the Hail Mary.",
    "Juan reconoce a Jesús antes de que ninguno haya nacido. Las palabras de Isabel son la segunda parte del Avemaría."),
  L("Bless someone today out loud, with a sincere word.", "Bendice hoy a alguien en voz alta, con una palabra sincera.")),
 choice(L("What happens when Mary greets Elizabeth?", "¿Qué pasa cuando María saluda a Isabel?"),
  [L("The baby in Elizabeth's womb leaps for joy", "El niño salta de alegría en el vientre de Isabel"), L("Elizabeth sends her away", "Isabel la despide"), L("An angel appears", "Aparece un ángel")], 0,
  L("When Mary arrives, she brings Jesus, and joy comes with him.",
    "Cuando María llega, lleva a Jesús, y con él llega la alegría.")),
 verse(("LUK", 1, 43), STABLE,
  L("Elizabeth asks: why is this granted to me, that the mother of my Lord should come to me?",
    "Isabel pregunta: ¿de dónde a mí esto, que la madre de mi Señor venga a mí?"),
  L("Elizabeth calls Mary \"mother of my Lord\". The early Church later confessed Mary as Mother of God (Council of Ephesus, 431).",
    "Isabel llama a María \"madre de mi Señor\". La Iglesia antigua confesó luego a María como Madre de Dios (Concilio de Éfeso, 431)."),
  L("Ask Mary to bring Jesus to your home this Christmas.", "Pídele a María que lleve a Jesús a tu casa esta Navidad.")),
])

day(L("The Magnificat", "El Magníficat"), L("Luke 1:46-53", "Lucas 1:46-53"), 0, [
 verse(("LUK", 1, 46, 47), NAZARETH,
  L("Mary's soul magnifies the Lord, and her spirit rejoices in God her Savior.",
    "El alma de María engrandece al Señor, y su espíritu se alegra en Dios su Salvador."),
  L("Mary's song is woven from the Old Testament, especially Hannah's song (1 Samuel 2). She knew Scripture by heart.",
    "El canto de María está tejido con el Antiguo Testamento, en especial el canto de Ana (1 Samuel 2). María conocía la Escritura de memoria."),
  L("Make God bigger today: tell him one great thing he has done.",
    "Engrandece hoy a Dios: dile una cosa grande que hizo.")),
 verse(("LUK", 1, 49), WREATH,
  L("The Mighty One has done great things for me, and holy is his name.",
    "El Poderoso me ha hecho grandes cosas, y santo es su nombre."),
  L("Mary does not boast of herself. Everything great in her story comes from God.",
    "María no se jacta de sí misma. Todo lo grande de su historia viene de Dios."),
  L("List three great things God has done for you this year.",
    "Haz una lista de tres cosas grandes que Dios hizo por ti este año.")),
 choice(L("Whom does Mary praise in the Magnificat?", "¿A quién alaba María en el Magníficat?"),
  [L("Herself, for being chosen", "A sí misma, por ser elegida"), L("God, her Savior", "A Dios, su Salvador"), L("King Herod", "Al rey Herodes")], 1,
  L("The Church prays the Magnificat every evening, joining Mary's praise.",
    "La Iglesia reza el Magníficat todas las tardes, uniéndose a la alabanza de María.")),
 verse(("LUK", 1, 52, 53), DESERT,
  L("God brings down the powerful and lifts up the lowly; he fills the hungry and sends the rich away empty.",
    "Dios derriba a los poderosos y exalta a los humildes; a los hambrientos llena de bienes y a los ricos despide vacíos."),
  L("Mary sings of a great reversal. God's kingdom turns the world's values upside down.",
    "María canta un gran vuelco. El reino de Dios da vuelta los valores del mundo."),
  L("Do something this week for someone who is hungry.", "Haz algo esta semana por alguien que tiene hambre.")),
])

day(L("Joseph, the just man", "José, el hombre justo"), L("Matthew 1:18-24", "Mateo 1:18-24"), 1, [
 verse(("MAT", 1, 19), NIGHT,
  L("Joseph, a just man, did not want to shame Mary, and planned to separate from her quietly.",
    "José, que era justo, no quería exponer a María a la vergüenza, y pensó dejarla en secreto."),
  L("Joseph's justice is full of mercy. He looks for a way to protect Mary even before he understands.",
    "La justicia de José está llena de misericordia. Busca proteger a María incluso antes de entender."),
  L("Is there someone you could protect from shame or gossip? Do it quietly.",
    "¿Hay alguien a quien podrías proteger de la vergüenza o del chisme? Hazlo en silencio.")),
 verse(("MAT", 1, 20), NIGHT,
  L("In a dream an angel tells him: Joseph, son of David, do not be afraid to take Mary as your wife.",
    "En sueños un ángel le dice: José, hijo de David, no temas recibir a María tu esposa."),
  L("Through Joseph, Jesus legally belongs to the house of David, as the prophets foretold.",
    "Por José, Jesús pertenece legalmente a la casa de David, como anunciaron los profetas."),
  L("Ask Saint Joseph to help you trust God when plans change.",
    "Pídele a San José que te ayude a confiar en Dios cuando cambian los planes.")),
 choice(L("How does Joseph respond when he wakes up?", "¿Cómo responde José cuando despierta?"),
  [L("He argues with the angel", "Discute con el ángel"), L("He does what the angel commanded", "Hace lo que el ángel le mandó"), L("He leaves for Egypt alone", "Se va solo a Egipto")], 1,
  L("Joseph never speaks a word in the Gospels. His faith is in what he does.",
    "José no dice ni una palabra en los Evangelios. Su fe está en lo que hace.")),
 verse(("MAT", 1, 24), STABLE,
  L("Joseph woke up and did what the angel had commanded.",
    "José despertó del sueño e hizo como el ángel le había mandado."),
  L("Silent, prompt obedience: Joseph will do the same when he takes the family to Egypt and back.",
    "Obediencia silenciosa y pronta: José hará lo mismo cuando lleve a la familia a Egipto y de regreso."),
  L("What has God already asked you to do? Do it today, without waiting.",
    "¿Qué te pidió ya Dios que hagas? Hazlo hoy, sin esperar.")),
])

day(L("The dawn from on high", "La aurora de lo alto"), L("Luke 1, Isaiah 9", "Lucas 1, Isaías 9"), 1, [
 verse(("LUK", 1, 68), WREATH,
  L("Zechariah, who had been mute, blesses God: he has visited and redeemed his people.",
    "Zacarías, que había estado mudo, bendice a Dios: ha visitado y redimido a su pueblo."),
  L("This song, the Benedictus, is prayed by the Church every morning.",
    "Este canto, el Benedictus, lo reza la Iglesia todas las mañanas."),
  L("Start tomorrow morning by blessing God before anything else.",
    "Empieza mañana bendiciendo a Dios antes que nada.")),
 verse(("LUK", 1, 78, 79), NIGHT,
  L("Through God's tender mercy, the dawn from on high will visit us, to shine on those in darkness and guide our feet into peace.",
    "Por la entrañable misericordia de Dios, nos visitará la aurora de lo alto, para dar luz a los que están en tinieblas y guiar nuestros pies por camino de paz."),
  L("These verses join the whole route: the light of Isaiah 9, the Sun of Malachi 4, and the path of peace.",
    "Estos versículos unen todo el camino: la luz de Isaías 9, el Sol de Malaquías 4 y el camino de paz."),
  L("Where do your feet need to be guided into peace? Ask for it.",
    "¿Dónde necesitan tus pies ser guiados a la paz? Pídelo.")),
 choice(L("What does Zechariah call the coming Messiah?", "¿Cómo llama Zacarías al Mesías que viene?"),
  [L("The dawn from on high", "La aurora de lo alto"), L("The storm of God", "La tormenta de Dios"), L("A new temple", "Un templo nuevo")], 0,
  L("Tomorrow night the dawn arrives, in a stable in Bethlehem.",
    "Mañana a la noche llega la aurora, en un establo de Belén.")),
 verse(("ISA", 9, 6), STABLE,
  L("We return to the promise of the first week: a child is born to us.",
    "Volvemos a la promesa de la primera semana: un niño nos ha nacido."),
  L("Everything the prophets waited for is about to arrive, small and silent.",
    "Todo lo que esperaron los profetas está por llegar, pequeño y silencioso."),
  L("Prepare a place at home for the nativity scene, or for a moment of prayer tomorrow.",
    "Prepara en casa un lugar para el pesebre, o para un momento de oración mañana.")),
])

day(L("In the manger", "En el pesebre"), L("Luke 2:1-20", "Lucas 2:1-20"), 2, [
 verse(("LUK", 2, 7), STABLE,
  L("Mary gave birth to her firstborn son, wrapped him in cloths and laid him in a manger, because there was no room at the inn.",
    "María dio a luz a su hijo primogénito, lo envolvió en pañales y lo acostó en un pesebre, porque no había lugar en el mesón."),
  L("A manger is a feeding trough for animals. Bethlehem means \"house of bread\": the Bread of Life is laid where animals eat.",
    "Un pesebre es un comedero de animales. Belén significa \"casa del pan\": el Pan de Vida es puesto donde comen los animales."),
  L("Make room for Jesus tonight, even if it is just a quiet minute.",
    "Hazle lugar a Jesús esta noche, aunque sea un minuto de silencio.")),
 verse(("LUK", 2, 10, 11), FIELD,
  L("The angel tells the shepherds: do not be afraid, I bring good news of great joy for all people. A Savior is born.",
    "El ángel dice a los pastores: no teman, les traigo nuevas de gran gozo para todo el pueblo. Les ha nacido un Salvador."),
  L("The first to hear the news are shepherds, people on the edge of society, keeping watch at night.",
    "Los primeros en oír la noticia son pastores, gente al margen de la sociedad, que velaban de noche."),
  L("Share this good news with one person today.", "Comparte esta buena noticia con una persona hoy.")),
 verse(("LUK", 2, 14), NIGHT,
  L("Glory to God in the highest, and on earth peace to people of good will.",
    "Gloria a Dios en las alturas, y en la tierra paz a los hombres de buena voluntad."),
  L("The angels' song opens the Gloria we sing at Mass. Heaven and earth meet in a stable.",
    "El canto de los ángeles abre el Gloria que cantamos en Misa. Cielo y tierra se encuentran en un establo."),
  L("Sing or pray the Gloria tonight.", "Canta o reza el Gloria esta noche.")),
 choice(L("Who were the first to hear that Jesus was born?", "¿Quiénes fueron los primeros en oír que Jesús había nacido?"),
  [L("The priests in the Temple", "Los sacerdotes del Templo"), L("The shepherds keeping watch at night", "Los pastores que velaban de noche"), L("King Herod", "El rey Herodes")], 1,
  L("The route began with \"stay awake\". The shepherds were awake, and they were the first to see.",
    "El camino empezó con \"velen\". Los pastores estaban despiertos, y fueron los primeros en ver.")),
 verse(("LUK", 2, 19), STABLE,
  L("Mary kept all these things, pondering them in her heart.",
    "María guardaba todas estas cosas, meditándolas en su corazón."),
  L("Mary is the model of how to read Scripture: keep it, and turn it over in the heart.",
    "María es el modelo de cómo leer la Escritura: guardarla y darle vueltas en el corazón."),
  L("Which verse from these 24 days will you keep in your heart? Save it.",
    "¿Qué versículo de estos 24 días vas a guardar en tu corazón? Guárdalo.")),
])

assert len(days) == 24, len(days)

bundle = {
 "version": 1,
 "journeys": [
  {"id": "advent", "asset": "journey_advent", "terrain": "bethlehem", "seeded": True,
   "title": L("Advent: The Road to the Manger", "Adviento: camino al pesebre"),
   "subtitle": L("24 days to Christmas Eve", "24 días hasta Nochebuena"),
   "books": sorted({c["ref"]["book"] for d in days for c in d["cards"] if c["type"] == "verse"}),
   "totalDays": len(days), "days": days},
 ],
}
json.dump(bundle, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in days:
    print("== Day", d["day"], d["title"]["es"])
    for c in d["cards"]:
        if c["type"] == "verse":
            r = c["ref"]; print(f'  {r["book"]} {r["chapter"]}:{r["verseStart"]}-{r["verseEnd"]}  RV | {c["text"]["RV1909"]}')
print("scenes:", sorted({c["scene"] for d in days for c in d["cards"] if c["type"] == "verse"}))
