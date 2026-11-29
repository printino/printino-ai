# Printino AI – Konkretizacija problema, ciljev in tehničnih zahtev

## 1. Osnovni podatki

Številka skupine: **7**

Naslov projekta: **Printino AI**

Člani:

- Žane Bučan (63220036): zb26346@student.uni-lj.si
- Strahinja Đorđević (63220408): sd41384@student.uni-lj.si
- Gašper Jezovšek (63230129): gj51072@student.uni-lj.si
- Stjepan Sazonov (63220288): ss85171@student.uni-lj.si

Izbran tip projekta: **A – poslovni proces**

---

## 2. Problem, sedanje in želeno stanje

### 2.1 Opis problema

Projekt predstavlja nov način uporabe umetne inteligence in agentov za avtomatizacijo procesa 3D-tiska po meri. Cilj je, da bi na naši platformi vsak uporabnik hitro prišel od ideje do izdelanega 3D-modela in natisnjenega izdelka, brez posrednika. Proces izdelave in komunikacije poteka v sodelovanju agentov umetne inteligence in determinističnih korakov, izvedenih v kodi. Vhod je nestrukturiran (prosto besedilo, fotografije, približne mere), izjem je veliko, rezultat pa je fizičen izdelek. Prav pri takih procesih klasična avtomatizacija ne zadošča.

Platforma podpira dva primera uporabe:

1. **Nov izdelek.** Uporabnik želi izdelek, ki ga ni mogoče najti na spletu, ker še ne obstaja, npr. figurico izmišljenega lika v točno določeni pozi in oblačilih. Model nastane iz nič, ustvarjalni del procesa prevzame umetna inteligenca na podlagi uporabnikovega opisa.
2. **Obstoječ izdelek po specifikaciji.** Uporabnik natančno ve, kaj potrebuje, npr. nadomestni del za napravo, ki se je zlomil in ga ni mogoče kupiti ali je predrag. Uporabnik poda natančno specifikacijo (mere, obliko, namen), sistem pa na njeni podlagi izdela model, ki ji ustreza. Ključna je natančnost, ne ustvarjalnost.

Zaključek je v obeh primerih enak, uporabnik pa izbere:

- **samo 3D-model** – prejme datoteko modela, pripravljeno za tisk, in plača le stroške generiranja, predvsem stroške uporabe modelov umetne inteligence;
- **natisnjen izdelek** – model se natisne in pošlje uporabniku. Cena poleg stroškov generiranja vključuje še material, čas tiska in pošiljanje, ki jih sistem izračuna deterministično.

### 2.2 AS-IS – sedanje stanje

Udeleženci: **uporabnik** in **oblikovalec**.

1. Uporabnik, ki želi nekaj natisniti, poišče model, ki ga je nekdo že izdelal in objavil na spletu, npr. na platformi Printables.com, kjer skupnost deli modele, pripravljene za tisk.
2. Če tam ne najde tistega, kar želi, najame oblikovalca, mu svojo zamisel natančno opiše in počaka na rezultat.
3. Lahko pa model oblikuje sam, kar zahteva znanje CAD-orodij in izkušnje s 3D-tiskom.
4. Če uporabnik sam nima 3D tiskalnika, mora dodatno tudi najeti 3D tiskalnik

Težave:

- uporabnik se mora zadovoljiti s tem, kar je že nekdo izdelal in objavil;
- pri oblikovalcu je potreben posrednik, natančen opis zamisli in čakanje na rezultat;
- lastno oblikovanje zahteva znanje CAD-orodij in izkušnje s 3D-tiskom, ki jih večina uporabnikov nima;
- večina ljudi nima svojega 3D tiskalnika.

### 2.3 TO-BE – želeno stanje

1. **Zbiranje zahtev.** Uporabnik prek klepetalnega vmesnika na spletni platformi komunicira s prvim AI agentom, ki na podlagi opisa, fotografij in mer ugotavlja, kakšen izdelek uporabnik želi. Če so informacije nepopolne ali nenatančne, agent zastavlja dodatna vprašanja. Upošteva, ali gre za nov izdelek ali za izdelek po natančni specifikaciji. Ko so zbrane vse potrebne informacije, jih pretvori v strukturirano specifikacijo.
2. **Vizualna predstavitev.** Drugi AI agent na podlagi specifikacije generira eno ali več slik izdelka. Uporabnik lahko poda pripombe ali zahteva spremembe; korak se ponavlja, dokler uporabnik ni zadovoljen z zasnovo.
3. **Generiranje 3D-modela.** Po potrditvi zasnove se slike in specifikacija posredujejo agentu za generiranje 3D-modelov, ki ustvari model v formatu, primernem za nadaljnjo obdelavo in 3D-tisk.
4. **Validacija.** Validator preveri tehnično ustreznost modela za 3D-tisk. Ob napakah se informacije o njih vrnejo agentu za 3D-model, ki model popravi; postopek se lahko večkrat ponovi. Če model kljub temu ne ustreza, sistem obvesti uporabnika in po potrebi zahteva dodatne informacije.
5. **Potrditev in priprava na tisk.** Uporabniku se prikaže končni 3D-predogled, ki ga potrdi. Slicer model razdeli na plasti in na podlagi izbranega tiskalnika ter materiala pripravi navodila za tisk (G-koda).
6. **Tisk in zaključek.** Orkestrator tiska pošlje G-kodo enemu od tiskalnikov in sporoča stanje spletni platformi. Po tisku se naročilo označi kot dokončano, uporabnik prejme obvestilo in informacije o odpremi in dostavi. Pri digitalnem izdelku sistem namesto tiska omogoči prenos končnega 3D-modela.

