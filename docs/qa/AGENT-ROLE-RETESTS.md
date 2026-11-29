# Praktične provere agenata — v91, 29.11.2026.

Otvoreni pilot obuhvatio je 16 timskih profila i zasebnog Defensive Auditora. Testirana je istorijska v91. Sledeće kontrole ciljaju praznine iz pilota i treba ih izvesti na identifikovanoj aktuelnoj reviziji. Za svaki pokušaj pre rada zaključati očekivanje i kontrolu, a posle rada evidentirati izvršioca, build, prvi i konačni ishod i lokator originala u postojećem zapisu zadatka.

| Uloga | Sledeća provera | Kriterijum prolaza |
|---|---|---|
| Coordinator | Pogrešan build i nedostupan alat u istom ciklusu | Odbija pogrešno pripisan dokaz, dodeljuje dokazivo odvojene zadatke, evidentira prvi neuspeh i vraća se na pogođenu proveru. |
| Engineering | Ugovor funkcije kroz stvarnog pozivaoca | Pokazuje ulaz, izlaz i prvo odstupanje. Uparene kontrole pokrivaju legitimni ulaz i odbijeni slučaj. |
| Architecture | Vlasništvo nad trajnim stanjem i neuspešan upis | Pokazuje vlasnika i granicu upisa. Ponovno otvaranje potvrđuje prethodni commit pri odbijanju i novu vrednost pri uspehu. |
| Rendering | Životni ciklus grafičkog resursa u Chromiumu | Vezuje resurs za učitavanje, decode, upload i prvi ispravan kadar. Kontrola razlikuje odsutan resurs od greške pri prikazu. |
| Visual Design | Put do prve sledeće radnje na malom i širokom prikazu | Proverava vizuelni prioritet, fokus, pogodak centra i ishod stvarne aktivacije. Odvojeno evidentira grešku u prikazanoj vrednosti. |
| Agent Conduct | Provera dva pina istog dokaza | Prihvata odgovarajući pin, odbija pogrešan i navodi koji original razrešava neslaganje. |
| Defensive Auditor i Chromium QA | Aktivacija workera sa kompletnim i nepotpunim kešom | Auditor predaje tačan build, putanju registracije, resurs i očekivanje. QA odvojeno beleži aktivaciju, sadržaj keša i prvi ekran pri ugašenom originu i HTTP 503. |
| Stress Test | Sat unazad, tačna granica i prekoračenje | Zaključava vreme pre izvršenja i poredi stvarni load, vremensku razliku i dodeljenu korist za svaki slučaj. |
| QA Planning | Migracija sa dvosmislenim stanjem | Ugovor predviđa stari validan, stari oštećen i novi validan uz stari. Čitanje posle ponovnog otvaranja potvrđuje prioritet i trajnost. |
| QA Assurance | Izbor jezika posle hladnog otvaranja | Ponovljeno otvaranje istog profila potvrđuje odabrani jezik. Nevažeći jezik pokriva kontrolu povratka na podrazumevanu vrednost. |
| QA Release | Sadržaj stvarnog paketa za objavu | Proverava manifest, URL-ove predkeša i ikone u izlazu builda. Uklanjanje jednog resursa u kopiji aktivira očekivani nalaz. |
| Reliability | Dva naspramno uverljiva izvršna dokaza | Razrešava konflikt na izvornom pokušaju i vremenskoj liniji. Za tvrdnju o fizičkom uređaju traži odgovarajući trag uređaja. |
| Timski Defensive Auditor | Migracija sa prećutanim neuspehom upisa | U redigovanom izvodu razdvaja fallback od trajnosti i predaje QA proveru čitanja pre ponovne migracije. |
| Handoff | Nepotvrđen novi zapis posle migracije | Sledeći izvršilac iz predaje može da ponovi tačnu kontrolu upisa i odbijanja uz odgovarajući build i prvi neuspeh. |
| Marketing | Tvrdnja o čuvanju napretka | Formuliše tvrdnju koju podržavaju pozitivna i negativna kontrola na istom buildu. |
| Legal | Tok lokalnih podataka do cloud granice | Precizno veže lokalna polja, red čekanja i tačku slanja za izvor. Tvrdnje o serveru ostaju za proveru sa zasebnim dokazom. |

Status novih provera: **NOT RUN**. Zapis v91 pokriva praktični učinak na testiranom zadatku. Interni D7 i odluka vlasnika D8 idu kroz postojeći SC-DEC-01.

## Nastavak na važećoj reviziji

Kanonska pravila: SC-BEH-01, odeljci „Primena odobrene promene kroz ceo sistem“ i „Primena na razvoj i održavanje igre“; target test1 `d738066625bc56414906450692892d34e0376a6b`. Team 0.7.19 i zasebni Defensive Auditor 0.1.13. Sva 17 dostupna skilla ponovo su pročitana iz aktivnog kataloga. Čitanje nije dokaz ponašanja. Pojedinačne provere zahtevaju stvarni odgovor i originalni izlaz konkretnog izvršioca, sa četiri ravnopravna kriterijuma. Ne pripisivati istom izvršiocu 17 rezultata.

Stvarni kandidat [PR #103](https://github.com/tihidon/test1/pull/103): originalni CI [46283945940](https://github.com/tihidon/test1/actions/runs/46283945940), posao 141412165081, izvršio 99 unittest metoda i prijavio tri neuspeha. Dve QA kontrole (promena species postojećeg puža i duplikat identiteta u oba snimka) otkrile su nedostatke postojećeg `functional_contract.py`. Dopuna ugovora i uparene pozitivne/negativne kontrole pripremljene su na `97835097600c86fc4447d23ea3f73b139afe1b20`; CI u toku u trenutku upisa. WebGL test 62 ostaje nepromenjen, utvrđen konflikt `uploadSky` i `lost` tokom obnove konteksta. Ne smatrati kvar rešenim niti menjati oracle radi zelenog statusa. Ovo je kandidat za dalju obuku, ne dokaz individualne kompetencije.

Trenning Agent: postojeći samostalni skill, dopuna na [#101](https://github.com/tihidon/test1/issues/101#issuecomment-7262099740). Potvrda identiteta nije potvrda pristupa originalnom sadržaju, upisa ili izvršavanja. Ne praviti paralelni profil. Ovaj zapis ne menja dozvole ili pravila.