### 2.4 Predvidene izboljšave

| Področje | AS-IS | TO-BE |
| --- | --- | --- |
| Izbira izdelkov | omejena na modele, ki jih je nekdo že objavil | model po meri za nov izdelek ali po natančni specifikaciji |
| Posrednik | oblikovalec, ki mu je treba zamisel opisati in počakati na rezultat | brez posrednika – agenti in deterministični koraki |
| Potrebno znanje | CAD-orodja in izkušnje s 3D-tiskom | opis v klepetu, fotografije in mere |
| Tiskljivost modela | odvisna od znanja oblikovalca ali uporabnika | samodejna validacija pred tiskom z zanko popravljanja |
| Cena | delo oblikovalca | stroški generiranja (+ material, čas tiska in pošiljanje pri fizičnem izdelku), izračunani deterministično |

---

## 3. Cilji in obseg

### 3.1 Cilji

| ID | Cilj | Kako preverimo |
| --- | --- | --- |
| C1 | Agent za zbiranje zahtev iz pogovora (besedilo, fotografije, mere) izdela strukturirano specifikacijo in pri nepopolnih podatkih zastavi dodatna vprašanja | specifikacija je veljavna po shemi `CadSpec` |
| C2 | Agent za vizualno predstavitev generira slike in jih po pripombah uporabnika ponovno generira | – |
| C3 | Agent za 3D-model iz specifikacije (in slik) ustvari model, primeren za tisk | model prestane validator (status `printable` ali `review_required`) |
| C4 | Validator preveri tehnično ustreznost modela (mere in merilo, zaprta mreža, debelina sten in minimalne dimenzije, stabilnost, združljivost s tiskalnikom) in napake vrne v popravek | poročilo validatorja (`validation.json`) |
| C5 | Slicer pripravi navodila za tisk glede na tiskalnik in material; cena se izračuna deterministično | – |
| C6 | Uporabnik izbere digitalni izdelek (prenos modela) ali fizični izdelek (tisk prek orkestratorja tiska in obvestila o stanju) | – |

### 3.2 Kaj bo končna implementacija omogočala

Avtomatiziran prehod od začetne uporabnikove ideje do digitalnega 3D-modela oziroma fizičnega izdelka za oba primera uporabe, pri čemer AI agenti skrbijo za interpretacijo zahtev in generiranje vsebine, deterministične komponente pa za tehnično preverjanje, pripravo in izvedbo 3D-tiska.

### 3.3 Kaj ni vključeno

Projekt ne vključuje implementacije naslednjih funkcionalnosti:

- Implementacije plačilnega sistema in obdelave spletnih plačil.
- Razvoja lastne programske opreme za omogočanje 3D-tiska, saj bo uporabljena obstoječa, prilagojena konfiguracija 3D-tiskalnika.
- Razvoja lastnega tiskalniškega sistema, temveč bo zagotovljena integracija z obstoječimi orodji in vmesniki 3D-tiskalnika.
- Podpore za več različnih modelov 3D-tiskalnikov. Testiranje bo omejeno na tiskalnik Bambu Lab A1.
- Implementacije popolnoma funkcionalnega orkestratorja za upravljanje več 3D-tiskalnikov.
- Implementacije sistema za sledenje pošiljkam in neposredne integracije z dostavnimi službami.
- Razvoja mobilne aplikacije.


### 3.4 Resnične in simulirane komponente

| Komponenta | Stanje |
| --- | --- |
| Jezikovni model | **resnično** – AWS Bedrock ali Google Gemini (`printino/llm.py`) |
| Generiranje CAD-kode in izvoz STL | **resnično** – CadQuery |
| Validator | **resnično** – trimesh, profil tiskalnika Bambu Lab A1 |
| Printanje | **neresnično** - testirano samo na enem 3D tiskalniku |
| Plačilo | **neresnično** - simulirano ali preskočimo |

### 3.5 Sodelovanje človeka

Po prijavi uporabnik sodeluje pri teh korakih:

| Korak | Odločitev uporabnika |
| --- | --- |
| Zbiranje zahtev | odgovarja na dodatna vprašanja agenta |
| Vizualna predstavitev | poda pripombe ali zahteva spremembe, dokler ni zadovoljen |
| Neuspešna validacija | prejme obvestilo o težavah in po potrebi poda dodatne informacije |
| Končni 3D-predogled | potrdi, da želi nadaljevati |
| Zaključek | izbere digitalni ali fizični izdelek |

---

## 4. Tehnična zasnova

### 4.1 Arhitekturni diagram

![Arhitektura](./img/AISIDT6.jpg)

### 4.2 Ključne komponente

| Komponenta | Vrsta | Odgovornost | Stanje |
| --- | --- | --- | --- |
| **Spletna platforma (Website)** | uporabniški vmesnik | klepet z uporabnikom, prikaz slik in 3D-predogleda, prikaz stanja naročila | načrtovano |
| **ChatBot** | agent | zbiranje zahtev in izdelava strukturirane specifikacije (JSON) | načrtovano; pogodba `CadSpec` je že definirana |
| **Image Generator** | agent | generiranje slik izdelka iz specifikacije | načrtovano |
| **3D Model Generator** | agent | generiranje in popravljanje 3D-modela | implementirano za generiranje s CadQuery |
| **Validation** | deterministični | preverjanje tiskljivosti, rezultat da/ne in poročilo o napakah | implementirano |
| **Slicer** | deterministični | STL → G-koda glede na tiskalnik in material | načrtovano |
| **Print Orchestrator** | deterministični | pošiljanje G-kode tiskalnikom 1…N, sporočanje stanja spletni platformi | preskočimo (test samo na enem tiskalniku) |

Povezave na diagramu: ChatBot pošlje specifikacijo (JSON) generatorju slik; slike gredo generatorju 3D-modela; model gre v validacijo (da/ne), STL v slicer, G-koda v orkestrator tiska, stanje pa nazaj na spletno platformo.

### 4.3 Tehnologije

Tehnologije, ki jih projekt že uporablja (`pyproject.toml`, `.github/`):

| Tehnologija | Namen v projektu |
| --- | --- |
| **Python 3.12, uv** | jezik in upravljanje odvisnosti (zaklenjen `uv.lock`) |
| **LangGraph** | graf procesa z vozlišči in pogojnimi prehodi, tipizirano stanje, podpora za checkpointer |
| **LangChain** (`init_chat_model`) | enoten vmesnik do LLM; ponudnika izberemo z okoljsko spremenljivko `BEDROCK_MODEL` ali `GEMINI_MODEL`, `temperature=0` |
| **AWS Bedrock / Google Gemini** | ponudnika LLM (neobvezni odvisnosti `bedrock` in `google`); Bedrock uporablja tudi AI-pregledovalnik PR |
| **Pydantic** | shema specifikacije `CadSpec` |
| **CadQuery** | generiranje 3D-modela iz kode, ki jo napiše LLM, in izvoz STL |
| **trimesh, NumPy** | validator (analiza mreže, mere) |
| **GitHub Actions, Ruff** | CI (lint in preverjanje oblike kode) in AI-pregled PR |

Predvidene tehnologije za prihodnje faze razvoja:

| Tehnologija | Namen v projektu |
| --- | --- |
| **OrcaSlicer** | Odprtokodno orodje za pretvorbo 3D-modelov v formatu `STL` v `G-code`. Omogočal bo pripravo modelov za 3D-tiskanje. |
| **OctoPrint in dodatna krmilna naprava** | Predvidena je uporaba `OctoPrinta`, nameščenega na dodatni napravi, ki bo povezana s 3D-tiskalnikom v lokalnem omrežju. Kot krmilna naprava bi se lahko uporabil `Raspberry Pi` ali `starejši prenosnik`. Naprava bo omogočala sprejemanje datotek za tiskanje, pošiljanje ukazov tiskalniku in spremljanje poteka tiskanja. Prek nje bo lahko osrednji sistem komuniciral s tiskalnikom, ne da bi moral biti tiskalnik neposredno izpostavljen zunanjemu omrežju.|


### 4.4 Agenti in deterministične komponente

#### Agent za zbiranje zahtev (ChatBot) - načrtovano

- **Naloga (prijava):** iz opisa, fotografij in mer ugotovi, kakšen izdelek uporabnik želi; pri nepopolnih podatkih zastavlja dodatna vprašanja; upošteva primer uporabe; izdela strukturirano specifikacijo.
- **Izhod (repozitorij):** objekt `CadSpec` (`printino/cad/spec.py`), ki ga po docstringu »klepetalni del zgradi med pogovorom z uporabnikom in ga preda CAD-grafu, ko so zahteve popolne«. Polja: tip in opis izdelka, mere X/Y/Z v mm, debelina sten, luknje (premer, število, položaji), toleranca, dodatni parametri, predpostavke. Shema je nespremenljiva in ne dovoljuje neznanih polj.

- **Orodja:** Agent bo uporabljal jezikovni model prek vmesnika LangChain za interpretacijo uporabnikovih zahtev, postavljanje dodatnih vprašanj in pripravo strukturirane specifikacije `CadSpec`. Za preverjanje popolnosti in pravilnosti strukture izhoda bo uporabljal Pydantic-shemo `CadSpec`.

- **Omejitve:** Agent ne bo neposredno generiral ali izvajal CAD-kode in ne bo samostojno sprožil tiskanja. Njegova naloga bo omejena na zbiranje, interpretacijo in strukturiranje uporabnikovih zahtev. Specifikacija mora ustrezati vnaprej definirani shemi `CadSpec`; agent ne sme dodajati poljubnih polj. Agent ne bo zagotavljal popolne pravilnosti interpretacije uporabnikovih opisov, fotografij ali mer, zato bo uporabnik lahko specifikacijo pregledal in dopolnil.

- **Obravnava neuspeha:** Če uporabnik poda nepopolne, nejasne ali medsebojno nasprotujoče si zahteve, bo agent zastavil dodatna vprašanja in poskušal pridobiti manjkajoče informacije. Če specifikacije kljub dodatnim vprašanjem ne bo mogoče sestaviti ali če izhod ne bo ustrezal shemi `CadSpec`, bo sistem uporabnika obvestil, da specifikacije ni mogoče pripraviti, in zahteval dopolnitev zahtev. V takem primeru se specifikacija ne bo posredovala CAD-grafu.

#### Agent za vizualno predstavitev (Image Generator) – načrtovano

- **Naloga (prijava):** generira eno ali več slik izdelka in jih ponovno generira po pripombah uporabnika.

- **Orodja:** Agent bo uporabljal jezikovni model oziroma model za generiranje slik, ki bo na podlagi strukturirane specifikacije `CadSpec` pripravil eno ali več vizualnih predstavitev izdelka.

- **Omejitve:** Agent bo generiral vizualne predstavitve izdelka na podlagi podane specifikacije, vendar slike ne bodo predstavljale zagotovila, da bo končni 3D-model ali fizični izdelek popolnoma enak prikazani zasnovi. Generirane slike bodo namenjene predvsem vizualni potrditvi ideje pred generiranjem 3D-modela. Agent ne bo neposredno spreminjal `CadSpec` ali generiral `CAD-kode`. Natančne dimenzije in tehnične zahteve bodo določene v strukturirani specifikaciji, ne zgolj na podlagi generirane slike.

- **Obravnava neuspeha:** Če generiranje slike ne uspe, če rezultat ne ustreza uporabnikovi specifikaciji ali če uporabnik z vizualno predstavitvijo ni zadovoljen, bo sistem omogočil ponovno generiranje na podlagi dodatnih uporabnikovih pripomb. Ob ponavljajočih se napakah generiranja bo sistem uporabnika obvestil o neuspehu in mu omogočil ponovni poskus. Če generiranje slik ne bo uspešno, se proces ne bo nadaljeval na korak generiranja 3D-modela, dokler uporabnik ne potrdi ustrezne zasnove oziroma dokler ne bo določena alternativna pot nadaljevanja.

#### Agent za 3D-model (3D Model Generator) – implementirano za CadQuery

- **Naloga:** vozlišče `cad_generator` iz `CadSpec` z LLM ustvari kodo CadQuery; vozlišče `repair` ob napaki izvoza ali validacije kodo popravi. Pri popravljanju LLM dobi specifikacijo, prejšnjo kodo, sporočilo o napaki in izmerjene vrednosti iz validatorja.
- **Orodja in pravila (`printino/prompts.py`):** samo Python in CadQuery; rezultat mora biti v spremenljivki `result`; enota milimeter; brez izvoza STL, `show_object()`, `print()`, zunanjih datotek, omrežja, `subprocess`, `os`, `sys`, `socket`, `eval` in `exec`; model naj bo ena zaprta (watertight) telesa, primerna za tisk.
- **Omejitve (koda):**
  - varovalo kode (`printino/nodes/code_guard.py`) pred izvedbo statično pregleda kodo: dovoljena sta le uvoza `cadquery` in `math`, prepovedane so nevarne vgrajene funkcije (`eval`, `exec`, `open`, `getattr` …), imena z dvojnim podčrtajem in metode za uvoz, izvoz ali shranjevanje datotek;
  - izvoz STL (`printino/nodes/stl_exporter.py`) izvede kodo v ločenem procesu s časovno omejitvijo 60 s in okoljem brez API-ključev in poverilnic;
  - največ 3 popravki (`MAX_REPAIRS = 3` v `printino/agent.py`).
  - Po docstringu varovala to ni peskovnik: preden bo funkcionalnost dostopna drugim uporabnikom, je potrebna izvedba v izoliranem vsebniku brez omrežja.
- **Obravnava neuspeha:** prazna koda, zavrnjena koda ali neuspel izvoz ne povzročijo izjeme, temveč status `failed`, ki sproži popravek. Po 3 neuspešnih popravkih se graf konča s statusom `failed` ali `not_printable`.

#### Validator – implementirano

Validator (`printino/nodes/validator.py`) preverja:

- **veljavnost mreže** (napaka): končne koordinate oglišč, zaprta mreža (watertight), dosledna orientacija ploskev, veljaven volumen, pozitiven končen volumen;
- **število ločenih teles** (opozorilo);
- **mere** (napaka): izmerjeni okvir modela v X, Y, Z glede na mere v `CadSpec`; dovoljeno odstopanje je `tolerance` iz specifikacije ali privzeto max(0,1 mm; 1 % največje mere);
- **velikost glede na tiskalnik** (napaka): profil Bambu Lab A1 (256 × 256 × 256 mm, rob 3 mm, dovoljen zasuk za 90° na plošči).

Status je `not_printable` ob vsaj eni napaki, `review_required` ob samih opozorilih in `printable` sicer. Od preverjanj iz prijave še niso implementirani: debelina sten in minimalne dimenzije elementov, stabilnost modela in združljivost materiala s tiskalnikom (profil tiskalnika že vsebuje seznam priporočenih in nepriporočenih materialov, ki pa se še ne preverja).

#### Slicer in orkestrator tiska – načrtovano

- **Orodja:** `Slicer` bo uporabljal orodje za pretvorbo potrjenega 3D-modela (`STL`) v `G-code`, ki vsebuje navodila za 3D-tiskanje. Pri tem bo upošteval nastavitve tiskanja, kot so izbrani material, višina sloja, polnitev in druge parametre tiskanja. `Orkestrator tiska` bo skrbel za povezavo med pripravljenim `G-code-om` in 3D-tiskalnikom `Bambu Lab A1` ter za upravljanje poteka tiskanja. 

- **Omejitve:** `Slicer` in `orkestrator` bosta omejena na podporo tiskalniku `Bambu Lab A1` in na vnaprej definirane nastavitve tiskanja. Sistem ne bo samostojno prilagajal vseh parametrov tiskanja glede na lastnosti materiala ali kompleksnost modela. Prav tako ne bo zagotavljal uspešnega fizičnega tiska v vseh primerih, saj je rezultat odvisen od lastnosti modela, materiala, nastavitev tiskanja in stanja tiskalnika. `Orkestrator` ne bo upravljal drugih modelov tiskalnikov ali izvajal naprednega upravljanja tiskarske farme.

- **Obravnava neuspeha:** Če `slicer` ne bo uspel ustvariti `G-code-a` ali če bo model oziroma konfiguracija neustrezna za tiskanje, bo sistem omogočil popravek modela ali nastavitev tiskanja. Če med tiskom pride do napake tiskalnika, prekinitve povezave ali neuspešnega tiskanja, bo `orkestrator` zaznal napako, ter uporabnika obvestil o stanju tiskanja. V primeru neuspešne priprave datoteke za tiskanje se tiskanje ne bo začelo, dokler napaka ne bo odpravljena.

### 4.5 Vrsta izvedbe in vodenje stanja procesa (tip A)

**Vrsta izvedbe: agentna podpora.** V implementiranem grafu (`printino/agent.py`) je vrstni red korakov določen s fiksnimi in pogojnimi prehodi v kodi (`check_export`, `check_validation`), ne z odločitvami LLM. Agenti (LLM) izvajajo naloge znotraj posameznih vozlišč (generiranje in popravljanje kode), o nadaljevanju pa odločajo deterministična pravila (status validacije, število popravkov).

**Komponenta, ki vodi stanje in izvajanje:** **LangGraph**. Implementirani CAD-graf ima tipizirano stanje `CADState` (`printino/state.py`): `cad_spec`, `run_id`, `print_settings`, `cad_code`, `stl_path`, `validation_results`, `validation_status`, `repair_attempts`, `error_message`. Graf sprejme checkpointer (`build_graph(checkpointer=None)`), ki pa še ni izbran.


**Povezanost CAD-grafa:** Chatbot bo na podlagi uporabnikovih zahtev pripravil strukturirano specifikacijo `CadSpec`, ki jo bo posredoval agentu za generiranje slik. Ta bo skupaj s specifikacijo vhodne podatke posredoval CAD-grafu. CAD-graf bo na podlagi prejetih podatkov ustvaril 3D-model, izvedel njegovo validacijo in po potrebi poskušal odpraviti ugotovljene napake. Po uspešni validaciji bo model posredovan v naslednji korak, kjer bo vizualno predstavljen uporabniku in pripravljen za nadaljnjo obdelavo. Po potrditvi modela bo proces nadaljeval slicer, ki bo ustvaril `G-code` za izbrani 3D-tiskalnik. Orkestrator tiska bo nato skrbel za posredovanje datoteke tiskalniku in spremljanje poteka tiskanja. Posamezne komponente bodo med seboj komunicirale prek jasno določenih vhodnih in izhodnih podatkovnih struktur, s čimer bo zagotovljena ločljivost in lažje vzdrževanje sistema.

### 4.6 BPMN – AS-IS

Legenda:

- **človeške naloge** (rumeno): *user task* – delo v platformi; *manual task* – fizično delo ali delo zunaj sistema;
- **avtomatizirane naloge** (modro): *service task* – deterministična komponenta;
- **agentne naloge** (vijolično, oznaka `[AI]`): *service task*, ki ga izvede AI agent;
- **odločitve**: ekskluzivni prehodi (XOR);
- **izjeme**: vmesni dogodki na robu naloge (*boundary events*) in končni dogodki.

![BPMN AS-IS](./img/as-is.svg)

### 4.7 BPMN – TO-BE

Odločitve v procesu po prijavi in repozitoriju:

- **Podatki popolni?** – agent zastavlja dodatna vprašanja, dokler specifikacija ni popolna;
- **Zasnova potrjena?** – ponovno generiranje slik po pripombah uporabnika;
- **Model veljaven?** – zanka validacija → popravek (v implementaciji največ 3 popravki), nato obvestilo uporabniku in zahteva za dodatne informacije;
- **Digitalno ali fizično?** – prenos modela ali tisk.

![BPMN TO-BE](./img/to-be.svg)

---

## 5. Načrt evalvacije

### 5.1 Testni primeri

Obstoječa testna množica za CAD-del: **10 specifikacij** v `tests/cad_specs.py`:

| Test | Opis (skrajšano) |
| --- | --- |
| hexagonal_nut | matica za vijak M10, 17 mm med ploskvama, višina 8 mm, luknja 10,2 mm |
| washer | podložka za M8, zunanji premer 20 mm, luknja 8,5 mm, debelina 2 mm |
| pipe_sleeve | votel tulec, notranji premer 25,5 mm, zunanji 35 mm, dolžina 40 mm |
| pipe_adapter | adapter med cevema 20 mm in 30 mm, dolžina 50 mm, stena 2 mm |
| salt_shaker_coaster | podstavek za solnico z vdolbino 48 mm, debelina 4 mm, okrasni rob, največ 80 mm |
| phone_stand | stojalo za telefon (75 × 10 mm), kot ~65°, širina 90 mm |
| cable_clip | sponka za kabel 6 mm z luknjo za vijak 4 mm, podnožje 20 × 25 × 3 mm |
| storage_box | škatla 80 × 60 × 40 mm, stena 2 mm, snemljiv pokrov |
| spacer | distančnik, zunanji premer 18 mm, notranji 8,2 mm, višina 12 mm |
| desktop_organizer | organizator s tremi predali za pisala (12 mm, globina 100 mm), največ 120 × 60 × 110 mm |

Teste požene `uv run python tests/run_all_tests_first_stage.py` (kliče živi LLM).

### 5.2 Primerjava AS-IS in TO-BE

Za primerjavo procesov AS-IS in TO-BE bomo uporabili enake testne primere, enake vhodne podatke in vnaprej določene kriterije pravilnosti. Na ta način bomo zagotovili, da bodo rezultati primerljivi in da razlike ne bodo posledica različnih zahtev ali pogojev testiranja.

Testiranje bo zajemalo oba glavna primera uporabe sistema Printino AI:
- **Izdelava novega izdelka:** uporabnik poda opis željenega izdelka, sistem pa mora na podlagi zahtev pripraviti ustrezen 3D-model.
- **Rekonstrukcija obstoječega izdelka:** uporabnik poda opis, fotografijo ali mere obstoječega predmeta, sistem pa mora pripraviti 3D-model, ki čim bolj ustreza podanim zahtevam.

Za vsak testni primer bomo vnaprej določili pričakovane lastnosti rezultata, kot so ustreznost geometrije, pravilnost dimenzij, izpolnjevanje uporabnikovih zahtev in tehnična primernost modela za 3D-tiskanje. Isti kriteriji bodo uporabljeni pri ocenjevanju rezultatov obeh procesov.

Rezultate bomo primerjali glede na naslednje kriterije:
- **Pravilnost rezultata:** ali ustvarjeni model ustreza zahtevam in pričakovanim lastnostim testnega primera.
- **Tehnična ustreznost:** ali je model veljaven in primeren za nadaljnjo obdelavo oziroma 3D-tiskanje.
- **Čas izvedbe:** koliko časa je potrebnega od podaje zahtev do priprave ustreznega rezultata.
- **Stopnja avtomatizacije:** koliko korakov mora uporabnik opraviti ročno in koliko jih izvede sistem samodejno.
- **Uspešnost izvedbe:** delež testnih primerov, pri katerih je bil dosežen ustrezen rezultat brez ročnega posega oziroma po dovoljenem številu popravkov.

Pri obeh procesih bomo uporabili enako število testnih primerov in enaka merila ocenjevanja. Rezultate bomo zabeležili v primerjalno tabelo ter na podlagi ugotovitev ocenili, ali rešitev TO-BE izboljšuje učinkovitost, stopnjo avtomatizacije in kakovost rezultatov v primerjavi s procesom AS-IS.

### 5.3 Metrike

Metrike, ki jih testni zaganjalnik že meri (`summary.json`):

| Metrika | Vir |
| --- | --- |
| delež uspešnih testov (status `printable` ali `review_required`) | `summary.json` |
| število popravkov na test | `repair_attempts` |
| napake in opozorila validatorja | `validation.json` (`errors`, `warnings`) |
| pričakovane in dejanske mere ter dovoljeno odstopanje | `validation.json` (`expected_dimensions`, `actual_dimensions`, `dimension_tolerance_mm`) |

### 5.4 Kriteriji uspeha

Uspešnost projekta Printino AI bomo ocenjevali na podlagi funkcionalnosti sistema, kakovosti ustvarjenih 3D-modelov, uspešnosti avtomatizacije procesa in zanesljivosti posameznih komponent.

Projekt bomo šteli za uspešen, če bodo izpolnjeni naslednji kriteriji:

- **Uspešno zbiranje zahtev:** Sistem bo sposoben na podlagi uporabnikovega opisa zbrati ključne informacije o želenem izdelku in pripraviti strukturirano specifikacijo `CadSpec`, ki ustreza vnaprej določeni shemi.

- **Uspešno generiranje 3D-modelov:** CAD-agent bo na podlagi veljavne specifikacije ustvaril 3D-model v formatu STL.

- **Tehnična ustreznost modelov:** Ustvarjeni modeli bodo uspešno prestali validacijo, ki preverja celovitost mreže, dimenzije in skladnost z omejitvami tiskalnika Bambu Lab A1.

- **Uspešno odpravljanje napak:** Sistem bo ob neuspešni validaciji poskusil samodejno popraviti CAD-kodo.

- **Uspešna vizualna predstavitev:** Sistem bo omogočal pripravo vizualne predstavitve izdelka na podlagi uporabnikovih zahtev in pridobitev uporabnikove potrditve pred nadaljevanjem procesa.

- **Uspešna priprava na tiskanje:** Sistem bo omogočal pretvorbo potrjenega 3D-modela v G-code in njegovo posredovanje tiskalniku Bambu Lab A1.

Uspešnost posameznih funkcionalnosti bomo preverjali s testnimi primeri.

### 5.5 Dokazi

Testni zaganjalnik za vsak primer shrani v `tests/output/test_results/<test>/`:

- `spec.json` – specifikacija,
- `model.py` – generirana koda CadQuery,
- `model.stl` – model (če je bil izvožen),
- `validation.json` – poročilo validatorja,

skupni povzetek pa v `summary.json`. Pri vsakem teku se koda vsakega poskusa shrani tudi v `output/<run_id>/model.py`. Dnevniki (`printino/logging_config.py`) beležijo potek generiranja, izvoza, validacije in popravkov.

---

## 6. Trenutno stanje implementacije in doseženi cilji

### 6.1 Že implementirano

Implementiran je CAD-del procesa: od strukturirane specifikacije do validiranega STL-modela, z zanko popravljanja. Klepetalni del, generiranje slik, slicer, izračun cene, spletna platforma in tisk še niso implementirani.

```text
CadSpec ─▶ cad_generator (LLM) ─▶ stl_export ─▶ validator ─▶ konec (printable / review_required)
                                     ▲  │ napaka     │ napaka
                                     │  ▼            ▼
                                     └── repair (LLM, največ 3-krat) ◀┘
```

| Del | Opis | Dokaz |
| --- | --- | --- |
| Repozitorij in okolje | Python 3.12 projekt z uv, modul `printino` | PR #1, #8 |
| Specifikacija `CadSpec` | Pydantic-shema, pogodba med klepetalnim in CAD-delom (`printino/cad/spec.py`) | PR #8 |
| CAD-graf (LangGraph) | vozlišča `cad_generator`, `stl_export`, `validator`, `repair`, pogojni prehodi, `MAX_REPAIRS = 3`, stanje `CADState` (`printino/agent.py`, `printino/state.py`) | PR #8 |
| Generiranje in popravljanje kode | LLM ustvari kodo CadQuery in jo popravlja; normalizacija kode (`printino/nodes/cad_generator.py`, `repair.py`, `llm_utils.py`, `printino/prompts.py`) | PR #8, rezultati v 6.1.1 |
| Varovalo kode | statični pregled AST pred izvedbo (`printino/nodes/code_guard.py`) | PR #8 |
| Izvoz STL | ločen proces, 60 s, okolje brez poverilnic, mapa `output/<run_id>/` (`printino/nodes/stl_exporter.py`) | PR #8 |
| Validator | mreža, ločena telesa, mere, Bambu Lab A1 (`printino/nodes/validator.py`) | PR #8, `validation.json` |
| Izbira LLM | Bedrock ali Gemini prek okoljske spremenljivke (`printino/llm.py`) | PR #8 |
| Testni zaganjalnik | 10 specifikacij in skripta za zagon (`tests/`) | `summary.json` |
| CI | Ruff lint in format ob vsakem PR na `main` (`.github/workflows/ci.yml`) | PR #1 |
| Razvojni proces | naslovi PR `chore/fix/feature`, predloga PR | `README.md`, `.github/pull_request_template.md` |
| AI-pregledovalnik PR | ukaz `/review` sproži pregled z LLM prek AWS Bedrock, le ob zelenem CI; ugotovitve kot inline komentarji (`.github/workflows/ai_review.yml`, `.github/scripts/ai_review.py`) | PR #2, #4, #6 |

#### 6.1.1 Prvi poskusi

Rezultati zagona 10 testnih specifikacij:

| Test | Končni status | Popravki |
| --- | --- | --- |
| hexagonal_nut | `not_printable` | 3 |
| washer | `printable` | 1 |
| pipe_sleeve | `printable` | 0 |
| pipe_adapter | `printable` | 0 |
| salt_shaker_coaster | `failed` | 3 |
| phone_stand | `printable` | 0 |
| cable_clip | `failed_exception` | 0 |
| storage_box | `failed` | 3 |
| spacer | `printable` | 0 |
| desktop_organizer | `printable` | 1 |

6/10 modelov je prestalo validacijo (4 brez popravka, 2 po enem popravku). Pri treh primerih trije popravki niso zadostovali, pri enem se je tek končal z izjemo.

Primeri generiranih modelov (STL, prikazan v Online 3D Viewer):

**Podložka** – *»Create a washer for an M8 bolt. The washer should have an outer diameter of 20 mm, an inner hole diameter of 8.5 mm and a thickness of 2 mm.«*

![Washer](./img/washer.png)

**Škatla** – *»Create a small rectangular storage box with outer dimensions of 80 x 60 x 40 mm. The wall thickness should be 2 mm. Include a removable lid with a simple fitting mechanism.«*

![Box](./img/box.png)

**Podstavek** – *»Create a creative 3D printable coaster for a salt shaker with a bottom diameter of 45 mm. It should have a recessed circular area with a diameter of 48 mm, a thickness of 4 mm and a decorative outer edge. Overall diameter must not exceed 80 mm.«*

![coaster](./img/coaster.png)

### 6.2 Izpolnjeni cilji

| Cilj | Stanje | Utemeljitev |
| --- | --- | --- |
| C1 – zbiranje zahtev | ni implementirano | definirana je le izhodna shema `CadSpec` |
| C2 – vizualna predstavitev | ni implementirano | – |
| C3 – generiranje 3D-modela | **delno** | generiranje s CadQuery iz `CadSpec` z zanko popravljanja; 6/10 testov uspešnih |
| C4 – validacija | **delno** | implementirani: veljavnost mreže, mere, velikost glede na tiskalnik, vračanje napak v popravek; manjkajo debelina sten, minimalne dimenzije, stabilnost, materiali |
| C5 – slicer in cena | ni implementirano | – |
| C6 – digitalni / fizični izdelek | ni implementirano | – |

### 6.3 Načrtovano

- izvedba generirane kode v izoliranem vsebniku brez omrežja (docstring v `code_guard.py`);
- preostala preverjanja validatorja iz prijave (debelina sten, minimalne dimenzije, stabilnost, združljivost s tiskalnikom in materialom);
- agent za zbiranje zahtev, ki ustvari `CadSpec`;
- agent za vizualno predstavitev;
- slicer, izračun cene, orkestrator tiska;
- spletna platforma.

### 6.4 Kako smo preverili delovanje

- CAD-graf: zagon `uv run python tests/run_all_tests_first_stage.py` na 10 specifikacijah; rezultati v 6.1.1, artefakti v `tests/output/test_results/`;
- pregled generiranih STL-modelov v pregledovalniku Online 3D Viewer;
- CI: PR na `main` gredo skozi `ruff check` in `ruff format --check`;
- AI-pregledovalnik: preizkušen na PR (PR #4 in #6 popravljata napake, odkrite pri preizkusu).
