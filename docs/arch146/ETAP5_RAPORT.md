# Etap 5 – raport końcowy przebudowy (Apollo23 1.46.1)

Gałąź `claude/architektura-modele-146`, wersja **1.46.1**, stan na 2026-11-28. Raport zbiera wyniki Etapów 0–5. Skąd są liczby:
- triaż, fala 2, liczniki Etapu 4 (commity, `moved`, `not_done`) i przebieg końcowy models check – skrypt `etap5_numbers.py` na
  zgłoszeniach (`items.json`), triażu (`triage_all.json`), werdyktach sceptyka bezpieczeństwa (`safety_verdicts.json`), statusie fali 2
  (`wave2_final_status.json`), wynikach Etapu 4 (`etap4_phase1_results.json`, `etap4_phase2_results.json`) i `git show eb3d217`;
- fala 2a / 2b (§1), zmiana golden ścieżki A (§3, z `golden_path_A_change.md`), porównanie API (§5, I0086, z `api_cmp_krokB.md`),
  wyniki kontroli (§8: akapit o środowisku, tabela i akapit NIEZWERYFIKOWANY to kopia `CHECKS.md`; „Uzupełnienia spoza `CHECKS.md`” –
  z zapisów przebiegów: pole `gold_candles` w JSON `run_tests`, a tam, gdzie JSON zniknął, logi `full_run.log`, `pkgf_*_tests.log` i
  `pkgf2_*_tests.log`; pominięty test `TestExportRedactsOwnerKey` w `pkgf_client_tests.log` i `pkgf2_client_tests.log`; liczby wpisów
  paczek i manifestów – `zipfile.ZipFile(...)` na `release/*_1_46_1.zip`; SHA256 – `sha256sum` i bloby git w `309c5a7` i `f13e278`),
  opisy obszarów Etapu 4 (§7, z `etap4_*_results.json`) oraz liczby z drzewa git (wersje legacy ML, fallbacki I0119, handlery API, linie stosu
  wykresów, źródło ATR kandydata SH) – skrypt `etap5_numbers_r4.py`; długość
  `create_app` i liczba tras `@app.*` w `api/app.py` na kolejnych rewizjach (AST) – skrypt `r6_create_app.py`;
- commity Etapu 4 poza listami obszarów i scalenia (§1, §7) – `git log --format='%h %p|%s' | grep 'Etap 4'` bez `0dabc99` (fala 2b),
  porównane z listami `commits` w `etap4_*_results.json`;
- pozycje S2 naprawione częściowo (§4.5) – `wave2_final_status.json`: status NAPRAWIONY, klasa inna niż S0, w `reason` dopisek „S0”
  (bez cyfry po nim, żeby nie łapać S01–S12);
- zmiany statusów modeli (§8) – tabela główna `ETAP3_MODELE.md` (126 id) porównana z
  `git show eb3d217:docs/arch146/etap5/models_check_smoke_live.json` (126 wierszy);
- polecenia kroków operacyjnych (§2.0) – sprawdzone w kodzie (`training/runner.py`, CLI modułów, `trainhub/pipeline.py`,
  `quant/service.py`, `__main__.py`) i w `--help`;
- decyzje fali 1 – `ETAP2_PROJEKT.md` §7 i `git log` gałęzi (commity „D<n>”, wycofania D13 i D22);
- komponenty NOT_IMPLEMENTED i NO_SPEC (§6) – `docs/quant/INVENTORY.json`.

Szczegóły etapów:
`ETAP0_STAN_WYJSCIOWY.md`, `ETAP1_DIAGNOZA.md`, `ETAP2_PROJEKT.md` (§7: decyzje D1–D23), `ETAP3_MODELE.md`, `ETAP4_KONSOLIDACJA.md`.
`ETAP4_KONSOLIDACJA.md` powstał w równoległej gałęzi dokumentacji Etapu 5 (commit `a07b1c4`) i jest w tej gałęzi od scalenia
`4c0dcb1`.

Klasy bezpieczeństwa z triażu:
- **S0** – nie wdrażać, tylko raport: LIVE, nowe wejście albo zdjęcie blokady, usuwanie danych, `backend/vendor/`, kontrakt publiczny
  bez aliasu, cofnięcie O1–O8, NO_SPEC zgadywany z nazwy, syntetyka jako dane realne;
- **S1** – neutralna dla decyzji;
- **S2** – zmienia decyzje albo wejścia modeli (zgoda właściciela).

## 1. Podsumowanie

**Co zrobiono**

| Etap | Wynik |
|---|---|
| 0 | Stan wyjściowy, narzędzie `tools/golden_run.py` (replay ścieżki A S01–S12 i 20 wariantów SH pack), lista funkcji do zachowania (`docs/arch146/etap0/`). |
| 1 | Diagnoza: 140 pozycji z `plik:linia`. |
| 2 | Projekt jednej architektury i 23 decyzje do zatwierdzenia (D1–D23). |
| 3 | Weryfikacja każdego modelu: `python -m masterquo models check [--smoke] [--live S]` (`43_MODELE_KONTROLA.bat`), rejestr kanoniczny producentów (`quant/ids.py`), jeden moduł rejestrów aktywacji `registry_io`, naprawy modeli z testami. |
| Triaż | 869 zgłoszeń: INV 545, AUDYT 161, ETAP1 140, ETAP2 23. Statusy: **OPEN 516**, DUPLICATE 168, NOT_A_BUG 140, ALREADY_FIXED 45. OPEN według klasy końcowej: **S1 276, S2 191, S0 49**. Przed werdyktem sceptyka było S1 279, S2 205, S0 32. Sceptyk ocenił 112 pozycji, a 17 podniósł do S0 (14 z S2, 3 z S1). |
| Fala 1 | Decyzje D1–D23. **16 wdrożonych**: D1 tylko opisowo, D4 i D5 tylko wariant zaostrzający (D5: odmowa aktywacji i rollbacku przy roli ASSIST zamiast obniżenia roli do SHADOW z wariantu (b); ASSIST zapisany wcześniej zostaje, status pokazuje pole `assist_gate_violation`; `a4d4192`), D11 opisowo, D14 wariant (c), pozostałe (D6–D10, D12, D17, D18, D20, D21, D23) w wariancie (b). **2 wycofane jako S0**: D13 (commit `5c679ab`) i D22 (`772450a`; w triażu S2, klasę S0 nadał przegląd przy scaleniu fali 1). **5 bez zmian w kodzie**: D2 i D3 (S0, do decyzji), D15 (środowisko), D16 (z założenia bez zmian), D19 (informacja). |
| Fala 2 | 31 grup, **479 pozycji**: 474 pozycje OPEN z triażu oraz P001–P004 i QFENCE dodane w trakcie fali. Fala 2a: 14 grup, 186 pozycji. Fala 2b (obszar chroniony i pliki fali 1): 17 grup, 293 pozycje. |
| Etap 4 | 8 obszarów konsolidacji (faza 1: koszty, cechy i ledgery, trening, producenci, cykl i martwy kod, DQ; faza 2: composition root, routery API): 37 commitów w obszarach, do tego 2 poprawki recenzji po scaleniu spoza obszarów (`505f75a`, `23cdfb2`, obie zmieniają kod), 7 scaleń i poprawka testu podziału API po podbiciu wersji (`af2d3db`, tylko testy, wykonana w Etapie 5) – razem 47 commitów „Etap 4” w `git log`. Golden identyczny w każdym obszarze. 49 punktów `not_done` opisanych z powodem (§7). |
| 5 | Kontrole końcowe (§8), poprawki testów (`af2d3db` – skrót OpenAPI po podbiciu wersji; `6c6409e`, `8b88291`, `372a72c` – testy w rozpakowanych paczkach; wszystkie tylko `tests/`), poprawka CLI `15ae875` (`.env` także w podpoleceniach `sh`, `mm`, `montecarlo` i `families`; §2.9), instrukcje PDF 1.46.1 (`1cb994e`), 4 paczki wydania 1.46.1 (komplet końcowy z commitu z tym raportem – kod programu jak w `15ae875`; wcześniejsze komplety z `15ae875`, commit `309c5a7`, i z `372a72c`, commit `f13e278`, zastąpione; §8, Uzupełnienie 9), dokumentacja, ten raport, CHANGELOG 1.46.1. |

**Fala 2 według statusu i klasy (final_safety)**

| Status | S1 | S2 | S0 | bez klasy | razem |
|---|---|---|---|---|---|
| NAPRAWIONY | 262 | 143 | 14 (tylko wariant bezpieczny) | 5 (P001–P004, QFENCE) | **424** |
| JUŻ_NAPRAWIONY | 5 | 12 | 2 | – | **19** |
| DUPLIKAT | 3 | 6 | – | – | **9** |
| NIE_NAPRAWIONY | 2 | 19 | 6 | – | **27** |
| razem | 272 | 180 | 22 | 5 | **479** |

Co stało się z 516 pozycjami OPEN z triażu:
- 474 przeszły przez falę 2 (wśród nich D13 = I0152);
- 19 to pozostałe decyzje ETAP2 obsłużone w fali 1;
- 23 pozycje S0 zostały tylko zaraportowane (§4.1).

Fala 2 zostawiła 27 pozycji NIE_NAPRAWIONYCH:
- 25 z dopiskiem S0 (§4.3);
- 2 bez niego (§5).

**LIVE.** Stan bezpieczeństwa LIVE jest taki sam jak na początku przebudowy (`ETAP0_STAN_WYJSCIOWY.md` §3):
- Execution Lock nie istnieje od 1.24. Odczyt zwraca `WITHDRAWN`, ustawienie odpowiada 410 `EXECUTION_LOCK_WITHDRAWN`.
- `execution.start_mode = AUTO_LIVE` nadal nie jest stosowany, bo warunek w `runtime.py` jest martwy. D1 wdrożono tylko opisowo: status
  pokazuje `start_mode_effective = NOT_APPLIED`.
- Bot startuje w ostatnio zapisanym trybie. Blokadą LIVE jest więc tryb wybrany przez użytkownika.
- Żadna zmiana Etapów 1–5 nie zmieniła trybu wykonania (PAPER / SIGNALS / AUTO_DEMO / AUTO_LIVE), `start_mode` ani `live_autobind`.
  Fala 2b miała to jako warunek każdej pozycji.
- W ścieżce zleceń nie ma nowego zlecenia otwierającego. Po stronie wejść zmiany w tej ścieżce dokładają tylko odmowy przed wysłaniem
  (np. I0725, I0782, I0783). Inne wejścia niż dziś mogą się pojawić tylko pośrednio:
  - przez efekt drugiego rzędu ścieżki A (§2.1, §3): selektor może wybrać inny ważny setup, który przechodzi dzisiejsze bramki. Jedna
    z nich, weto AI w domyślnej polityce VETO, ma znany błąd z bazy przy przełączeniu wyboru (§3, §5);
  - po retreningu nowego modelu, który może zmienić zbiór wstrzymań w obie strony (§2.3, §2.4), i jego aktywacji: jawnej (Quant,
    rodziny, TrainHub), po promocji (legacy ML: reguły promocji rejestru ML, także w runnerze – zadanie `ml`, `t_ml`) albo wykonanej
    przez runner treningu (`training run` z profilem PELNY_TRENING, domyślnym; `training/runner.py`):
    - krok aktywacji (`t_activate`, wykonywany w każdym runie, także z `--tasks`): zwalidowane prognozy złota i scalp A oraz lab
      według reguły z §2.0 pkt 4;
    - master models (`t_master_models`): run przesuwa wskaźnik SHADOW (`shadow_promoted` z raportu `mm train`), w tym na artefakt
      Event GRU, który Quant liczy i dokłada do wejść MetaModelu (`quant/adapters.py`, `EventGRU`, `extended`) i do rekordu rodziny
      SEQ_GRU_EVENT;
    - modele SH (`t_sh_models`): promowany `sh_tp_model`; jego P(TP2 przed SL) poniżej progu daje w SH NO_TRADE (`sh/setup.py`);
    - kalibrator Monte Carlo (`t_monte_carlo`) – bez wpływu na decyzje, bo rekord Monte Carlo zostaje DISABLED (D11, §2.3).

    Master models, modele SH i Monte Carlo biegną w runie bez `--tasks`, czyli np. z `22_TRENUJ_WSZYSTKIE_MODELE.bat`. Polecenia
    z §2.0 podają `--tasks` bez tych zadań, więc ich nie uruchamiają (`training/tasks.py`, `ALWAYS`: niezależnie od wyboru biegną
    tylko `export`, `quality`, `activate` i `bot`);
  - przy skonfigurowanym agencie (klucz Anthropic): agent dostaje inne wejście:
    - strefy S/R `sr_zones` (I0757, §2.1);
    - poziomy IQ w `indicator_context` (I0180, I0728) i pole `confirmed_at` (I0729) (§2.5);
    - widok narzędzi z chwili oceny, z najnowszym skanem w osobnym bloku `after_as_of` na początku odpowiedzi
      (`get_walls_and_patterns`, `get_structure_intelligence`; I0756 – S0 w wariancie bezpiecznym, §4.4). Dotąd główną treścią
      `get_walls_and_patterns` był najnowszy skan;
    - stan migawki PMW-IND-1 (np. STALE) zamiast READY w `get_pmw_indicators` i `get_dxy_relation` (I0186, S1; `agent/tools.py`,
      `_fresh_mark`);
    - `poc_migration_bins` w profilu sesji PMW-IND (`get_pmw_indicators`, `profile.values`) = null zamiast 0 w pierwszych < 4
      świecach sesji, czyli przy mniej niż 4 punktach ścieżki POC (I0837, S2, §2.4; mapa stref SEM-2 na żywo, `zones/dsvie.py`,
      `indicators/profile.py`).

    Te pozycje nie zmieniają reguł bramki AI, ale w polityce VETO jego oceny (DISAGREE), a więc weta wejść ścieżki A, mogą się zmienić
    w obie strony.
- Przy istniejących pozycjach są nowe wysyłki zamykające i modyfikujące (§2.7):
  - ponawiane wyjście czasowe (I0779);
  - dosyłanie akcji zarządzania, których terminal nie dostał (I0739);
  - ponawiane zamknięcie nogi hedge po odrzuceniu (I0740);
  - ponawiana redukcja hedge do limitu CAP pakietu po odrzuceniu, z odstępem 5 s, najwyżej 5 prób (I0814);
  - ponowne żądanie reszty częściowo wykonanej nogi TP pod nowym id, gdy terminal anulował resztę (FOK/IOC) (I0815);
  - zarządzanie wszystkimi planami SH działa dalej po wyniku OK bez wolumenu; dotąd KeyError co tick zatrzymywał zarządzanie
    wszystkimi planami (I0812);
  - zarządzanie pozycją SH otwartą mimo wyniku UNKNOWN (I0745).

  Bot może więc zamknąć albo zmodyfikować realną pozycję tam, gdzie dotąd utykał.
- Zmiana I0715 zaostrza: po czystym zatrzymaniu przez użytkownika aplikacja Windows nie uruchamia już silnika ponownie w zapisanym
  trybie.

**Golden.** Golden replay jest identyczny z bazą poza jedną opisaną zmianą ścieżki A (§3):
- fala 2, grupa `strategies_analysis`: I0750 i I0752 (tracker). I0749 w wersji końcowej nie zmienia replayu (§3, decision_impact
  I0749 i I0750);
- Etap 4 w każdym obszarze: identyczny względem stanu po falach napraw (`final_wave_cf5d941`);
- Etap 5: replay po fazie 1 (`280b6f1`), po fazie 2 (`082575f`) i na HEAD `15ae875` (kod programu w końcowych paczkach jest ten sam, §8 Uzupełnienie 9),
  identyczny (§8).

## 2. Zmiany zachowania (S2) – co bot robi inaczej

### 2.0 Kroki operacyjne po aktualizacji (najpierw)

Polecenia niżej są dla XAUUSD. Instrument podaje się w dwóch formach:
- `--instrument XAUUSD|BTC` – `quant`, `trainhub` i `families` (poza `families import-corpus`); bez niego `quant train / list /
  activate / rollback / mode`, `trainhub` i `families` kończą się kodem 2. Przy `quant mode` instrument nie rozdziela trybów: tryb
  Quant jest jeden dla obu instrumentów (pkt 1);
- `--asset XAUUSD|BTC` (domyślnie XAUUSD) – `indicator-context`, `structure-intelligence`, `ml-scalp` i `neural-scalp`
  (`extind/cli.py`, `lab/structure_cli.py`, `ml/scalp_cli.py`, `lab/nss_cli.py`); `--instrument` jest tam błędem argparse (kod 2).

`training run` trenuje domyślnie oba instrumenty (`--instruments XAUUSD,BTC`, `training/cli.py`). Ręczną aktywację i wybór po
runnerze z pkt 2–4 (`indicator-context activate`, `structure-intelligence select`, `ml-scalp select`, `neural-scalp select`) trzeba
więc powtórzyć dla BTC z `--asset BTC`. `trainhub` i `families` nie są zadaniami runnera: trening i aktywację powtarza się dla BTC
z `--instrument BTC`.

1. **Quant w ASSIST: QFENCE, D21, FEAT-3/FEAT-4.** Dotyczy tylko instalacji, w których Quant jawnie przełączono na ASSIST. Domyślny
   tryb to `SHADOW`.
   - **Skutek po aktualizacji.** Aktywny zwalidowany MetaModel wytrenowany przed poprawkami producentów, czyli bez
     `producer_semantics = PMW-QUANT-PRODUCERS-2` w manifeście, wstrzymuje każde nowe wejście SH i ACTIVE (`MODEL_QUANT_HOLD`, powód
     `QUANT_REVALIDATION_REQUIRED`). Przy `quant:metamodel` w `decision.required_models` kod jest ten sam
     (`MODEL_QUANT_HOLD:quant:metamodel`), a wpływ to BLOCK zamiast HOLD (gałąź REQUIRED w `decision/coordinator.py`).
     Każdy MetaModel sprzed tej wersji spełnia ten warunek. Bot w ASSIST nie otwiera więc nowych pozycji SH ani ACTIVE do retreningu,
     aktywacji nowego modelu i zdjęcia starych kluczy z `active` (rollback; „Wyjście z QFENCE” niżej).
     W SHADOW model działa jak dotąd.
   - **Stan.** CLI i API mają różne ścieżki pól:
     - `python -m masterquo quant status --instrument XAUUSD`: `revalidation_required.<instrument>` (QFENCE),
       `retrain_required.<instrument>` (D21) i `training_evidence`; listy `revalidation_required` i `retrain_required` pokazuje też
       `quant list --instrument XAUUSD`;
     - `GET /api/v1/quant/status`: `metamodel.revalidation_required` (QFENCE; `revalidation_required` na najwyższym poziomie to tylko
       znacznik prawda/fałsz), `metamodel.retrain_required` (D21) i `training_evidence`.
   - **Nowy model.** Trenuje się tylko na wierszach bieżącej wersji cech `PMW-QUANT-FEAT-4` (`features.CURRENT`). Każda grupa zadania
     potrzebuje co najmniej DEV 300 + CAL 100 + TEST 100 dojrzałych, oznaczonych wierszy (brak: `training_evidence.groups[].missing`).
     Do tego czasu `quant train` odpowiada `INSUFFICIENT_EVIDENCE`, co według kodu trwa zwykle tygodnie.
   - **Decyzja właściciela na ten czas:**
     - zostawić ASSIST, czyli wstrzymanie wszystkich nowych wejść SH/ACTIVE;
     - albo przejść na SHADOW: `python -m masterquo quant mode SHADOW --instrument XAUUSD`. To zdejmuje wstrzymania Quant na obu
       instrumentach (niżej).
   - **Tryb Quant jest jeden dla obu instrumentów.** `quant mode` zapisuje OFF / SHADOW / ASSIST w jednym pliku
     `<dane>/quant/settings.json`, bez klucza instrumentu (`quant/service.py`: `qdir`, `set_mode`). `--instrument` przy
     `quant mode ASSIST` wskazuje tylko instrument, którego aktywny zwalidowany MetaModel jest sprawdzany przed zapisem i dla którego
     wypisywane jest ostrzeżenie QFENCE; zapisane przy tym pole `assist.models` pokazuje tylko status. `assist_active()` i
     `fence_entry()` liczą na aktywnym instrumencie bota (`rt.sh.instrument()`, czyli `assets.active` z konfiguracji). Skutki:
     - `quant mode SHADOW --instrument XAUUSD` przełącza na SHADOW także BTC. Nie da się trzymać BTC w ASSIST, a XAUUSD w SHADOW;
     - `quant mode ASSIST --instrument XAUUSD --confirm` włącza ASSIST także dla BTC. Gdy bot działa na BTC, a tam aktywny jest
       zwalidowany MetaModel sprzed tej wersji, działa QFENCE (zaostrzenie). Bez zwalidowanego modelu BTC ASSIST nic tam nie robi
       (`assist_active()` daje fałsz).

     Modele i wskaźnik `active` są natomiast osobne dla każdego instrumentu (`<dane>/quant/models/<INSTRUMENT>/`,
     `quant/metamodel.py`, `root`, `pointer`).
   - **Najpierw, zaraz po aktualizacji i przed `quant train`: retreningi producentów zasilających Quant** (polecenia: pkt 4). Wyniki
     producentów są kolumnami MetaModelu: `quant/features.py` buduje `fc:<id>:<zadanie>:<TF>:edge` z każdego rekordu READY typu
     CLASS_PROBABILITIES oraz `:score` / `:score_x_side` z typu SCORE. Dotyczy to:
     - TrainHub – każdej używanej paczki TH_* (I0050: nowe etykiety; TH_BASELINE nie jest cechą Quant, I0642), w tym TH_RF (I0667).
       Samo `trainhub train` trenuje TH_BASELINE, TH_LOGREG i TH_HGB. TH_RF trenuje się tylko z `--models TH_RF` albo z profilem,
       który go obejmuje: `--profile research` / `--profile full` (obejmuje go też `--profile smoke`, ale to test techniczny: 1 punkt
       siatki, 2 foldy). W profilu TH_RF jest pomijany, gdy wcześniejsze modele wyczerpią budżet czasu, więc pewniejsze jest
       `--models …,TH_RF` (pkt 4). `trainhub train` nigdy nie aktywuje, więc potem ręcznie `trainhub activate`;
     - scalp A (I0045, I0738) – `training run --tasks scalp_A` sam aktywuje run zwalidowany;
     - lab (I0855) – `training run --tasks lab` aktywuje nowy model lab tylko według reguły runnera: zwalidowany (rola `shadow`)
       zawsze, niezwalidowany (`research`) tylko wtedy, gdy aktywny model rodziny nie jest zwalidowany; inaczej zostaje dotychczasowy
       (pkt 4, „Lab”).

     Wiersze FEAT-4 zapisane przed aktywacją nowych paczek mają w kolumnach `fc:*` wyniki starych paczek i trafią do treningu. Ledger
     zapisuje wiersz przy każdym trybie innym niż OFF (`quant/service.py`), a `quant train` (`train_from_ledger`) wybiera wiersze tylko
     po grupie zadania, wersji cech i rodzaju danych, nie po czasie aktywacji producenta. Retreningi uruchomione dopiero po
     `quant train` zmieniłyby na żywo wejście świeżo wytrenowanego MetaModelu (runner aktywuje scalp A i lab według swoich reguł,
     pkt 4).
   - **Wyjście z QFENCE** (szczegóły: `docs/quant/ROLLBACK.md`). Po aktywacji nowych paczek producentów odczekać, aż w
     `training_evidence.groups[].missing` (`quant status`) będzie 0, potem:
     1. `python -m masterquo quant train --instrument XAUUSD`;
     2. `python -m masterquo quant list --instrument XAUUSD` – wybrać nową wersję ze statusem `VALIDATED_SHADOW` (pola `versions[]`:
        `task_hash` = klucz grupy `G…`, `version`, `status`). `quant train` zapisuje też wersje `VALIDATION_FAILED`;
     3. `python -m masterquo quant activate --instrument XAUUSD --task <G…> --version <V>` – najpierw aktywacja nowego modelu. Wersję
        z innym statusem niż `VALIDATED_SHADOW` `activate` odrzuca (`[ODMOWA] NOT_VALIDATED:<status>`, kod 3; `quant/metamodel.py`,
        `activate`; `quant/cli.py`);
     4. tylko po udanym kroku 3: dla każdego wpisu z `revalidation_required` (pole `task_hash`):
        `python -m masterquo quant rollback --instrument XAUUSD --task <task_hash>`, powtarzać, aż klucz zniknie z `active`. Nowy model
        jest zapisany pod kluczem grupy `G…` i starych kluczy nie zastępuje; wstrzymanie trwa, dopóki choć jeden stary klucz jest w
        `active` (`fence_entry`). Rollback bez aktywnego nowego zwalidowanego modelu zdejmuje ostatnie zwalidowane klucze: tryb zostaje
        zapisany jako ASSIST, ale `assist_active()` daje fałsz (`quant/service.py`), więc koordynator nie dostaje żadnego wpisu Quant –
        znikają wszystkie wstrzymania Quant, nie tylko QFENCE (jak SHADOW). Przy `quant:metamodel` w `decision.required_models` brak
        wpisu daje MISSING, czyli BLOCK każdego nowego wejścia;
     5. przy powrocie z SHADOW: `python -m masterquo quant mode ASSIST --instrument XAUUSD --confirm`. To włącza ASSIST dla obu
        instrumentów („Tryb Quant jest jeden” wyżej).

     Kroki 1–4 (`train`, `list`, `activate`, `rollback`) dla BTC tak samo z `--instrument BTC`. Krok 5 i `quant mode SHADOW` nie mają
     wersji dla jednego instrumentu. Ten sam retrening usuwa ostrzeżenie D21 („wymaga retreningu/rewalidacji”).
2. **Kontekst wskaźników `indicator_context` (schemat `SCALP_INDICATOR_CONTEXT_V2`; I0163, I0164, I0168, I0180, I0784).** Stare artefakty
   abstynują (`ABSTAIN`), co jest obserwacją SHADOW, nigdy bramką.
   - Retrening: `python -m masterquo indicator-context train --asset XAUUSD` albo
     `python -m masterquo training run --tasks indicator_context`. Runner tylko trenuje (integracja zadania: ZAPISANY_DO_BADAN), a jego
     krok aktywacji pomija kontekst wskaźników.
   - Aktywacja zawsze ręczna, po każdej z tych dróg:
     `python -m masterquo indicator-context activate --asset XAUUSD --run <RUN> --variant <V>`. Bez niej aktywny zostaje artefakt V1,
     który dalej abstynuje (`FEATURE_SCHEMA_MISMATCH`).
   - Cykle replayu scalp zapisane przed I0163 nie mają pól `range_atr_m5` / `ref_close_bid`. Są liczone starą ścieżką i raport treningu
     pokazuje je jako `legacy_atr_rows` / `legacy_price_rows`.
3. **Structure Intelligence – SpikingBrain (I0787).** Nowy profil enkodera zdarzeń (`MQ-SPIKE-ENC-1.1.0`). Stare artefakty są
   INCOMPATIBLE (model SHADOW): prognoza SI abstynuje z `ARTIFACT_REJECTED`.
   - Retrening: `python -m masterquo training run --tasks structure_intelligence` (runner uruchamia
     `structure-intelligence pipeline`, który trenuje m.in. SpikingBrain BAR_EVENT_V1 i QUOTE_EVENT_V1, bez aktywacji) albo opcja 16
     w `26_STRUCTURE_INTELLIGENCE.bat` (`structure-intelligence train … --families MQ_SPIKE_BRAIN_FINANCE_V1 --encoder BAR_EVENT_V1`;
     opcja 17 – QUOTE_EVENT_V1).
   - Potem ręczny wybór nowego kandydata jako SHADOW. Ani runner, ani menu `.bat` tego nie robią:
     `python -m masterquo structure-intelligence select --asset XAUUSD --candidate-id <ID>` albo
     `POST /api/v1/structure-intelligence/models/select`. `candidate_id` podaje wynik treningu (`candidates`) oraz
     `python -m masterquo structure-intelligence report --asset XAUUSD --run <RUN>` (po samej opcji 16 wystarczy `--latest`).
   - Do prognozy na żywo nadaje się kandydat BAR_EVENT_V1. Kandydat QUOTE_EVENT_V1 jest odrzucany przy wczytaniu (brak żywego
     strumienia ticków). Bez wyboru wskaźnik SHADOW zostaje na starym kandydacie i SI dalej abstynuje.
4. **Zalecane retreningi.** Nowa semantyka działa tylko w nowych modelach, a stare działają dalej z wejściem jak dotąd:
   - **Legacy ML** (`python -m masterquo training run --tasks ml`), z powodu kilku zmian:
     - cechy stref `MQ-FEAT-1.3.0` (I0837–I0843, I0865); champion `MQ-FEAT-1.2.0` dostaje wejście bez zmian;
     - koszt etykiet `MQ-COST-1.2.0`: realny poślizg w backfillu offline (I0048; polityka etykiet `MQ-LABEL-1.1.0` bez zmian);
     - zbiór runu bez duplikatów (I0061);
     - walidacja `MQ-VALIDATION-1.1.0` (I0731);
     - prowizja z historii nigdy niższa niż dotąd (I0735).
   - **TrainHub** – etykiety z poślizgiem na obu wypełnieniach (I0050, wszystkie modele TH), TH_RF z `class_weight=None` (I0667).
     - Samo `python -m masterquo trainhub train --instrument XAUUSD` trenuje tylko modele domyślne TH_BASELINE, TH_LOGREG i TH_HGB
       (`trainhub/pipeline.py`, `DEFAULTS["models"]`), więc nie daje nowej paczki TH_RF.
     - TH_RF: `python -m masterquo trainhub train --instrument XAUUSD --models TH_RF` (lista po przecinku, np.
       `--models TH_LOGREG,TH_HGB,TH_RF`) albo `--profile research` / `--profile full`. Oba profile obejmują TH_RF i pozostałe modele
       tabelaryczne, z budżetem czasu 1 h / 6 h. `--profile smoke` też obejmuje TH_RF, ale to test techniczny (1 punkt siatki,
       2 foldy, budżet 600 s; `trainhub/pipeline.py`, `PROFILES`).
     - Budżet profilu jest sprawdzany przed każdym kolejnym modelem (`stage_train`). W profilach research / full TH_RF trenuje się
       po TH_BASELINE, TH_LOGREG, TH_HGB i TH_XGB. Gdy one zużyją budżet, kolejne modele są pomijane (`pominięto TH_RF: budżet czasu
       profilu … wyczerpany`, `trainhub/cli.py`) i nowej paczki TH_RF nie ma. Pewniejsze jest więc `--models …,TH_RF` bez profilu –
       wtedy budżetu czasu nie ma (`DEFAULTS` nie ma `time_budget_s`).
     - `trainhub train` nigdy nie aktywuje. Klucz i wersję paczki podaje `python -m masterquo trainhub list --instrument XAUUSD`
       (`model_key` = `<model>_<base_tf>_H<horyzont>`, przy ustawieniach domyślnych `TH_RF_M5_H6`). Potem ręcznie, dla każdej używanej
       paczki: `python -m masterquo trainhub activate --instrument XAUUSD --model-key <KEY> --version <V>`.
     - Kolejność: `trainhub train` i `trainhub activate` każdej używanej paczki TH_* zaraz po aktualizacji, przed `quant train`
       (pkt 1). Kolumny `fc:trainhub:<TH_*>:*:edge` są cechami MetaModelu Quant, więc MetaModel wytrenowany przy starych paczkach
       dostałby po ich wymianie na żywo inny rozkład tych kolumn (I0050; przy TH_RF także I0667).
   - **Scalp ML / NSS / scalp A–C** – próbki bez znanej prowizji wykluczone (I0045), koszt przez `tick_value` (I0738), prowizja z eksportu
     w `17_TRENING_SCALP_ML.bat` (I0110). Polecenie: `python -m masterquo training run --tasks scalp_A,ml_scalp,neural_scalp`.
     - Runner sam aktywuje tylko scalp A (z nim B, gdy run zapisał model setupu) i tylko run zwalidowany (jakość ZWALIDOWANY_SHADOW
       albo CZESCIOWO_ZWALIDOWANY, profil PELNY_TRENING).
     - ML scalp i NSS runner trenuje z `--activate none`, a CLI nigdy nie wybiera nowego modelu sam. Do wyboru ręcznie:
       `python -m masterquo ml-scalp select --asset XAUUSD --side BUY|SELL --run <RUN> --role OBSERVE|SHADOW_GATE` oraz
       `python -m masterquo neural-scalp select --asset XAUUSD --run <RUN> --role OBSERVE|SHADOW_GATE`. Bez tego w użyciu zostają
       dotychczasowe modele.
     - Scalp A zasila Quant (`fc:scalp:A_direction:*:edge`), więc `--tasks scalp_A` zaraz po aktualizacji, przed `quant train` (pkt 1).
   - **Lab** – nowa wersja protokołu sekwencji bez zer w miejscu NaN (I0855): `python -m masterquo training run --tasks lab`.
     `raw_score` modeli lab jest wejściem Quant (`lab:<RODZINA>`), więc zaraz po aktualizacji, przed `quant train` (pkt 1).
     - Runner aktywuje nowy model lab według reguły z `training/runner.py` (`t_activate`), o ile run w ogóle aktywuje
       (`plan["activate"]`: profil z aktywacją, dane niesyntetyczne): zwalidowany (rola `shadow`) zawsze, a niezwalidowany (rola
       `research`) tylko wtedy, gdy aktywny model tej rodziny nie jest zwalidowany. Inaczej zostaje dotychczasowy model (wynik kroku
       aktywacji runu: „bez zmian: lab <RODZINA>: zostaje zwalidowany …”).
     - W takiej rodzinie dalej działa model starego protokołu: kolumna Quant `lab:<RODZINA>` się nie zmienia, a I0855 w tej rodzinie
       nie zaczyna działać.
   - **NLP_SENTIMENT** – `data_kind` z pochodzenia korpusu (I0470). Kolejność: kroki 1–5 niżej – najpierw korpus (przeniesienie
     i `families import-corpus`), potem `families train` i `families activate`. `data_kind` wynika z korpusu wczytanego w chwili
     `families train` (`modelhub/families/run.py`, `load_data`), więc trening sprzed kroków 1–2 trzeba powtórzyć.
     - **Folder danych.** Od 1.46.1 CLI `families` wczytuje `<root>/.env` jak bot (poprawka `15ae875`, §2.9). Przy
       `MASTERQUO_DATA_DIR` ustawionym tylko w `.env` polecenia `families` z tego punktu (i `35_RODZINY_MODELI.bat`) pracują więc w
       folderze danych bota, a `<dane>` niżej to ten folder. W 1.46.0 CLI `families` brał wtedy domyślny folder danych.
     - **Roli ASSIST ta rodzina nie dostaje w żadnym przypadku.** NLP_SENTIMENT ma typ wyniku NLP_SENTIMENT i odbiorcę tylko na panelu
       (`RECEIVERS = ("PANEL:news_sentiment",)`, `modelhub/families/nlp.py`), więc nie ma odbiorcy roli ASSIST
       (`ASSIST_EFFECT` zna tylko CLASS_PROBABILITIES i VOLATILITY, `assist_effect` daje `NONE`; `modelhub/families/service.py`).
       `families use … --use ASSIST` zawsze odmawia (I0395, `set_use`; CLI: kod 3): artefaktowi, który nie przechodzi bramki
       `ASSIST_GATE` (APPROVED, dane REAL), z jej powodem, a takiemu, który ją przechodzi – `ASSIST_NO_RECEIVER` („rola bez skutku nie
       jest nadawana; użyj SHADOW”). Rola ASSIST zapisana wcześniej nie jest obniżana, ale nie ma skutku. NLP nie jest też cechą
       Quant (`quant/features.py`, `prediction_features`: kolumny powstają tylko z typów CLASS_PROBABILITIES, REGRESSION, SCORE,
       FILTER_STATE i STATE).
     - Retrening (`families train` → `families activate`) poprawia tylko oznaczenie `data_kind` artefaktu. Wiersze zaimportowane przed
       1.46.1 (także w 1.46.0) nie mają znacznika pochodzenia i liczą się jako UNKNOWN_SOURCE, a pochodzenie korpusu jest REAL tylko
       wtedy, gdy REAL są wszystkie wiersze. Retrening na dotychczasowym korpusie daje więc artefakt UNKNOWN_SOURCE (SYNTHETIC_TEST, gdy
       korpus ma wiersz syntetyczny).
     - `import-corpus` tylko dopisuje i pomija teksty, które już są w korpusie (skrót tekstu), więc ponowny import nie zmienia
       oznaczenia starych wierszy. CLI nie ma polecenia do zmiany oznaczenia ani do wyczyszczenia korpusu
       (`modelhub/families/cli.py`: list, train, train-all, activate, use, rollback, import-corpus).
     - Żeby artefakt był REAL (rola się przy tym nie zmienia na ASSIST):
       1. przy istniejącym korpusie przenieść (nie usuwać) plik `<dane>/model_families/_corpus/nlp_corpus.jsonl` w inne miejsce
          (przy ustawionym `PMW_FAMILIES_DIR`: `$PMW_FAMILIES_DIR/_corpus/nlp_corpus.jsonl`; `modelhub/families/nlp.py`,
          `corpus_path`); korpus służy tylko do treningu, a prognoza na żywo czyta nagłówki z `news/`;
       2. `python -m masterquo families import-corpus --file <plik> --data-kind REAL_USER_DATA`;
       3. `python -m masterquo families train --instrument XAUUSD --family NLP_SENTIMENT`;
       4. tylko gdy zapisana rola to ASSIST (bez skutku):
          `python -m masterquo families use --instrument XAUUSD --family NLP_SENTIMENT --use SHADOW`. Przy roli ASSIST `activate`
          odmawia artefaktowi, który nie przechodzi bramki (`ASSIST_GATE`). Powrotu do ASSIST potem nie ma (`ASSIST_NO_RECEIVER`), ale
          ta rola i tak nic nie robiła;
       5. `python -m masterquo families activate --instrument XAUUSD --family NLP_SENTIMENT --run <R>` (nowy artefakt zaczyna w roli
          SHADOW, gdy rola była OFF; `activate` nie nadaje roli ASSIST).
   - **MetaModel Quant** (krok 1) obejmuje też nowe kolumny badawcze `rm:*` (I0803–I0806, I0858), klucz treningu per grupa META-2
     (I0528) i brak kolumny `fc:trainhub:TH_BASELINE` (I0642). Trenować go dopiero po aktywacji nowych paczek producentów zasilających
     Quant – TrainHub, scalp A, lab (pkt 1). Retrening nie zmienia cechy `fc:mm:gpr_logret`: Quant czyta dalej prognozę GPR strojoną
     na każdej świecy, a procedura I0357 (strojenie co 24 świece) działa tylko jako tor SHADOW z `used_by_quant=false` (§4.5).

### 2.1 Ścieżka A (S01–S12), selektor i tracker

- **I0749, I0750, I0751, I0752, I0868** – setup, który nie powinien być już wykonywalny, przestaje być wykonywalny:
  - I0749: w czasie konfliktu LONG/SHORT w horyzoncie wybranego setupu decyzja ma `PERMISSION FAIL`
    (`SELECTION_SUSPENDED_CONFLICT_*`) i bot nie składa zlecenia (AUTO ani `/execute`);
  - I0750: reaktywowany setup CONFIRMED nie dostaje dłuższego okna;
  - I0752: zamknięcie poza poziomem obowiązującym w chwili zdarzenia unieważnia setup także wtedy, gdy skan przesuwa poziom;
  - I0751: setup ENTERED nie wraca do ACTIVE po wyścigu skanu;
  - I0868: identyczny snapshot walls po restarcie nie tworzy nowej tożsamości S12.

  **Zaostrza** dla danego setupu. Efekt drugiego rzędu I0750/I0752: wybór albo CONFLICT zwalnia się wcześniej, więc selektor może
  wybrać i, po dzisiejszych bramkach, wykonać inny ważny setup. To jedyna zmiana golden (§3).

  Znany błąd z bazy w jednej z tych bramek (decision_impact I0752, w tej wersji niezmieniony): w polityce VETO (domyślnej:
  `agent.gate_policy = VETO`, `agent.required_for_entry = True`) setup potwierdzony ponad `agent.ai_wait_seconds` (domyślnie 60 s)
  temu, bez oceny agenta (`AI_ASSESSMENT_MISSING` / `AI_ASSESSMENT_RUNNING`), dostaje w pierwszej decyzji po przełączeniu wyboru
  bramkę AI `NOT_REQUIRED` (`AI_NO_VETO_*`), zanim agent go oceni (`agent/service.py`, `gate_for`). Dotyczy każdego przełączenia wyboru,
  także wyborów zwolnionych przez I0750/I0752. Do decyzji właściciela (§5).
- **I0852** – S11/S12 bez zapisanego przełącznika handlu nie zaczynają handlować po zmianie samego „scan”. **Zaostrza**. S01–S10 bez
  zmian.
- **I0757** – klastry stref S/R w `structure()['sr']` mają szerokość ograniczoną tolerancją (MQ-SR-1.1.0). Zmienia się wejście agenta
  LLM (`sr_zones` w narzędziu `get_walls_and_patterns`, `agent/tools.py`, `_walls_body`) i wykres, a mapa stref, cechy i strategie
  zostają bez zmian (decision_impact: „S1/S2 informacyjny”).
  - I0757 nie zmienia reguł bramek, ale ocena agenta jest bramką wejścia ścieżki A (węzeł AI decyzji, `engine/service.py`,
    `engine/decision.py`). Przy domyślnym `agent.gate_policy = VETO` i `agent.required_for_entry = True` jego DISAGREE blokuje wejście
    (`agent/service.py`, `gate_for`), a przy REQUIRED przechodzi tylko zgodna ocena.
  - Przy skonfigurowanym agencie inne wejście może więc zmienić jego oceny, a przez nie weta, w obie strony. Bez klucza Anthropic
    (UNAVAILABLE → `AI_NO_VETO_*` przy VETO) nic się nie zmienia.

### 2.2 SH (ścieżka B), pakiet 20 wariantów, koszyki

- **Bramki wejścia SH (I0557, I0747, I0746, I0825, I0826, I0408, I0824).** Nowe wejścia SH są wstrzymane:
  - I0557 (PAPER / AUTO_DEMO / AUTO_LIVE): w oknie wydarzenia makro HIGH (`MACRO_EVENT_WINDOW`, przy domyślnym
    `risk.macro_block_high_impact=True`; przy `macro_calendar_required=True` także bez kalendarza);
  - I0747 (tylko AUTO_DEMO / AUTO_LIVE; w PAPER bot nie czyta pozycji obcych, więc bez zmian): gdy MT5 nie zwróci listy pozycji
    na symbolu (WAIT);
  - I0746: po dziennej stracie liczonej od doby brokera w bieżącym trybie i rachunku;
  - I0825: przez pełne 30 min okna duplikatów.

  Pozostałe zmiany:
  - I0826: legacy `hedge_step` nie otwiera nogi przy STOP albo braku licencji;
  - I0408: HG09 z `VOL_GARCH` wymaga artefaktu REAL/APPROVED i roli innej niż OFF;
  - I0824: błąd modelu TP daje WAIT zamiast przerwania cyklu.

  **Zaostrza.**
- **Pakiet 20 wariantów (I0743, I0819, I0820, I0821, I0822; I0744 – S0, wariant zaostrzający):**
  - I0743: nadpisanie parametrów hedge HG działa na żywo tylko w stronę ostrzejszą, jak w replayu; przy domyślnej konfiguracji pakietu
    nic się nie zmienia;
  - I0819: READY wyłączonego wariantu albo usuniętego TF znika;
  - I0820: brak ATR M5 daje `NO_TRADE HEDGE_BUFFER_UNAVAILABLE`;
  - I0821: READY sprzed zmiany konfiguracji przechodzi w `INVALIDATED CONFIG_CHANGED`;
  - I0822: HG01 bez EMA20 nie aktywuje hedge;
  - I0744: w poniedziałek TP2 za maksimum piątku daje `NO_TRADE TARGET_UNREACHABLE`.

  **Zaostrza.**
- **I0862** – `net_rr` planu koszyka FX jest pokazywany netto, a `rank_rr` i wybór w koordynatorze są bez zmian. **Neutralne**
  (prezentacja).
- **Koszyki FX → SH (I0769, I0762, I0763):**
  - I0769: w jednym cyklu najwyżej `max_pending_intents` planów;
  - I0762: planery FX_HEDGE nie biorą pozycji z innego symbolu;
  - I0763: planery respektują `max_layers=1`.

  **Zaostrza** (mniej planów i propozycji; `hedge_plans` nie mają konsumenta wykonawczego).
- **Koszyki CRYPTO (MANUAL_ONLY, bez zleceń MT5; I0764, I0850, I0765, I0767, I0768):**
  - **zaostrza**: I0764 (NO_HEDGE zamiast planu z pustą ilością), I0850 (przecięcia VWAP w CP_SCALP_03 liczone w 10 świecach);
  - **może luzować wyłącznie sygnały i tickety ręczne CRYPTO**: I0765 (ΔOI liczone względem zamknięcia świecy), I0767 (pełne serie
    zamiast ogona 300/400 świec z cache; razem z I0768 do 600 świec), I0768 (CP_SMC_09 dostępna też w oknie 20–24 UTC).

  Ścieżka FOREX jest bit w bit bez zmian.

### 2.3 Quant (QFENCE, FEAT-3/FEAT-4, producenci cech)

- **QFENCE** – w aktywnym ASSIST MetaModel wytrenowany przed poprawkami producentów wstrzymuje każde nowe wejście SH i ACTIVE. REQUIRED
  `quant:metamodel` z oceną HOLD blokuje (wcześniej PASS). **Zaostrza**; SHADOW i OFF bez zmian. Kroki: §2.0 pkt 1.
- **Koordynator (I0771, I0772)**, tylko przy skonfigurowanych modelach REQUIRED. **Zaostrza**:
  - I0771: REQUIRED `quant:metamodel` respektuje `quant_hold`;
  - I0772: kandydat SH niezapisywalny w kontrakcie nie wchodzi, a rekord z NaN jest oceniany zamiast odrzucany.
- **Wersje cech (D4 = I0143, D8 = I0147, D9 = I0148, I0561, I0566, I0530):**
  - FEAT-3: D8 – Kalman `*_CANDIDATE` = 0; D9 – DXY STALE = maska; D4 – kandydat SH koordynatora z reżimem, HOLD = OR oceny z reżimem i
    bez niego;
  - FEAT-4 (I0561/I0566): reżim w słowniku źródła, `ctx:regime_sh=*` / `ctx:regime_active=*`;
  - wersje dotyczą nowych wierszy ledgera i nowych modeli. Artefakty FEAT-1 i FEAT-3 dostają wejście bit w bit;
  - I0530: w aktywnym ASSIST kandydat bez cechy obecnej w każdym wierszu treningu dostaje HOLD.

  D4 i I0530 **zaostrzają**. Pozostałe zmieniają decyzje dopiero po treningu i jawnej aktywacji nowego modelu, a wtedy zbiór HOLD może
  się zmienić w obie strony, bo to inny model.
- **Trening MetaModelu (I0528, I0797):**
  - I0528: nowy klucz treningu per grupa zadania (META-2, `G…`); artefakty META-1 zostają czytelne;
  - I0797: kontrole TTL / LATE_GENERATION liczone od czasu zamknięcia świecy, więc rekordy trainhub / Kronos / TSFM tracą `eligible` o
    świecę wcześniej.

  **Zaostrza**.
- **Producenci cech (D17 = I0156, D21 = I0160, D11 = I0150, I0183, I0227, I0366, I0476, I0558, I0595, I0620, I0795, I0796, I0800).**
  Rekordy przestają być READY, gdy dane nie są ważne:
  - DXY STALE;
  - model lab `fixture_only` (dostaje `data_kind` SYNTHETIC);
  - mapa DEGRADED / STALE;
  - Kalman bez danych;
  - scalp A innego instrumentu (także z cache);
  - Event GRU bez pointu albo z NaN;
  - `rule:news` bez wczytanego kalendarza; w oknie HIGH/EXTREME daje BLOCK przy `rule:news` w `decision.required_models`.

  W SHADOW zmieniają się oceny i ledger. W ASSIST ze starym artefaktem działa QFENCE. REQUIRED przechodzi z READY na nie READY, czyli
  **zaostrza**. D11: rekord Monte Carlo opisuje prawdziwy stan usługi, ale zostaje DISABLED (bez nowego wejścia).
- **TabICL i ATR kandydata (I0017, I0538)** – strategia jako one-hot w kontekście TabICL (`PMW-QUANT-TABICL-2`); `confidence` /
  `p_event_raw` (panel, DecisionRecord) są poza werdyktem, HOLD i rankingiem. I0017 (`451bf27`) dodał `features.atr_m5` do kandydatów
  oceny: scalp z `plan.range.atr_m5`, SH z `su.pack.features.atr_m5` (wspólna fabryka koordynatora i ledgera). Z tej wartości
  `quant/features.py` buduje `ctx:risk_atr` i `fcp:*:d_atr` / `band_atr`, więc kolumny ATR trafiają nie tylko do TabICL, ale też do cech
  Quant nowych wierszy ledgera kandydatów scalp (`SCALP_SHADOW`, FEAT-4) i do nowych MetaModeli po treningu. Plany SH nie ustawiają dziś
  `pack.features`, więc w wierszach SH tych kolumn dalej brakuje (§4.3, I0578). Stare MetaModele dostają wejście bit w bit (kolumn ATR
  nie ma w ich `feature_names`). **Neutralne** dla dzisiejszych decyzji; nowy MetaModel po treningu i jawnej aktywacji może z nich
  korzystać.
- **Wejścia badawcze (I0803, I0804, I0805, I0806, I0858)** – nowe kolumny `rm:*` z poprawną maską braków i świeżością. Istniejące
  artefakty dostają identyczne wejścia. Zmiana działa tylko w nowych modelach po retreningu. **Neutralne** do retreningu (reszta
  I0806 – optymalizator wag dalej na wierszach legacy – S0, §4.5).

### 2.4 Modele i trening

- **Rodziny modeli (D5 = I0144, D18 = I0157, I0216, I0396, I0417, I0470, I0395, I0192).** **Zaostrza**:
  - D5 (wariant zaostrzający): przy roli ASSIST aktywacja i rollback przyjmują tylko artefakt, który przechodzi bramkę ASSIST
    (APPROVED, dane REAL); rola nie jest obniżana, a ASSIST zapisany wcześniej na artefakcie bez bramki zostaje (pole
    `assist_gate_violation` w statusie rodziny);
  - D18: rekord niesie `data_kind`, więc rodzina na syntetyce nie zasila cech Quant na rachunku REAL, a jej wstrzymanie ASSIST zostaje;
  - I0216: zmieniony po aktywacji plik artefaktu daje INCOMPATIBLE bez wczytania pliku (SHADOW) albo BLOCK (REQUIRED). W roli ASSIST
    zmieniony plik jest dalej wczytywany i liczony jak w 1.45, a rekord dostaje tylko pole `integrity_violation` (S0, §4.5);
  - I0396: TS_ARIMA / TS_SARIMAX jako REQUIRED wymagają zgodnego kierunku (`MODEL_REQUIRED_NOT_CONFIRMING` / `_CONTRARY`). Przy
    roli ASSIST zapisanej przed 1.46.1 (I0395 jej nie obniża) świeża prognoza przeciwna daje teraz `MODEL_ASSIST_HOLD` na ścieżce
    ACTIVE; nieświeża albo bez czasu danych dalej nie ma wpływu. W SH bez zmian: rekordy rodzin w SH nie mają `data_time`
    (`decision/coordinator.py`, `evaluate_models`, `record_sh`);
  - I0417: jawne OFF dla MICROSTRUCTURE usuwa rekord;
  - I0470: artefakt NLP ma `data_kind` z pochodzenia korpusu (syntetyczny albo nieoznaczony nie przechodzi bramki ASSIST); roli
    ASSIST NLP i tak nie dostaje, bo nie ma jej odbiorcy (I0395, I0472; §2.0 pkt 4);
  - I0192: `p_*_10s` na panelu i w kontekście SH (OBSERVE) liczone ze spreadem książki, a brak `book_spread` daje BLOCKED_DATA dla
    REQUIRED;
  - I0395: `families use … --use ASSIST` odmawia (`ASSIST_NO_RECEIVER`) typom wyniku bez odbiorcy ASSIST (`assist_effect` = NONE:
    wszystko poza CLASS_PROBABILITIES i VOLATILITY), a rola zapisana wcześniej zostaje. Dla tych typów ASSIST w 1.46.0 nie wstrzymywał
    wejść, więc odmowa niczego nie zdejmuje – **neutralne**. Wyjątek po I0396: REGRESSION (TS_ARIMA / TS_SARIMAX) z zapisaną
    wcześniej rolą ASSIST daje na ścieżce ACTIVE `MODEL_ASSIST_HOLD` (wyżej) – zaostrzenie.
- **TrainHub (D10 = I0149, D12 = I0151, I0642, I0050, I0667):**
  - D10: inferencja na zamrożonym wyższym TF nie daje READY;
  - D12 i I0642: TH_BASELINE nie jest głosem grupy w evidence ani cechą Quant;
  - I0050 i I0667: nowe paczki TH mają inne etykiety (więcej FLAT) i inne prawdopodobieństwa, ale dopiero po treningu i **ręcznej**
    aktywacji.

  Przy REQUIRED **zaostrza**; poza tym zmienia obserwacje i, po aktywacji nowych paczek, wejście Quant `fc:trainhub:*` (MetaModel
  wytrenowany na kolumnach starych paczek dostaje inny rozkład tych kolumn, a w ASSIST zbiór HOLD może się zmienić w obie strony;
  kolejność retreningu: §2.0 pkt 1).
- **Legacy ML (D6 = I0145, D7 = I0146, I0048, I0061, I0731, I0788, I0789):**
  - D6: APPROX i syntetyka nigdy nie zostają championem, także w bocie;
  - D7: TEST_INSTALACJI nie aktywuje ML / Monte Carlo / master models;
  - I0789: kandydat, którego nie da się porównać z championem, nie zastępuje go;
  - I0048, I0061, I0731, I0788: przyszłe treningi mają poprawne etykiety, dane, bloki walidacji i strojenie DT.

  Bramka i bieżący champion bez zmian (`ml.mode` domyślnie SHADOW). D6, D7 i I0789 **zaostrzają**. I0731 i I0788 działają dopiero przy
  kolejnym treningu: I0731 daje inne bloki walidacji, a więc inne progi, kalibracje i wynik reguł promocji; przy I0788 treningi DT, które
  dziś padają (FAILED), dają kandydatów do promocji. Po treningu i promocji nowy champion może zmienić zbiór wstrzymań ML ASSIST w obie
  strony (domyślnie SHADOW). I0048 i I0061 dotyczą próbek APPROX, a takie modele nigdy nie zostają championem (D6).
- **Mapa stref i cechy legacy ML `MQ-FEAT-1.3.0` (I0837, I0838, I0839, I0840, I0841, I0842, I0843, I0865)** – strefy bez podglądu
  przyszłości: wiek i retesty od chwili poznania strefy, NaN zamiast 0/-1, świeżość według TF. Zmienia się mapa stref SHADOW/INFO
  (`confluence_score`, ocena SHADOW, API). Wejścia championów ≤ 1.2.0 są identyczne. Jedna wartość mapy trafia też do agenta:
  `poc_migration_bins` profilu sesji PMW-IND jest null zamiast 0 w pierwszych < 4 świecach sesji (I0837; `zones/dsvie.py`,
  `indicators/profile.py`, narzędzie `get_pmw_indicators` w `agent/tools.py`). **Neutralne** dla bramek deterministycznych (do
  retreningu legacy ML); wejście agenta – jak I0757 (§2.1): przy skonfigurowanym agencie i polityce VETO jego oceny, a więc weta,
  mogą się zmienić w obie strony (§1).
- **Lab, SI, MM (D23 = I0161, D14 = I0153, I0072, I0787, I0855, I0811, I0357):**
  - D23: Markov TEST_ONLY nie jest wczytywany do komórki SI;
  - I0072: model lab syntetyczny znika z migawki Quant na REAL, a jako REQUIRED blokuje;
  - I0787: SI SpikingBrain dostaje nowy profil enkodera, a stare artefakty są INCOMPATIBLE;
  - I0855: badania lab bez zer w miejscu NaN;
  - I0811 (pamięć IncRegime) i I0357 (GPR do Quant): wartości bit w bit; procedura GPR strojona co 24 świece działa tylko jako tor
    SHADOW (reszta I0357 – S0, §4.5);
  - D14: notowania SI zapisywane jedną transakcją.

  Modele SHADOW. **Zaostrza** przy REQUIRED, poza tym **neutralne** do retreningu; nowe modele lab (aktywowane przez runner według
  reguły z §2.0 pkt 4) dają inne `raw_score`, czyli inne wejście Quant `lab:<RODZINA>`, więc w ASSIST zbiór HOLD może się zmienić w obie
  strony (kolejność retreningu: §2.0 pkt 1).
- **I0066** – refaktor reguł dopuszczenia aktywacji prognoz i scalp bez zmiany zachowania. **Neutralne**.

### 2.5 Prognozy i scalp (SHADOW)

- **Kronos (I0193, I0785, I0786, I0853, I0854):**
  - I0193: po błędzie CUDA przejście na CPU z resetem cache RoPE; taka prognoza ma kod `GPU_FALLBACK_CPU` i korzysta z niej tylko
    ASSIST (może zamienić READY na WAIT). Sprawdzone testami na atrapie torch (`tests/test_arch146_w2_kronos.py`, `mock.patch.dict`
    z `_fake_torch()`); na prawdziwym GPU niezweryfikowane (w środowisku kontroli nie ma GPU);
  - I0785: brak albo uszkodzenie raportu walidacji przy `use=REQUIRED` daje WAIT;
  - I0786: binding zapisuje wybrane pasmo `k`, a dla tych samych plików decyzje są identyczne;
  - I0853, I0854: przy krótkiej historii prognozy powstają wcześniej, ale tylko dla ASSIST, co daje więcej WAIT.

  **Zaostrza**.
- **TSFM (I0200, I0834, I0835, I0836, I0844, I0845; I0864 – S0, wariant zaostrzający):**
  - I0200: po trwałym błędzie kontekstu CUDA worker restartuje się na CPU, a prognozy dostają `GPU_FALLBACK_CPU` (na ścieżce ACTIVE
    wiersz STALE bez wyniku dla każdej roli). Sprawdzone testami na stubie workera (`tests/test_arch146_w2_tsfm.py`); na prawdziwym GPU
    niezweryfikowane;
  - I0834, I0844: dotrenowany checkpoint Granite jako REQUIRED wstrzymuje wejścia poza instrumentem / TF / horyzontem treningu. Reszta
    obu pozycji (m.in. globalny checkpoint w ASSIST i w cechach Quant) – S0, §4.5;
  - I0835: brak walidacji walk-forward wstrzymuje REQUIRED; ASSIST bez walidacji działa jak dotąd (S0, §4.5);
  - I0836: ścieżka ACTIVE trzyma bramkę REQUIRED jak SH;
  - I0845: `IMPROVED_VS_BASE` wymaga minimalnej próby;
  - I0864: niepełne pasmo neutralne (brak point/ATR) daje REQUIRED NOT_CONFIRMING.

  **Zaostrza**.
- **Prognozy złota i scalp A (D20 = I0159, D21 = I0160, I0754, I0616, I0025, I0195):**
  - D20: ręczny activate odrzuca, a rollback pomija run z oceną walidacji REJECTED / INSUFFICIENT_DATA / bez oceny;
  - D21: horyzont odrzucony w walidacji jest DISABLED, horyzont przez przerwę rynku BLOCKED_DATA;
  - I0754: przy zamrożonym M1 scalp A przestaje być READY 150 s od otwarcia ostatniej świecy (dotąd po TTL 180 s);
  - I0616: worker sprawdza symbol i tick;
  - I0025: brak `symbol_info` daje UNAVAILABLE zamiast zgadniętego pointu;
  - I0195: REQUIRED `kronos:Kronos-small` daje BLOCK zamiast PASS przez duplikat.

  **Zaostrza**.
- **Scalp SHADOW (I0737, I0738, I0809, I0810, I0860)** – mniej READY_SHADOW i mniej lotów SHADOW:
  - I0738: koszt i sizing przez `tick_value`;
  - I0737: kolejność zamknięć TF jak w replayu;
  - I0809: brak spreadu blokuje;
  - I0810: limity strat od 00:00 UTC;
  - I0860: płaski zakres odrzucany.

  Efekt drugiego rzędu I0737: zablokowany kandydat nie staje się READY_SHADOW, więc nie zajmuje slotu bramki „jeden cykl / cooldown”
  (`scalp/service.py`). Późniejszy kandydat, który dziś czekałby na koniec tego cooldownu, może więc dostać READY_SHADOW, czyli
  dodatkowy sygnał SHADOW dla użytkownika.

  Bez zleceń. **Zaostrza** poza tym efektem drugiego rzędu.
- **Kontekst wskaźników V2 (I0163, I0164, I0165, I0168, I0180, I0784, I0728, I0729):**
  - I0163, I0164, I0784: trening i serwowanie z tą samą ceną i ATR;
  - I0165: okno SAR jak w treningu;
  - I0168: wiersze rozgrzewki SAR poza treningiem;
  - I0180: poziomy IQ także przy niezweryfikowanym zegarze;
  - I0728: świeże odczyty IQ po restarcie eksportera;
  - I0729: deduplikacja archiwum.

  Model kontekstu wskaźników to obserwacja SHADOW (`never a gate`), do retreningu abstynuje. I0180 i I0728 (a I0729 polem
  `confirmed_at`) zmieniają jednak wejście agenta: `indicator_context` w kontekście agenta (`engine/service.py`, `_indicator_context`;
  narzędzie `get_indicator_context`) – przy niezweryfikowanym zegarze agent widzi poziomy IQ (I0180), a po restarcie eksportera świeże
  poziomy zamiast starych (I0728). Reguły bramek się nie zmieniają, ale przy skonfigurowanym agencie i polityce VETO (domyślnej) jego
  oceny (DISAGREE) mogą się zmienić w obie strony, tak jak przy I0757 (§2.1). Bez agenta **neutralne** dla zleceń.
- **Etykiety scalp/NSS (I0045, I0110):**
  - I0045: próbki bez znanej prowizji wykluczone;
  - I0110: `17_TRENING_SCALP_ML.bat` bierze prowizję z eksportu zamiast wymuszonej 0.50.

  Zmieniają się tylko przyszłe etykiety. **Neutralne** do retreningu.

### 2.6 Ryzyko i koszty

- **Wspólny limit pozycji (I0721, I0773, I0776; I0774 – S0, wariant zaostrzający):**
  - I0721: otwarta noga hedge liczy się do `max_open_positions`;
  - I0773: zlecenie w locie i wynik UNKNOWN trzymają rezerwację do rozliczenia;
  - I0776: intencja HEDGE liczy się od żądania do wyniku nogi;
  - I0774: wejście HEDGING na rachunku HEDGING rezerwuje 2 miejsca w czasie wysyłania.

  **Zaostrza** (wcześniej `PORTFOLIO_MAX_OPEN_POSITIONS[_RESERVED]`).
- **Dzienna strata, prowizja, ryzyko otwartych pozycji (I0807, I0735, I0723; I0709 – S0, wariant zaostrzający):**
  - I0807: strata z Close By (`DEAL_ENTRY_OUT_BY`) wchodzi do dziennej straty;
  - I0735: prowizja z historii nigdy nie spada poniżej dzisiejszej, a przy braku danych daje `COST_MODEL_UNKNOWN_COMMISSION` albo
    prowizję z ustawień;
  - I0723: nieudana kalkulacja zlecenia oczekującego blokuje;
  - I0709: ryzyko pozycji na innym symbolu = max(dziś, kalkulator symbolu pozycji), nieznane = blokada.

  **Zaostrza** (mniejszy wolumen, wcześniejszy DAILY_STOP).
- **Autoadopcja symbolu (I0717, I0760)** – ETHBTC, BTCEUR, BTCUSDT, XAUEUR i akcje z „GOLD” w nazwie nie są przyjmowane jako
  BTC/XAUUSD. **Zaostrza**: mniej autoadopcji, nigdy inny symbol niż dziś.

### 2.7 Wykonanie i zarządzanie pozycją

- **Wykonanie ACTIVE i ręczne (I0725, I0782, I0783, I0781, I0734, I0793):**
  - I0725: zmiana trybu między walidacją a wysyłką nie wysyła zlecenia;
  - I0782: ręczne FIXED ponad `risk_per_trade_pct` jest odrzucane, a ręczne wejścia podlegają portfelowym limitom dziennej straty i
    liczby pozycji;
  - I0783: jedna intencja ręczna daje najwyżej jedno wejście;
  - I0781: `adopt` odmawia pozycji zarządzanej przez bota;
  - I0734: wyścig reconnect nie ogłasza CONNECTED na buforach dwóch symboli;
  - I0793: zmiana rachunku przeładowuje `symbol_info` i deale (chwilowo `RECONCILIATION_WITH_TERMINAL_PENDING`).

  **Zaostrza**, bez nowych `order_send`.
- **Rozliczenie (I0711, I0712, I0726, I0727)** – transakcje nie giną i nie są rozliczane przedwcześnie:
  - I0711: rozliczenie dopiero po pełnej historii po częściowym TP;
  - I0712: pozycje starsze niż 10 min trafiają do `trades`;
  - I0726: `closed_at` w UTC;
  - I0727: ręczne zlecenie UNKNOWN jest odnajdywane.

  **Zaostrza** (więcej strat w `PORTFOLIO_DAILY_LOSS_LIMIT` / `COOLDOWN_AFTER_LOSS`), poprawniejsze etykiety ML z `trades`.
- **Zarządzanie istniejącą pozycją (I0779, I0739, I0778, I0745)** – bezpieczniejsze, ale bot może teraz zamknąć albo zmodyfikować realną
  pozycję tam, gdzie dotąd utykał:
  - I0779: wyjście czasowe, którego pierwsza próba się nie udała, jest ponawiane. Dziś pozycja trwa bez limitu czasu. Dotyczy wyłącznie
    zamknięcia:
    - REJECTED_*: do 6 wysyłek z odstępem min(300, 5·2^(n-1)) s; po 6 REQUOTE GAVE_UP;
    - MARKET_CLOSED: co 300 s, dopóki pozycja istnieje;
    - UNKNOWN: najwyżej jedna dodatkowa próba, tylko gdy deale przeładowano ponad 90 s po żądaniu (`deals_loaded_at` > żądanie + 90 s),
      a ten sam ticket ma niezmieniony wolumen;
  - I0739: akcja zarządzania, której terminal na pewno nie dostał (NOT_SENT), jest dosyłana przez najwyżej 60 s. Dotyczy CLOSE_PARTIAL,
    CLOSE_RUNNER, CLOSE_PRIMARY(_PART), CLOSE_HEDGE, MODIFY_SL/TP. OPEN_P/OPEN_H bez zmian;
  - I0778: TP jest wyrównany do `tick_size` i zapisywany tylko po akceptacji, SL nigdy nie jest pogarszany ani zerowany;
  - I0745: pozycja SH otwarta mimo wyniku UNKNOWN dostaje zarządzanie planu w ciągu ok. 15 s. Warunek: zostanie znaleziona po magic SH i
    komentarzu planu na rachunku planu, a bot jest jej jedynym właścicielem. Hedge dla przejętego koszyka jest wyłączony.

  Żadnego zlecenia otwierającego.
- **Wykonanie SH (I0714, I0740, I0741, I0742, I0812, I0813, I0814, I0815, I0816)** – mniej nóg hedge i mniej okazji do hedge, plany nie
  utykają:
  - I0714: plan na niezweryfikowanym stanie terminala jest zamrożony (zero akcji, zero OPEN_HEDGE), a stratę rozlicza się po 60 s z
    `verified=False`;
  - I0740: odrzucone zamknięcie hedge jest ponawiane (nowe id, odstęp co najmniej 5 s, najwyżej 5 prób) i zużywa aktywacje;
  - I0814: odrzucona redukcja hedge do limitu CAP pakietu jest ponawiana (`CAP_RETRY_SECONDS` 5 s, `CAP_RETRY_MAX` 5 w
    `sh/service.py`), a polityka wariantu jest dalej oceniana. Dotąd po odrzuceniu CAP redukcja i wyjścia polityki stawały;
  - I0815: reszta częściowo wykonanej nogi TP jest żądana ponownie pod nowym id (`CLOSE_PARTIAL:TP1#2`), tylko gdy terminal ją
    anulował (FOK/IOC); dotąd noga zostawała REQUESTED na zawsze. Przy wypełnieniu RETURN drugiego zlecenia nie ma, a runner TP3
    odejmuje tylko niewypełnione żądania;
  - I0741, I0742: zamknięcia mieszczą się w pozostałym wolumenie – zamknięta baza koszyka nie ożywa przy odczycie planu (I0741),
    CLOSE_PARTIAL jest ograniczone do `remaining` minus żądania w toku (I0742);
  - I0812: wynik OK bez wolumenu jest UNKNOWN, a nie DONE. Wejście z takim wynikiem blokuje symbol (ENTRY_UNKNOWN), a zarządzanie
    wszystkimi planami działa dalej; dotąd KeyError co tick zatrzymywał zarządzanie wszystkimi planami;
  - I0813: Close By rozliczany prawdziwą ceną;
  - I0816: stan pozycji nie cofa się z TP2_DONE.

  **Zaostrza** wejścia. Zarządzanie jest bezpieczniejsze, ale I0740, I0814, I0815 i I0812 dają nowe wysyłki zamykające do realnych
  pozycji tam, gdzie bot dotąd utykał (§1, LIVE). Żadnego zlecenia otwierającego.

### 2.8 API, panel, agent, aplikacja Windows

- **I0866** – odpowiedź na pytanie użytkownika (USER_QUESTION) nie zdejmuje weta AI i nie zastępuje brakującej oceny: było PASS, jest
  DISAGREE / PENDING. **Zaostrza**, tylko dla setupów, o które zapytano.
- **I0715** – po czystym zatrzymaniu (panel, `04_STOP`, `masterquo stop`) silnik zostaje zatrzymany do kliknięcia. Dotąd wracał po 2 s
  do zapisanego `execution.mode`. Do ponownego uruchomienia bot nie otwiera ani nie zarządza pozycjami, a SL/TP zostają u brokera.
  **Zaostrza**. Awarie i restart z panelu działają jak dotąd.
- Pozostałe zmiany panelu i API z fali 2 są neutralne (S1) albo są wariantami bezpiecznymi S0 (§4.4).

### 2.9 Narzędzia i instalatory

- **P001, P002, P003, P004** – komunikaty weryfikacji manifestu TSFM (rozmiar przypięty, git blob sha1), podpowiedź hosta CDN w
  instalatorze Kronos, katalog wag TabICL jak w instalatorze. **Neutralne** dla decyzji.
- **CLI: `.env` także w `sh`, `mm`, `montecarlo` i `families` (`15ae875`, Etap 5; spoza triażu, błąd wykryty przy weryfikacji raportu;
  tak samo było w 1.46.0).** Zmienia, w którym folderze danych pracują te narzędzia offline:
  - **Dotąd:** w `__main__.main()` te cztery podpolecenia jako jedyne obok `models` nie wołały `_load_dotenv()`. Przy
    `MASTERQUO_DATA_DIR` ustawionym tylko w `<root>/.env` (opcja z `.env.example`), a nie w środowisku, pracowały w domyślnym folderze
    danych (`paths.data_dir()`: `<root>/data` albo folder danych aplikacji Windows), a bot – w folderze z `.env`. Na przykład
    `families train` / `activate` / `use` / `import-corpus` zmieniały rodziny modeli i korpus NLP, których bot nie czyta,
    `montecarlo validate` zapisywał run i rejestr kalibracji Monte Carlo w `<domyślny folder>/montecarlo/<instrument>` (aktywował ją
    tylko na danych REAL_USER_DATA z przewagą nad modelem bazowym, `montecarlo/validate.py`, `save`), `sh train` na danych
    rzeczywistych zapisywał raport walidacji SH w `<domyślny folder>/sh/validation` (bramka AUTO_LIVE wariantu SH) i promował model
    `sh_tp_model` (`sh/train_cli.py`, `allow_promotion`; bez `--no-live-write`), `sh pack-replay` zapisywał pliki statusu wariantów
    pakietu czytane przez katalog (bramka AUTO_LIVE pakietu; `PR.write(rep, live=…)`), a `mm train / status / rollback` używały
    artefaktów master models i wskaźnika SHADOW z domyślnego folderu (`mm/artifacts.py`, `mq_instruments.root("mm", …)`).
  - **Kogo dotyczy:** launchery `31_MONTE_CARLO_WALIDACJA.bat` (`montecarlo validate`) i `35_RODZINY_MODELI.bat`
    (`families train-all`), opcje 7 i 8 w `32_CENTRUM_TRENINGU.bat` (`families list`, `families train-all`) oraz ręczne wywołania
    `python -m masterquo sh | mm | montecarlo | families …`. `44_MASTERMODELS_NATIVE.bat` też woła `mm`, ale tylko `mm export-fixtures`
    i `mm mathbench-export` z jawnym `--out` – te dwa polecenia folderu danych nie używają (`mm/fixtures.py`, `mm/mathbench.py`), więc
    tam zmiana nie ma skutku.
  - **Teraz:** wczytują `.env` jak pozostałe polecenia. Z pliku brane są tylko nazwy z `secrets_store.DOTENV_VARS` (ANTHROPIC_API_KEY,
    ANTHROPIC_MODEL, MASTERQUO_DATA_DIR, FRED_API_KEY, TELEGRAM_BOT_TOKEN), a zmienna ustawiona już w środowisku dalej wygrywa. Po
    aktualizacji te polecenia widzą folder bota. Modele rodzin, kalibracje Monte Carlo i raporty SH zapisane wcześniej przez nie w
    domyślnym folderze zostają tam i nie są przenoszone.
  - **Bez zmian:** `models` (`models check`, `43_MODELE_KONTROLA.bat`) celowo dalej bez `.env` – pracuje na własnym tymczasowym
    folderze danych, a przy `--live` klucz Anthropic z `.env` dałby płatne wywołania agenta silnika demo (komentarz przy gałęzi
    `models` w `__main__.py`). Bot, decyzje handlowe, LIVE, nazwy poleceń i launchery bez zmian.
  - Test regresji `TestDotenvInSubcommands`: przed poprawką 8 porażek, po poprawce OK (§8).
  - **Neutralne** dla decyzji bota sama poprawka – reguły, progi i kod bota bez zmian. Skutek: od 1.46.1 ręczne `sh train`,
    `sh pack-replay`, `mm train` oraz `families train / activate / use` (i launchery wyżej) przy `MASTERQUO_DATA_DIR` z `.env`
    zapisują modele, raporty walidacji, statusy wariantów i wskaźniki w folderze bota, więc bot je czyta – tak jak wyniki tych samych
    zadań uruchomionych z runnera treningu. Bramki AUTO_LIVE dalej działają tylko przy odblokowanym LIVE (Execution Lock bez zmian).

## 3. Zmiana golden ścieżki A

To jedyna zmiana golden w całej przebudowie. Powstała przy scaleniu grupy `strategies_analysis`. Porównanie: baza `c8277f4`, gałąź po
scaleniu `0e59786`, replay 20 dni syntetycznych z ziarnem 7.

| Miara | Baza | Po zmianie |
|---|---|---|
| Potwierdzenia S01 | 49 | 36 |
| Potwierdzenia S03 | 403 | 398 |
| Potwierdzenia S07 | 182 | 175 |
| Potwierdzenia S08 | 102 | 99 |
| Potwierdzenia S09 | 81 | 74 |
| Potwierdzenia S11 | 195 | 191 |
| Potwierdzenia S04 | 30 | 29 |
| Portfel AUTO (1 pozycja naraz) – transakcje | 139 | 136 |
| Wybrane potwierdzone sygnały | 605 | 607 |

Pozostałe strategie mają te same liczby potwierdzeń. Liczba potwierdzeń nigdzie nie wzrosła.

Wybór selektora zmienił się w trzech grupach:
- 20 setupów jest wybranych, choć baza ich nie wybierała;
- 7 setupów jest wybranych 15–30 min wcześniej;
- 25 wyborów bazy znika.

Bisekcja:

| Commit | Pozycja | Zmiana wyborów |
|---|---|---|
| `c84df03` | I0750 – reaktywacja nie wydłuża okna | +6 / −8 |
| `749b636` | I0752 – zamknięcie poza opublikowanym poziomem unieważnia setup | +21 / −17 |
| `c087f25` | I0749 – wersja pośrednia (zawieszenie zmieniało `selected`), zastąpiona przez `913c4bc` | +1 / −1 |

Pozostałe commity grupy nie zmieniają wyniku.

Wynik +1 / −1 dla I0749 zmierzono na wersji pośredniej `c087f25`, w której zawieszenie ustawiało `selected` na None. Zestawienie
bisekcji (`golden_path_A_change.md`) nie wymienia osobno poprawki recenzji `913c4bc`, która jest w historii punktu porównania
`0e59786` (`git merge-base --is-ancestor 913c4bc 0e59786`). Po `913c4bc` z I0749 zostaje tylko blokada PERMISSION:
`git diff c8277f4 0e59786 -- backend/masterquo/strategies/selector.py` dodaje tylko nakładkę `suspended` (`_suspend`: „`selected`,
the challenger, the log and reason_codes are untouched”), a `tools/replay_strategies.py` pola `suspended` nie czyta. Według
decision_impact I0749 replay ścieżki A z selektorem gałęzi docelowej jest identyczny („Golden_impact I0749: brak”), a według
decision_impact I0750 różnica golden „nie wynika z I0749”.

**Mechanizm.** Setupy unieważnione i wygasłe przestają zajmować wybór selektora. Selektor, którego reguły się nie zmieniły, wybiera wtedy
inne ważne potwierdzone setupy. Żadna bramka wejścia nie jest poluzowana. Wejście w setup unieważniony albo po jego oknie przestaje być
możliwe.

**Znany błąd z bazy w bramce weta AI** (decision_impact I0752, w tej wersji niezmieniony; zmiana go nie wprowadza, ale działa przez
ten sam mechanizm). Efekt drugiego rzędu polega na przełączeniu wyboru (golden: 20 nowych wyborów i 7 wcześniejszych), a nowo wybrany
setup to istniejący setup, potwierdzony już wcześniej. W polityce VETO (domyślnej) setup potwierdzony ponad `agent.ai_wait_seconds`
(domyślnie 60 s) temu dostaje w pierwszej decyzji po przełączeniu wyboru bramkę AI `NOT_REQUIRED` (`AI_NO_VETO_*`), zanim agent go
oceni (`agent/service.py`, `gate_for`). Dotyczy to każdego przełączenia wyboru w bazie, także wyborów zwolnionych przez I0750/I0752.
To luka w bramce, a nie jej poluzowanie przez tę zmianę. Do decyzji właściciela (§5).

**Decyzja: zmiana zostaje, bo jest bezpieczniejsza.** Wycofanie I0750 i I0752 razem z późniejszą poprawką I0750 (`cfe300b`), która
zmienia ten sam blok `strategies/tracker.py`:

```
git revert cfe300b c84df03 749b636
```

- `git revert` cofa commity w podanej kolejności. Gdy `cfe300b` idzie pierwszy, `tracker.py` cofa się bez konfliktu i po trzech
  krokach jest identyczny ze stanem sprzed `c84df03`. W `tests/test_arch146_w2_strategies_analysis.py` kroki `c84df03` i `749b636` dają
  konflikt, który trzeba rozwiązać ręcznie (usunąć testy I0750 / I0752, zostawić pozostałe), a potem `git revert --continue`.
- Samo `git revert c84df03 749b636` daje konflikt także w `tracker.py`, bo `cfe300b` zmienia ten sam blok.
- I0749 zostaje, ale według decision_impact I0749 i I0750 nie zmienia replayu (wyżej). Zgodność z bazą po cofnięciu trzeba
  potwierdzić ponownym `tools/golden_run.py replay` i `compare` z bazą.

Wycofanie przywraca błąd: bot znów może wejść w setup unieważniony.

## 4. Nie wdrożone (S0) – do decyzji właściciela

Kategorie powodów S0:
- **LIVE** – uruchamia albo ułatwia LIVE;
- **nowe wejście** – zdejmuje blokadę albo daje zlecenie otwierające, którego dziś nie ma;
- **fail-open** – zdejmuje dzisiejsze wstrzymanie modelu (HOLD/ASSIST);
- **dane** – usuwanie historii;
- **kontrakt** – zmienia kontrakt publiczny;
- **NO_SPEC** – wymagałoby zgadywania specyfikacji.

### 4.1 Triaż: 23 pozycje S0 tylko w raporcie (bez kodu)

| Klucz (duplikaty) | Sprawa | Dlaczego S0 | Do decyzji |
|---|---|---|---|
| I0091 (I0713) | `execution.start_mode` (AUTO_LIVE) nigdy nie jest stosowany – martwy warunek w `Runtime.__init__` | LIVE: naprawa = start w AUTO_LIVE i autobind REAL | czy kiedykolwiek naprawić warunek; dziś tylko opis D1 (`NOT_APPLIED`) |
| I0042 (I0823), I0043 | SH liczy prowizję dwa razy w sizingu; SH liczy spread jako koszt mimo wejścia po Ask/Bid | nowe wejście (większy wolumen, setup przechodzi `min_volume` / próg RR); spread = decyzja O7 | D2: flaga `costs.unified_v2` (nie dodana w Etapie 4 – nowy klucz config), włączenie razem z O2 |
| I0044 | Trzy źródła prowizji i trzy jednostki poślizgu, różne wartości domyślne per tor | nowe wejście: wspólny profil zdejmuje `SLIPPAGE_STRESS_NOT_CONFIGURED` / `COST_MODEL_UNKNOWN_COMMISSION` przy nieznanym point/prowizji | jeden profil kosztów z zachowaniem blokad przy braku danych |
| I0046 | `SetupCandidate.execution_context.cost_price` ma inną semantykę per silnik (trafia do etykiet i HOLD Quant) | fail-open: ujednolicenie (SH bez spreadu) luzuje HOLD w ASSIST | razem z D2/D3 i O7 |
| I0398 (I0405, I0412, I0418, I0432, I0437), I0454 (I0461, I0474), I0720 | `family_context` / `record_sh` bez `data_time` – rodzina w `decision.required_models` zawsze daje MODEL_REQUIRED_STALE i blokuje każdy setup SH | nowe wejście: poprawka zamienia stałą blokadę w PASS | czy rodziny mogą być REQUIRED na SH (dziś każda blokuje każdy setup; domyślnie `required_models=[]`) |
| I0399 (I0433, I0438), I0403 | `data_time` rodzin = otwarcie ostatniej zamkniętej świecy; TS_SARIMAX (H1) jako REQUIRED praktycznie zawsze STALE | nowe wejście: STALE pojawia się 1 TF później | konwencja czasu rodzin i limit wieku zależny od TF (razem z I0455/I0791, §4.3) |
| I0609 | `outcomes_fn` koszyków (sfb) niepodłączony – ELIGIBLE nieosiągalne; ASSIST zapisany przez 1.45 zostawia tylko `hedging_passthrough` | nowe wejście: podłączenie zmienia zbiór strategii koszyków FX trafiających do SH | źródło wyników i polityka ELIGIBLE |
| I0708 | ASSIST v3.2 (TASK 018) zapisany przez 1.45 zawęża plany koszyków FX trafiające do SH | nowe wejście: usunięcie zawężenia zwiększa liczbę planów do SH/MT5 | czy wyczyścić zapisany tryb ASSIST |
| I0719 | Sygnały ACTIVE z kontekstu, który przestał być oceniany, na stałe blokują koszyk (LIMIT) | nowe wejście: wygaszenie wznawia plany koszyków FX do SH/MT5 | reguła wygaszania starych sygnałów |
| I0716, I0730, I0736 | Brak retencji: archiwum heatmap (do 10 MB na payload), `book_snapshots` (`prune()` nie jest wołane), `mtf_snapshots` (~33 KB na zamkniętą M1) | dane: retencja usuwa historię użytkownika | polityka retencji (jak D14 b) |
| I0802 | `coordinator_entry` (ACTIVE) dobiera ocenę Quant tylko po strategii i kierunku – HOLD może pochodzić z innego planu | fail-open: dopasowanie do planu może zdjąć dzisiejszy HOLD | klucz dopasowania oceny do planu |
| I0830 | Flaga STALE zdejmowana tylko z wierszy ponownie zgłoszonych – setup CONFIRMED zostaje zablokowany | nowe wejście: poprawka odblokowuje wejścia | zasada zdejmowania STALE |
| I0831 | Przejściowy status strategii (ERROR/WARMING_UP/DATA_MISSING) trwale anuluje jej setupy | nowe wejście: poprawka wznawia publikację setupów | reguła ponownej publikacji |
| I0833 | Inwalidacja wsteczna względem zrewidowanego poziomu | nowe wejście: mniej inwalidacji | który poziom obowiązuje przy inwalidacji |
| I0761 | `find_on_account` może wybrać symbol z `trade_mode=0` | nowe wejście: bot zacząłby wysyłać zlecenia na innym symbolu | kolejność wyboru symbolu |
| I0770 | Dzienna przerwa złota na M1 z krawędziami minutowymi klasyfikowana jako UNEXPLAINED – ok. 30 min blokady po otwarciu | nowe wejście: wejścia ACTIVE ok. 30 min wcześniej | klasyfikacja przerwy dziennej |
| I0775 | Wyjątek w `reserve()` zostawia intencję NEW z zajętym `dedup_key` – setup na zawsze DUPLICATE | nowe wejście: ponowienie wyśle zlecenie, którego dziś nie ma | obsługa wyjątku rezerwacji |

### 4.2 Fala 1 (decyzje ETAP2) w klasie S0

| Decyzja (klucz) | Stan | Powód | Do decyzji |
|---|---|---|---|
| D1 (I0140) | tylko wariant opisowy (b): status `start_mode_effective = NOT_APPLIED`, opis pola, dokumentacja (`8b86f69`, `68f7b64`) | LIVE: (c) = start w AUTO_LIVE | jak I0091 |
| D2 (I0141) | nie wdrożone | nowe wejście (O7 + podwójna prowizja w sizingu SH) | flaga `costs.unified_v2` razem z O2 |
| D3 (I0142) | nie wdrożone | fail-open: semantyka `cost_price` zmienia etykiety Quant i progi HOLD | razem z D2 |
| D4 (I0143) | tylko wariant zaostrzający (`e59da42`, `244fdc8`): FEAT-1 bit w bit, FEAT-3/FEAT-4 HOLD = OR oceny z reżimem i bez | fail-open w pełnej postaci (sceptyk: zdjęcie HOLD) | czy włączyć ocenę kandydata SH wyłącznie z reżimem (bez OR; zdejmuje HOLD – fail-open), za flagą domyślnie OFF, i czy podbić przy tym wersję cech (aktywny artefakt staje się INCOMPATIBLE, ASSIST się wyłącza – też zdejmuje HOLD); §4.4, I0015 / I0562. Bez tej decyzji zostaje wariant OR |
| D13 (I0152) | wycofane (`5c679ab`); wariant bezpieczny z fali 2 też wycofany (`08a7481`); zostaje tylko szacunek kosztu `claude-fable-5-2` 8/40 USD poza budżetem (`status().cost_estimate_only`) | nowe wejście: (1) przy REQUIRED odpowiedź modelu zapasowego po odmowie daje PASS, czyli zlecenie otwierające, którego dziś nie ma; (2) przy domyślnym VETO wycena fable-5-2 wyczerpuje budżet dzienny (domyślnie 3 USD), a DAILY_BUDGET_EXHAUSTED daje AI_NO_VETO, więc wchodzą setupy, które agent by zawetował. Wariant bezpieczny fali 2 dało się obejść tak samo (`08a7481`): fallback odpowiadał wycenionym `claude-opus-5`, a zgodna odpowiedź spod VETO przechodziła jako PASS po przełączeniu na REQUIRED | dopisanie `claude-fable-5-2` do cennika i listy fallback wymaga jednocześnie decyzji o zachowaniu weta przy wyczerpanym budżecie (por. I0867) i o fallbacku przy REQUIRED; cache read fable-5-2 ma osobną cenę 0,20 USD/MTok |
| D22 (I0162) | wycofane (`772450a`), test `TestEventGRUInputUnchangedD22`; triaż: S2, klasa S0 nadana przy scaleniu fali 1 (`772450a`), więc D22 nie należy do 49 pozycji OPEN S0 z triażu | nowe wejście: luzowało MODEL_REQUIRED_STALE i bez retreningu zmieniało wejście MetaModelu FEAT-1 i rodziny SEQ_GRU_EVENT | nowa wersja artefaktu Event GRU (cięcie od końca, nowy `feature_schema`) włączana jawnie (też I0362, §4.3) |

### 4.3 Fala 2: 25 pozycji NIE_NAPRAWIONYCH z dopiskiem S0

| Klucz (duplikaty) | Sprawa | Dlaczego S0 | Co wdrożono neutralnie / do decyzji |
|---|---|---|---|
| I0849 | Etykiety swingów sprzed rozgrzania ATR zależą od ATR ostatniego baru | nowe wejście (SH): trend SH z `structure_v2` | brak; decyzja o zmianie etykiet swingów |
| I0827 | Stały `structure_key 'KAMA_FLIP:pending'` – S02 po pierwszym wygaśnięciu nie publikuje WATCH/EARLY | nowe wejście (nowe setupy S02 w rankingu) | brak; decyzja, czy rozdzielić `structure_key` kolejnych epizodów S02 (nowe setupy w rankingu, razem z I0863 i I0829) |
| I0828 | Warunek „higher low” w reakcji S12 jest tautologią | nowe wejście (przesunięcie okna CONFIRMED, zdjęcie CONFLICT); `a85db7c` wycofany w `78382fd` | brak; decyzja o regule reakcji S12 RANGE_RECLAIM |
| I0829 | Grupowanie po `event_id` omija histerezę | nowe wejście (zmiana wykonywanego setupu i chwili wejścia) | brak; decyzja o regule grupowania po `event_id` i histerezie selektora |
| I0832 | PLAN_REVISED wykrywane progiem 0,15% ceny – SL dryfuje bez nowej wersji | nowe wejście (nowa wersja setupu może zmienić FAIL→PASS bramki ML w ASSIST) | brak; decyzja o progu PLAN_REVISED razem z wersjonowaniem predykcji ML po `(setup_id, version)` |
| I0863 | Stałe `event_key` S09/S02 łączą niezależne zdarzenia | nowe wejście (nowe sygnały po rozdzieleniu zdarzeń) | brak; decyzja o rozdzieleniu `event_key` S09/S02 razem z regułą grupowania po `event_id` i histerezą selektora (I0829) |
| I0116 | Haki testowe w zmiennych środowiskowych działają w produkcyjnych runtime prognoz | fail-open: usunięcie zmiennych zdejmuje wstrzymanie ASSIST Kronos/TSFM | wdrożone: ostrzeżenie `TEST_HOOK_ACTIVE` w dzienniku (`165ec48`); do decyzji usunięcie haków z paczki klienta |
| I0615 | Scalp A/B = UNAVAILABLE bez procesu workera prognoz (np. `forecast.enabled=false`) | nowe wejście (nowa cecha MetaModelu, zmiana znaczenia `forecast.enabled=false`) | wdrożone: dokładny `reason_code` (FORECAST_DISABLED_NO_WORKER, NO_CANDLE_ENV, WORKER_RESTART, STARTING, NO_DATA); do decyzji: czy uruchamiać worker prognoz przy `forecast.enabled=false` (nowa cecha `fc:scalp:*` MetaModelu Quant, inne znaczenie tego ustawienia) |
| I0578 | Kandydat SH na żywo nie niesie `atr_m5` – `ctx:risk_atr`, `fcp:*:d_atr` brakujące w ocenie Quant SH | fail-open: kolumny mogą zdjąć MODEL_QUANT_HOLD | częściowo zmienione przez I0017 (`451bf27`), bez flagi z warunku 1 sceptyka: wspólna fabryka kandydata SH (koordynator `decision/coordinator.py:378`, ledger `evaluation/service.py:193`) czyta `su.pack.features.atr_m5`, ale plany SH (`sh/pack/engine.py`, `sh/service.py`) nie ustawiają `pack.features`, więc w ocenie SH kolumn ATR dalej brakuje; stare MetaModele mają wejście bit w bit, w ASSIST obowiązuje je QFENCE. Do decyzji: podanie `atr_m5` / `atr_m1` z `sh/setup.py` i to, czy nowe MetaModele mogą używać `ctx:risk_atr` / `fcp:*:d_atr` w ocenie SH – warunek 1 sceptyka (flaga domyślnie OFF) nie jest spełniony, więc samo podanie wartości włączy te kolumny bez flagi |
| I0792 | Świece resamplowane (M3/H8): `_merge_tail` nie aktualizuje `parts/complete` | nowe wejście: strategie SH z sygnałem M3 dostałyby świeże triggery | hunk `f2ed7c2` razem z blokadą wejść przy `source=RESAMPLED` w każdym TF strategii i w cechach Quant |
| I0794 | Bufor świec przeliczany na UTC bieżącym offsetem – po zmianie DST starsze świece przesunięte o 1 h | nowe wejście (inne poziomy dnia/sesji w ścieżce A) | offset per świeca z potwierdzonym modelem DST, ponowny backfill i trening |
| I0191 | Microstructure w migawce przeliczana tylko przy nowej M1, klasyfikator 10 s dostaje stan sprzed ~60 s | nowe wejście: świeży `data_time` zdejmował MODEL_REQUIRED_STALE | wdrożone tylko zaostrzająco/informacyjnie (`919e67f`): wartości z bieżącego arkusza, `ttl_s` 10 s, `book_data_time`; `data_time` jak w 1.46 |
| I0613 | `data_time` rekordu DXY = `as_of` migawki, nie czas ostatniej świecy DXY | fail-open: TTL H1 wycinałby `ctx:dxy_*` wcześniej, zmiana p MetaModelu | wdrożone: `data_time` / `available_at` XAU_DXY w `compact()` (informacyjnie, `42639de`); do decyzji: czy `data_time` rekordu DXY ma być czasem ostatniej świecy DXY (TTL H1 w Quant wycina wtedy `ctx:dxy_*` ok. 1 h wcześniej), razem z nową wersją cech |
| I0808 | Drawdown od historycznego MAX(equity) bez korekty o wypłaty – trwałe DRAWDOWN_BREACH | nowe wejście: korekta zdjęłaby DRAWDOWN_BREACH | wdrożone: `drawdown_note='PEAK_INCLUDES_CAPITAL_FLOWS'` (`94f9722`); decyzja o logice szczytu |
| I0152 | `claude-fable-5-2` poza cennikiem i fallbackiem (D13) | jak §4.2 | jak §4.2 |
| I0326 | `rank_adjust` ASSIST liczony także dla WATCH/EARLY bez próbki (cechy „as-of now”) | nowe wejście: bonus 0 zmienia ranking selektora AUTO | wdrożone: pole `feature_source` (SAMPLE/ASOF_NOW) w kontrakcie predykcji; do decyzji: czy zerować bonus ML dla WATCH/EARLY (zmienia wybór selektora AUTO i CONFLICT; wariant `max(0, bonus)` też nie tylko zaostrza) |
| I0220 | RL_PPO na żywo zawsze BLOCKED_DATA (brak źródła pozycji) | NO_SPEC: mapowanie lotów na jednostki treningu nie ma specyfikacji | wdrożone: RL_PPO w NO_LIVE_PATH, DISABLED z powodem (I0464); decyzja o mapowaniu pozycji |
| I0455 (I0462), I0791 | `data_time` rodzin = otwarcie świecy zamiast zamknięcia | nowe wejście: MODEL_REQUIRED_STALE 1 TF później; pole `available_at` też nie jest neutralne (fail-open w Quant ASSIST) | konwencja czasu razem z progiem wieku REQUIRED (jak I0399) |
| I0062 | Koszty etykiet w 5 implementacjach, `sh_models` ignoruje prowizję użytkownika | nowe wejście: etykiety modeli bramkujących zmieniają się w obie strony | konsolidacja kosztów etykiet z wersjonowaniem i ponowną walidacją (Etap 4 koszty, `not_done` – grupa TRAINING_LABEL) |
| I0049 | Trzy metody przeliczenia prowizji na cenę | fail-open: plan triażu (stare artefakty INCOMPATIBLE) zdjąłby wstrzymania legacy ML w ASSIST | część scalp zrobiona w I0738; etykiety (`ml/offline`, `extind/trainer`, `ml/scalp_task`) – wspólna `commission_price` i znacznik `cost_conversion` w nowych datasetach |
| I0362 | Fazowanie jednostek Event GRU od początku segmentu (= D22) | nowe wejście (jak D22) | jak D22 |
| I0753 | Symbol złota brokera inny niż `XAUUSD`/`XAUUSD-` nie jest rejestrowany – trening i worker prognoz padają | nowe wejście: zdjęcie MODEL_REQUIRED_UNAVAILABLE dla `forecast:gold_candles` w REQUIRED | rejestracja symbolu (trening i worker razem) |
| I0559 | `rules()` kończy się bez migawki SH – brak rekordu `rule:news` | nowe wejście: rekord READY bez migawki zdejmuje MODEL_REQUIRED_UNAVAILABLE | wdrożone: jawny rekord BLOCKED_DATA z powodem (`c68f3b1`); do decyzji: czy oceniać `rule:news` bez migawki SH (rekord READY zdejmie MODEL_REQUIRED_UNAVAILABLE:rule:news przy REQUIRED i Quant ASSIST) |
| I0799 | Zadanie DAG po TIMEOUT dalej zajmuje wątek puli (BUSY_PREVIOUS) | fail-open: dodatkowe niekompletne generacje usuwają rekordy rodzin ASSIST i ich MODEL_ASSIST_HOLD | wdrożone: miękkie zależności gałęzi predykcji (`c1bcf72`); głodzenie puli do decyzji |

### 4.4 S0 wdrożone tylko w wariancie bezpiecznym (zaostrzającym albo opisowym)

Fala 2 ma 16 takich pozycji: 14 NAPRAWIONYCH i 2 JUŻ_NAPRAWIONE. Do tego dochodzą D1 i D4 z §4.2.

| Klucz (duplikaty) | Wdrożono | Nie wdrożono (S0) |
|---|---|---|
| I0015, I0562 | pokryte przez D4: jedna fabryka kandydata SH, FEAT-1 bit w bit, HOLD = OR | ocena kandydata SH koordynatora wyłącznie z reżimem, bez OR z oceną bez reżimu (D4 przewidywał ją za flagą zgodności, domyślnie OFF), oraz podbicie wersji cech, przy którym aktywny artefakt staje się INCOMPATIBLE i ASSIST się wyłącza – obie mogą zdjąć MODEL_QUANT_HOLD. Osobno, poza S0: rekonstrukcja TabICL bez `market_regime` (`quant/tabicl.py`) to pozostałość prezentacyjna (confidence, wpływ PRESENTATION, poza werdyktem), neutralna dla decyzji i niezmieniana |
| I0101 | uszkodzony `history.json` Centrum Treningowego nie przerywa startu (plik zachowany jako `.corrupt-<czas>`) | tolerancja awarii konstruktorów usług (`_build`) – start dalej fail-closed |
| I0120 (I0106) | `snapshot_before` kopiuje pliki ustawień raz na wersję do `backups/pre-<wersja>/` | polecenie `rollback-config` (przywróciłoby `start_mode` / `live_autobind` / AUTO_SH) |
| I0315 (I0317) | blok `sh` w panelu z wartościami, które SH naprawdę czyta (profil DEFAULT) | przełączenie SH na profil skalibrowany (po walidacji edge z kosztami) |
| I0327 | opis pola `ml.assist_rank_weight` i informacja o skali bonusu | przycięcie bonusu `assist_rank_cap` (może zdjąć CONFLICT) |
| I0338 (I0339, I0340) | `/api/v1/models/dt-ranker/status`: `training_path=NOT_IMPLEMENTED` i `training_note` | trening i rejestr artefaktów rankera (I0339) oraz źródło kandydatów bota / ASSIST (I0340) – bez specyfikacji (NO_SPEC); ranker zostaje SHADOW, `/rank` dalej FALLBACK_BASELINE |
| I0440 (I0443, I0447) | `required_models_check()` w `/api/v1/decision/status` (TH_* poza Quant ASSIST = MISSING) | dostarczanie predykcji trainhub do `_preds` (zdjęcie blokady) |
| I0709 (I0710, I0722) | ryzyko pozycji na innym symbolu = max(dziś, kalkulator symbolu), nieznane = blokada `OPEN_POSITION_RISK_UNKNOWN` | obniżenie zawyżonego ryzyka pozycji na innym symbolu |
| I0718 (I0851) | `setup_flags` (DATA_INCOMPLETE), `setup_components_basis`, `setup_score_measured` – tylko informacyjnie | zmiana `setup_score` koszyka (ranking, SH, `ctx:heuristic_score`) |
| I0744 | poniedziałkowy `last_traded_day_range` jako dodatkowa przeszkoda TP pakietu | zmiana wejść detekcji (`prev_day_range`, `prev_session_profile`) |
| I0748 | `unmanaged_plans`, log `PLANS_OTHER_SYMBOL`, pole `sh_open_plans_warning` | zarządzanie planami innego symbolu (mogłoby wysłać OPEN_HEDGE) |
| I0756 | narzędzia agenta zwracają widok z chwili oceny i osobny blok `after_as_of` (NEWER_DATA_AVAILABLE). Zmienia wejście agenta (jak I0757, §2.1): przy skonfigurowanym agencie i polityce VETO jego oceny, a więc weta, mogą się zmienić w obie strony (§1) | wstrzymywanie albo podmiana danych |
| I0774 | wejście HEDGING rezerwuje 2 miejsca w czasie wysyłania | przekazanie zarezerwowanego miejsca nodze hedge |
| I0864 | REQUIRED TSFM z niepełnym pasmem: STALE / NOT_CONFIRMING | pierwotny plan (`neutral_band=None` znosił wszystkie wiersze TSFM) |
| I0867 | ostrzeżenie `BUDGET_NOT_ENFORCEABLE_UNKNOWN_PRICE`, `cost_status` w `last_run_meta` | egzekwowanie budżetu dla modelu bez ceny (przy VETO zamieniłoby weta w AI_NO_VETO) |

### 4.5 S2 naprawione częściowo – reszta S0 do decyzji

Pozycje fali 2 ze statusem NAPRAWIONY i klasą S2, w których `reason` opisuje część planu niewdrożoną jako S0, a istota zgłoszenia
częściowo zostaje. W §2 są opisane tylko części wdrożone.

| Klucz (duplikaty) | Sprawa | Wdrożono | Nie wdrożono (S0) i dlaczego | Do decyzji |
|---|---|---|---|---|
| I0216 (I0219, I0221) | Integralność artefaktu rodziny sprawdzana tylko przy aktywacji | `FamilyService._integrity` (`modelhub/families/service.py`) przed każdym liczeniem: zmieniony po aktywacji plik w SHADOW daje INCOMPATIBLE bez wczytania, w REQUIRED BLOCK | w roli ASSIST zmieniony plik (pickle) jest dalej wczytywany i liczony jak w 1.45 (`_artifact`, `predict`), rekord dostaje tylko pole `integrity_violation`. Fail-open: rekord INCOMPATIBLE zdjąłby wstrzymania ASSIST (SH READY→WAIT, MODEL_ASSIST_HOLD). Ryzyko szczątkowe: wczytanie zmienionego pickla | czy w ASSIST odrzucać zmieniony artefakt (zdejmuje HOLD), czy zostawić raport; do tego czasu ręcznie SHADOW / OFF albo ponowna aktywacja nienaruszonego artefaktu |
| I0834 | Aktywny checkpoint Granite obowiązuje dla wszystkich instrumentów / TF i od razu w ASSIST | `use_restriction CHECKPOINT_SCOPE`: REQUIRED (z ustawień TSFM i z `decision.required_models`) nie potwierdza prognozy spoza instrumentu / TF / horyzontu treningu | BASE dla par spoza zakresu (zmienia prognozy w obie strony, a więc wstrzymania ASSIST i wejścia Quant), przełączenie ról na OBSERVE przy aktywacji, wymóg zgodności dla ASSIST DIRECT_USER_REQUEST – nowe wejście / zdjęcie wstrzymań. Istota zgłoszenia (globalny checkpoint w ASSIST i w Quant) zostaje | jak ograniczyć dotrenowany checkpoint w ASSIST i w cechach Quant |
| I0844 | Dotrenowany checkpoint Granite użyty poza horyzontem, TF i instrumentem treningu | `finetune_scope` w predykcji; REQUIRED poza zakresem dotrenowania nie potwierdza (wspólne z I0834) | odrzucanie prognoz FINETUNE_SCOPE (bez wartości) – zdjęłoby wstrzymania ASSIST i zmieniło wejścia Quant liczone dziś z prognozy dotrenowanej | razem z I0834 |
| I0835 | `approval_ok` przepuszcza, gdy raportu dopuszczenia brak albo nie dotyczy instrumentu | REQUIRED bez raportu dopuszczenia (walidacja walk-forward) dla instrumentu wstrzymuje wejścia (ACTIVE MODEL_REQUIRED_UNAVAILABLE, SH WAIT) | ASSIST bez walidacji walk-forward działa jak dotąd – degradacja do OBSERVE zdjęłaby wstrzymania ASSIST | czy ASSIST bez raportu dopuszczenia ma dalej wstrzymywać |
| I0806 | Kompozyt badawczy podstawia 0.0 za brakujące wejścia ETC i G7 | `_composite_v2` (`research/service.py`): brak wejścia z niezerową wagą daje PARTIAL_INPUTS i `p_event_raw` None, nowa kolumna `research_composite_v2_p_raw`; legacy bez zmian | optymalizator wag (`research/service.py`, `_objective_rows`) dalej uczy się na wierszach legacy (braki jako 0.0). Pominięcie wierszy z brakami zmieniłoby trajektorię wag, a więc `rm:research_composite_p_raw` w istniejących MetaModelach (fail-open) | czy przełączyć optymalizator na wiersze V2, razem z nową kolumną albo wersją cech |
| I0357 | GPR na żywo strojony na każdej świecy M5, inaczej niż w walk-forward jobu | tor SHADOW procedury walidowanej (strojenie co 24 świece, ledger `gpr_logret:LIVE_RETUNE24`, `used_by_quant=false`) | cecha Quant `fc:mm:gpr_logret` dalej z prognozy strojonej na każdej świecy – zmiana jej wartości mogłaby zdjąć HOLD MetaModelu w ASSIST (fail-open); przełączenie wymaga nowej kolumny albo wersji schematu w `quant/adapters.py` | czy dodać kolumnę / wersję cech dla procedury co 24 świece |

Ten sam skrypt daje 29 pozycji NAPRAWIONYCH spoza klasy S0 z dopiskiem „S0” w `reason`. Poza 6 z tabeli:
- 7 zostawia tylko część opisaną już gdzie indziej: retencja I0030 (`quote_forecasts` / `quote_outcomes`) i I0039 (ledgery prognoz) –
  usuwanie historii, S0 (c), jak I0716 / I0730 / I0736 w §4.1 i D14 (b); ujednolicenie polityk nieznanej prowizji I0045 – O7, D2 / D3
  (§4.2); porty MQL5 bez specyfikacji (S0 g): I0499 (robust_vol), I0505 (enkoder HDC), I0508 (natywne GRU) oraz siatka DOUBLE_RETEST_V2
  dla BTC I0638 (S0 g);
- 16 wdrożyło wariant bezpieczny w miejsce wariantu S0 albo usunęło odstępstwo S0 wskazane w recenzji, bez reszty do decyzji w tej
  pozycji: I0192 (reszta to I0191, §4.3), I0200, I0205, I0558 (reszta to I0559, §4.3), I0642 (stare MetaModele pokrywa QFENCE), I0737,
  I0740, I0743, I0749, I0752, I0796, I0803, I0824, I0860, I0862, QFENCE.

## 5. Pozostałe NIE_NAPRAWIONE (bez dopisku S0)

| Klucz | Klasa | Sprawa | Powód |
|---|---|---|---|
| I0086 | S1 | `api/app.py` to monolit (`create_app` ok. 4000 linii – 4027 w `c4fff77`, bazie podziału; 436 tras) | Fala 2 nie mogła tego zrobić: 7 innych grup edytowało równolegle `api/app.py`. **Zrobione w Etapie 4 (krok B):** 431 z 436 handlerów → `api/routes/` (35 modułów, 47 funkcji `register…`); w `api/app.py` zostało 5 (`/`, `/assets`, `/static`, `/api/v1/health`, `/api/v1/session`). W kroku B, czyli przed podbiciem wersji `0025646`, tabele tras (OWNER 522, CLIENT 513) i OpenAPI były identyczne z bazą. Hash OpenAPI zależy od wersji aplikacji (`FastAPI(..., version=APP_VERSION)` w `api/app.py`), więc w 1.46.1 różni się od bazy; od `af2d3db` stały test podziału porównuje skrót OpenAPI bez `info.version` i osobno sprawdza `info.version` = `APP_VERSION` (§8). Odpowiedzi 285 tras GET (jednorazowa sonda, w tym 42 z parametrami ścieżki; `/api/v1/zones/map` pominięta) identyczne poza polami zależnymi od czasu. Wyjątek: `/api/v1/zones/profiles` dała TIMEOUT 30 s po obu stronach, więc jej treści nie porównano. Metod zapisujących (POST/PUT/DELETE) nie porównywano, a stały test podziału sprawdza tylko GET bez parametrów. |
| I0119 | S1 | Specyfikacja XAUUSD (point/tick 0.01, kontrakt 100) zaszyta jako fallback (zgłoszenie: 25 miejsc). Wyrażenie testu zapadkowego `3977bfb` znajduje 26 literalnych fallbacków w 19 plikach w chwili tego commitu (2026-11-24, w trakcie fali 2). Na końcu fali 2 (`cf5d941`) i w 1.46.1 to samo wyrażenie znajduje 21 w 16 plikach: 5 usunęły I0681/I0687 (`ab090df`, Monte Carlo: 3), I0476 (`c68f3b1`, `quant/adapters.py`) i I0025 (`93cf871`, `scalp/service.py`). Lista `KNOWN` w teście (26 w 19 plikach) działa jako górny limit | Migracja do jednego `symbol_spec` musi być bit w bit z golden A/SH i dotyka ścieżek TP/BE realnych pozycji. Jest tylko test zapadkowy, który pilnuje, żeby liczba fallbacków nie rosła (`3977bfb`). Pozycja zostaje otwarta. |

Poza triażem i falą 2 zostaje jeden znany błąd z bazy, opisany w decision_impact I0752 (tam: „zgłoszony jako osobne zadanie”); w tej
wersji żaden commit go nie zmienia:

| Sprawa | Gdzie | Skutek | Do decyzji |
|---|---|---|---|
| Bramka AI w polityce VETO przepuszcza setup przy przełączeniu wyboru, zanim agent go oceni | `agent/service.py`, `gate_for`: setup CONFIRMED bez oceny (`AI_ASSESSMENT_MISSING` / `AI_ASSESSMENT_RUNNING`) i wiek od potwierdzenia ≥ `agent.ai_wait_seconds` (`config.py`, domyślnie 60 s) → `NOT_REQUIRED`, `AI_NO_VETO_*` | VETO jest domyślne (`agent.gate_policy = VETO`, `agent.required_for_entry = True`). W pierwszej decyzji po przełączeniu wyboru setup potwierdzony dawniej niż 60 s temu nie czeka na ocenę agenta. Dotyczy każdego przełączenia wyboru, także zwolnionych przez I0750/I0752 (§3) | czy po przełączeniu wyboru liczyć okno `ai_wait_seconds` od chwili wyboru (więcej PENDING, zaostrzenie), czy zostawić |

## 6. Komponenty NOT_IMPLEMENTED i NO_SPEC

Źródło: `docs/quant/INVENTORY.json`, pole `code_state`. Zgodnie z zasadą 6 te komponenty są zgłoszone, ale nie implementowane: nie wolno
ich zgadywać z nazwy (triaż, S0 g). `models check` raportuje je jako NO_SPEC / NOT_IMPLEMENTED i nigdy jako „działa”.

| Id | Stan | Nazwa |
|---|---|---|
| `ext:catboost` | NOT_IMPLEMENTED | CatBoost wspomniany w dokumentacji / traceability (M06); brak implementacji i zależności |
| `mm:sdom` | NO_SPEC | SDOm Optimization Engine |
| `mm:quant_momentum` | NO_SPEC | Quant Ultimate Momentum Pro / Quant 2nd Model / Momentum AI Fusion |
| `mm:renko` | NO_SPEC | Renko Regression Forecasting |
| `mm:head_shoulders` | NO_SPEC | Head & Shoulders Structure Detector |
| `mm:data_grabber` | NO_SPEC | Multi-TF Data Grabber Lite |
| `mm:chart_sync` | NO_SPEC | MT5 Multi-Timeframe Chart Synchronization |
| `extind:PAL02M` | NO_SPEC | PAL02M (tożsamość nieustalona) |

Inwentarz ma 7 pozycji NO_SPEC: sześć `mm:*` i `extind:PAL02M`, co zgadza się z `models check` (NO_SPEC 7, §8). Pokrewne pozycje S0 (g)
z fali 2: I0220 (mapowanie pozycji RL_PPO) i I0338 z I0339, I0340 (trening, rejestr artefaktów i źródło kandydatów rankera
dt-ranker).

## 7. Etap 4 – obszary

Szczegóły: `docs/arch146/ETAP4_KONSOLIDACJA.md` (z równoległej gałęzi dokumentacji Etapu 5, commit `a07b1c4`, scalonej w
`4c0dcb1`). Golden w każdym obszarze jest identyczny względem `final_wave_cf5d941`
(`replay_A_strategies`, `replay_B_pack_summary`, `replay_B_pack_report`).

Kolumny „Wpisy `moved`” i „Wpisy `not_done`” to liczby wpisów w wynikach obszaru. Kilka wpisów `moved` to uwagi typu „bez zmian, już
w Runtime”, a nie przeniesienia.

| Obszar | Commity | Wpisy `moved` | Wpisy `not_done` | Zrobione (skrót) | Not_done (skrót) |
|---|---|---|---|---|---|
| Koszty | 10 | 7 | 6 | Jeden resolver `costs/` (PMW-COSTS-1): 6 torów decyzyjnych (`costs.TRACKS`: ACTIVE, EVALUATION_ACTIVE, SH, EVALUATION_SH, SCALP, QUANT_LABEL); `costs.POLICIES` tylko do odczytu; inwentarz `costs.OUTSIDE_RESOLVER` (17 miejsc z powodem) | etykiety ML / trainhub / extind, słownik replay scalp i tor SH poza resolverem; flaga O7 / D2(b) `costs.unified_v2` nie dodana (nowy klucz config) |
| Cechy i ledgery | 5 | 0 | 4 | `features/schemas.py` – rejestr schematów z odciskiem wyjścia buildera i strażnikiem pokrycia; `ledgers/view.py` (PMW-LEDGER-VIEW-1) – widok wszystkich magazynów | odcisk w manifestach artefaktów nie jest podłączony (formaty `data/`); buildery rodzin statystycznych bez etykiety schematu |
| Trening (blokady, DatasetRef, promocja) | 3 | 14 | 10 | `masterquo/locks.py` (PMW-LOCKS-1, liść L0): jedna usługa blokad treningu, eksportu, rejestrów i zadań; `contracts/promotion.py` (D6) i `contracts/dataset_ref.py` (I0064) z shimami | brak nowej wyłączności tam, gdzie jej nie było; DatasetRef bez Legacy ML / MetaModelu / SDformer / Granite; D6 krok 1 tylko w ML |
| Producenci | 4 | 11 | 6 | `quant/ids.PRODUCERS` jedynym źródłem id (126 id); inwentarz Quant, katalog modeli, macierz SH i inwentarz MM jako widoki | pełne PRODUCERS z adapterami stanu/użycia; kopie list id w obszarach chronionych |
| Cykl i martwy kod | 3 | 4 | 6 | `TFView` → `indicators/view.py`, `analysis` nie importuje `strategies`; baseline krawędzi w górę 63 → 60 w obszarze (po scaleniu z pozostałymi obszarami fazy 1, `280b6f1`: 50, tyle jest w 1.46.1); strażniki martwego kodu backendu (AST) i frontendu | przechodnia ścieżka przez importy leniwe zostaje; stos wykresów 1.29–1.36 (1706 linii w 1.46.1; 1711 przed usunięciem `STATUS_PL` w `79e3749`) nieosiągalny, ale nieusunięty (decyzja właściciela) |
| DQ | 4 | 14 | 7 | Rdzeń kontroli jakości danych w `data/quality.py` (PMW-DQ-CORE-1); Quant snapshot QC, raporty marketdata, eksport prognoz, Kronos/TSFM, Monte Carlo na wspólnych prymitywach | deduplikacja z rewizjami (różne definicje kopii), `mm/data.quality` (numpy), kontrole wewnątrz algorytmów wskaźników |
| Composition root | 2 | 9 | 7 | Usługi warstwy HTTP buduje `runtime.py` (`rt.api_services`: security, procesy treningu, NSS, presety, silnik wskaźników) | Studio i CLI to osobne procesy; OwnerLicenses zostaje w `owner_routes` (edycja OWNER) |
| Routery API | 6 | 8 | 3 | `api/app.py` → `api/routes/<domena>.py` (431 z 436 handlerów, 35 modułów, 47 funkcji `register…`; 5 tras zostaje w `api/app.py`), `api/schemas.py`, re-eksport nazw z `masterquo.api.app` | ścieżka pliku `lab:M42_trade_pad` w `quant/ids.EXTRA_PRODUCERS` wskazuje jeszcze `api/app.py`; stały test podziału sprawdza tylko GET bez parametrów |
| **Razem** | **37** | **67** | **49** | | |

Kolumna „Commity” liczy commity z list `commits` obszarów. W `git log` jest 47 commitów „Etap 4” (bez `0dabc99` z fali 2b): 37 z
obszarów, 7 scaleń (`bf19cad`, `282266f`, `949f00c`, `666d146`, `72ea1d7`, `280b6f1`, `082575f`), 2 poprawki recenzji po scaleniu
spoza obszarów, obie zmieniające kod, i 1 poprawka testu z Etapu 5:
- `505f75a` – kategoria RULE tylko z rolami (`modelhub/catalog.py`), strażnik martwego kodu pominięty w paczce klienta, stałe
  przypadki geometrii eksportu (testy);
- `23cdfb2` – migawka Runtime pomijana w edycji KLIENTA, `wf32_routes` ładuje runtime tylko przy `api_services` (`api/wf32_routes.py`);
- `af2d3db` – test podziału API porównuje skrót OpenAPI bez `info.version` (po podbiciu wersji do 1.46.1); tylko `tests/` (§8).

## 8. Wyniki kontroli (z CHECKS.md)

Źródło: `CHECKS.md` w stanie końcowym. Akapit o środowisku, tabela (22 wiersze w tej samej kolejności) i akapit NIEZWERYFIKOWANY pod
nią są jego kopią. Jedyna zmiana zapisu: w wierszu „Poprawka CLI” ujęto w znaczniki kodu `__main__.py` i `<root>/.env`, bo Markdown
pokazałby `__main__` jako pogrubione „main”, a `<root>` potraktowałby jak znacznik HTML i ukrył. Niczego spoza `CHECKS.md` nie
dopisano do tych trzech części; uzupełnienia z zapisów przebiegów i z plików są osobno, w „Uzupełnieniach spoza CHECKS.md”.

Środowisko: kontener Linux (Python 3.13.18 /home/user/venv), symulator MT5 (FakeMT5), brak terminala MT5 / Windows, brak klucza
Anthropic. Dziś sobota – symulator zamknięty w weekend, dlatego kontrole z rynkiem z MQ_FAKE_MARKET_ALWAYS_OPEN=1 (opisane w narzędziach).

| Kontrola | Polecenie | Wynik |
|---|---|---|
| Pełne testy offline (stan po Etapie 4 faza 1, 505f75a) | `python tools/run_tests.py` | 3864 testy, 0 porażek, 33 pominięte, lint OK („WSZYSTKIE TESTY OFFLINE ZALICZONE”) |
| Golden replay po fazie 1 (280b6f1) i fazie 2 (082575f) | `tools/golden_run.py replay` + `compare` z final_wave_cf5d941 | identyczne (replay_A_strategies, replay_B_pack_summary, replay_B_pack_report) |
| Testy API + strażniki po fazie 2 | celowane (test_arch146_e4_*, architecture, tools_cli, platform_misc, platform_api, wf32) | 194 OK |
| routes_inventory | `python tools/routes_inventory.py --check` | ZGODNE (522 trasy OWNER, 513 CLIENT) |
| doctor | `python -m masterquo doctor` (tymczasowy katalog danych) | BRAK BŁĘDÓW KRYTYCZNYCH; UWAGI środowiskowe: Linux, brak pakietu MetaTrader5 (tylko Windows), brak klucza Anthropic, model Claude nieustawiony |
| quant inventory | `python -m masterquo quant inventory` | 126 komponentów, 126 sklasyfikowanych, z adapterem 58, NOT_APPLICABLE uzasadnione 60, brakujące 0; operacyjnie gotowe 0, zwalidowane 0 (świeża instalacja bez treningu – poprawny stan) |
| migration_check (1.46.0 → 1.46.1) | `MQ_FAKE_MARKET_ALWAYS_OPEN=1 python tools/migration_check.py --old-ref ee5888a` | **na 1.46.1 (HEAD f13e278, log scratchpad/migration_check_1461.log): 13/13 PASS** – „1.46.1 startuje na kopii danych 1.46.0 – 1.46.1”, stan bez sekcji licencji, konfiguracja zachowana (aktywa, mapowanie, port), strefy z 1.46.0 odtworzone, API licencji usunięte (404), migracje bazy 27 → 29 zachowane, powrót: 1.46.0 działa na kopii zapasowej i na danych po 1.46.1 z przywróconą config.v1.bak.json. Wcześniejszy przebieg (09:00, log scratchpad/migration_check.log, przed podbiciem wersji 0025646) był 1.46.0 → 1.46.0 (13/13 PASS) – wcześniejsze brzmienie tego wiersza („1.46.1 startuje”) było błędne i zostało zastąpione |
| check_requirements_win | `python tools/check_requirements_win.py` | OK (wszystkie pliki requirements, cp312 i cp313) |
| Go (desktop) | `go vet ./...`, `go test ./...` | OK |
| Frontend | `npx tsc --noEmit`, `npm run build` (vite) | OK; frontend/dist przebudowany i zacommitowany |
| integration_matrix | `python tools/integration_matrix.py --check` | 28/37 – brakujące to wyłącznie strony/testy UI 1.33 usunięte przy przebudowie interfejsu 1.42 (macierz archiwalna, opisane w narzędziu) |
| models check (smoke + live 60 s, środowiska modeli i oficjalne wagi) | `python -m masterquo models check --smoke --live 60` (env_all.sh) | **końcowy (eb3d217): DZIAŁA 115, NIEZWERYFIKOWANY 3, NO_SPEC 7, NOT_IMPLEMENTED 1, BŁĄD 0** (docs/arch146/etap5/models_check_smoke_live.json/.md). Wcześniejsze przebiegi wykryły 2 błędy samego narzędzia smoke (nie modeli): analysis:montecarlo – smoke sprzed wariantu opisowego D11 (bd0d842); lab:TREE – `float(p or -1)` traktował raw_score 0.0 jak brak (33a18bc, test TestSmokeZeroIsAValue) |
| Pełne testy + `--legacy` na 1.46.1 (eb3d217) | `python tools/run_tests.py --legacy` | główny zestaw 3896 testów: 1 porażka – skrót OpenAPI z numerem wersji w migawce bazy (podbicie 1.46.0→1.46.1; test poprawiony af2d3db: skrót bez info.version + osobno wersja == APP_VERSION) i 1 błąd kolizji portu 8781 (równoległy przebieg paczki – mój błąd organizacji; po poprawce oba moduły 23/23 OK osobno); lint OK; legacy: OPERATIONAL 85/85, MACRO_GUARD 287/287, M04N 96/96, OFFLINE 47/48 – jedyny błąd `vendor/legacy_core/BRIDGE_TESTS.py::test_40` importuje `tkinter` (brak w Pythonie tego Linuksa) – identycznie jak w Etapie 0, kod `vendor/` bez zmian |
| Testy offline w rozpakowanej paczce OWNER (bez .git) | `python tools/run_tests.py` w Apollo23_1_46_1.zip | przed poprawką: 3899 testów, 3 porażki + 4 błędy – wszystkie: pliki tylko z repozytorium (tools/research/, archive/, update_charts/, `git ls-files`); po poprawce (6c6409e, 8b88291 – wspólne warunki pominięcia w tests/_env.py: CLIENT_EDITION, OWNER_FILES, GIT_REPO, repo_only; paczka zbudowana z 8b88291): **3900 testów, 0 porażek, 0 błędów, 60 pominiętych** (+8 pominięć: 4 tools/research, 2 git, 1 archive, 1 update_charts), lint OK, „WSZYSTKIE TESTY OFFLINE ZALICZONE” |
| Testy offline w rozpakowanej paczce KLIENTA (bez .git, bez plików OWNER, licencja zablokowana) | `python tools/run_tests.py` w Apollo23_KLIENT_1_46_1.zip | przed poprawką: 3862 testy, 27 porażek + 34 błędy (deterministyczne – drugi osobny przebieg identyczny): API klienta bez licencji odpowiada 402 (zamierzone), brak plików OWNER, brak plików repozytorium; ten sam problem miała paczka klienta 1.46.0 (run_tests nie znał edycji klienta); klasyfikacja 61 unikalnych porażek: 33 edycja KLIENTA bez licencji (402 z Guard api/app.py, silnik czeka na aktywację runtime.py, ekran licencji LicenseGate.tsx), 20 brak plików OWNER_ONLY, 7 pliki tylko z repozytorium, **1 prawdziwy błąd** – nieudany setUp TestExecuteRouteSignalsPaper zostawiał działające wątki mt5-bridge / mt5-worker, które zawyżały tracemalloc w test_streaming_memory_bounded (85 MB przy limicie ~34 MB; poprawka 8b88291: addCleanup + test regresji); po poprawce (paczka z 8b88291): **3862 testy, 0 porażek, 0 błędów, 119 pominiętych**, lint OK, „WSZYSTKIE TESTY OFFLINE ZALICZONE”; recenzja niezależna: 0 uwag blokujących/poważnych, 4 drobne – wprowadzone w 372a72c (zabezpieczenia Guard, kontrakt tras EXECUTION I0113 i redakcja klucza biegną także w paczce klienta). Kod produkcyjny, LIVE, licencja, Guard i edycje bez zmian (diff tylko tests/) |
| Repozytorium po poprawkach testów paczek (8b88291) | `python tools/run_tests.py` | 3900 testów, 0 porażek, 33 pominięte – lista pominiętych identyczna jak przed zmianą (33 = 33); lint OK; ruff na zmienionych plikach 54 → 53 uwagi, 0 nowych; po uwagach recenzji (372a72c) celowane moduły test_app_process, test_arch146_w2_tools_cli, test_audit_146_d_misc_5: 58 testów OK |
| Poprawka CLI: .env w podpoleceniach sh, mm, montecarlo, families (15ae875) | celowane + `python tools/run_tests.py` (worktree) | Błąd wykryty przy weryfikacji raportu: te 4 gałęzie `__main__.py` nie wołały _load_dotenv() – przy MASTERQUO_DATA_DIR w `<root>/.env` launchery 31_MONTE_CARLO_WALIDACJA.bat, 35_RODZINY_MODELI.bat, 44_MASTERMODELS_NATIVE.bat pracowały w domyślnym folderze danych zamiast w folderze bota. „models” celowo bez .env (check ustawia własny tymczasowy MASTERQUO_DATA_DIR; przy --live Runtime demo używa prawdziwego SecretStore – klucz Anthropic z .env oznaczałby płatne wywołania agenta). Test regresji TestDotenvInSubcommands: przed poprawką 8 porażek, po poprawce OK; pełny zestaw 3905 testów, 0 porażek, 33 pominięte, lint OK; niezależna recenzja: 0 uwag. Decyzje handlowe, LIVE, nazwy poleceń i launchery bez zmian |
| Golden replay na HEAD 15ae875 | `tools/golden_run.py replay` + `compare` z final_wave_cf5d941 | identyczne (replay_A_strategies, replay_B_pack_summary, replay_B_pack_report) |
| Paczki wydania 1.46.1 – drugi komplet (z 15ae875, commit 309c5a7; zastąpiony kompletem końcowym – Uzupełnienie 9) | `tools/build_release.py`, `--edition client`, `tools/build_desktop.py`, `--edition client` | 4 paczki, każda „weryfikacja OK (ścieżki, manifest, sekrety, plik .sha256)”: Apollo23_1_46_1.zip (1827 plików, 74 972 650 B, SHA256 0849f0a7951c8c029887b1cf06addf34aec7885fe61293eaa5cd0dbf0bf741b2), Apollo23_KLIENT_1_46_1.zip (1820 plików, 74 939 209 B, 8924c023886d1947d090e2e2781ecda067c335e17c42d79479b92454763febc2), Apollo23_DESKTOP_1_46_1.zip (2896 plików, 95 390 772 B, 32f5f1e2492595ca2fd45b3ae3091dbb47d59b7c67a60cc160d289d6b78d8cb2), Apollo23_DESKTOP_KLIENT_1_46_1.zip (2889 plików, 95 357 002 B, bc4bcb7dbc0948066c4ddf2e4b9a6d1a9f4b3e2b4a229d8918e97ad167768ac9). Liczba plików paczek DESKTOP = wpisy MANIFEST_DESKTOP_SHA256.txt (bez wiersza nagłówka; sam plik manifestu nie jest wpisany). Zasoby exe (desktop/rsrc_windows_amd64.syso, wersja 1.46.1.0) odświeżone przez go-winres przy pierwszej budowie (e0d2e85). Pierwszy komplet ZIP-ów 1.46.1 (z 372a72c, commit f13e278: aa3cf684…, c2e78c65…, de1764ec…, 2e6c290d…) zastąpiony po poprawce .env w CLI |
| verify_release | `python tools/verify_release.py --all` | OK dla wszystkich 4 paczek 1.46.1 z 15ae875 (paczka klienta: bez plików OWNER_ONLY, ze znacznikiem licensing/_edition.py) |
| Testy offline w rozpakowanych paczkach wydania 1.46.1 (pierwszy komplet ZIP-ów z 372a72c, bez .git, po kolei) | `PMW_BOOTSTRAP=0 python tools/run_tests.py` w Apollo23_1_46_1.zip, potem w Apollo23_KLIENT_1_46_1.zip | **OWNER: 3902 testy, 0 porażek, 0 błędów, 60 pominiętych; KLIENT: 3864 testy, 0 porażek, 0 błędów, 118 pominiętych**; oba „WSZYSTKIE TESTY OFFLINE ZALICZONE”, lint OK; w paczce KLIENTA biegną (i przechodzą) test_02_security (Guard: 401/421/403), TestExecutionRoutesGuarded (I0113, atrapa edycji CLIENT) i TestExportRedactsOwnerKey; przełączanie trybu po autoryzacji pominięte (402 bez licencji – zamierzone) |
| Testy offline w rozpakowanych paczkach 1.46.1 – drugi komplet (ZIP-y z 15ae875, bez .git, po kolei) | `PMW_BOOTSTRAP=0 python tools/run_tests.py` w Apollo23_1_46_1.zip, potem w Apollo23_KLIENT_1_46_1.zip | **OWNER: 3905 testów, 0 porażek, 0 błędów, 60 pominiętych; KLIENT: 3867 testów, 0 porażek, 0 błędów, 118 pominiętych**; oba „WSZYSTKIE TESTY OFFLINE ZALICZONE”, lint OK; w obu paczkach biegnie (i przechodzi) nowy TestDotenvInSubcommands (3 testy) |

NIEZWERYFIKOWANY (nie da się tutaj): agent:claude (brak klucza Anthropic – kontrakt sprawdzony, wywołanie API nie), extind:IQ_GOLD_GANN i
extind:IQ_STAR_LINES (natywne wskaźniki MQL5 Market – tylko terminal MT5 na Windows z licencją; sprawdzona strona bota na kopercie
syntetycznej). Względem Etapu 3: BŁĄD → DZIAŁA: rule:news, family:TS_ARIMA, TS_SARIMAX, VOL_GARCH, MICROSTRUCTURE, KALMAN_LS, BREAKOUT,
SEQ_LSTM, SEQ_GRU, NLP_SENTIMENT; NIEZWERYFIKOWANY → DZIAŁA: kronos:Kronos-small, tsfm:chronos2, granite_ttm, tirex2, quant:tabicl_v2.
„DZIAŁA” = ścieżka techniczna (trening → artefakt → predykcja → kontrakt, ścieżka na żywo) na danych SYNTHETIC_TEST – nie jakość modelu.

### Uzupełnienia spoza CHECKS.md

Każdy punkt podaje swoje źródło.

1. **Które paczki sprawdzają które wiersze** (`CHECKS.md` i `git log`):
   - wyniki „po poprawce” w wierszach „Testy offline w rozpakowanej paczce OWNER / KLIENTA” dotyczą paczek zbudowanych z `8b88291`
     (z tych przebiegów wynikły poprawki testów);
   - pierwszy komplet ZIP-ów wydania zbudowano z `372a72c` (commit `f13e278`). Po poprawce CLI `15ae875` zastąpił go drugi komplet
     (commit `309c5a7`), a ten – komplet końcowy (punkt 9);
   - `git diff --stat f13e278 15ae875` obejmuje tylko `backend/masterquo/__main__.py` (wywołanie `_load_dotenv()` w gałęziach `sh`,
     `mm`, `montecarlo` i `families` w `main()` oraz komentarz przy gałęzi `models`) i `tests/test_arch146_w2_tools_cli.py`.
2. **`migration_check` a kod paczek.** Przebieg 13/13 na 1.46.1 był na HEAD `f13e278` (`migration_check_1461.log`, 17:55).
   Od `15ae875` różni go tylko zmiana z punktu 1. `tools/migration_check.py` uruchamia wyłącznie `masterquo serve --demo` i
   `masterquo stop`, a tych poleceń poprawka nie zmienia: wspólna ścieżka argparse wczytywała `.env` już wcześniej.
3. **Zestaw `gold_candles` w `run_tests` nie biegł w żadnym przebiegu, którego zapis sprawdzono.** `tools/run_tests.py` (`run_candles`)
   uruchamia `tests/gold_candles` osobnym interpreterem `.venv_candles`. Bez niego zapisuje `SKIPPED_NO_CANDLE_ENV`, a wiersz
   „[candles]” wypisuje tylko wtedy, gdy zestaw naprawdę biegnie (także przy przekroczeniu czasu):
   - repozytorium `505f75a` i `eb3d217`: JSON `testy_offline_505f75a.json` i `testy_offline_20261128T123610Z.json` mają
     `gold_candles.status = SKIPPED_NO_CANDLE_ENV`;
   - `15ae875` (`full_run.log`), pierwszy komplet ZIP-ów z `372a72c` (`pkgf_owner_tests.log`, `pkgf_client_tests.log`) i drugi
     komplet z `15ae875` (`pkgf2_owner_tests.log`, `pkgf2_client_tests.log`): zapisy JSON zniknęły razem z katalogami przebiegów. W
     każdym z tych pięciu logów wiersz „[lint] OK” następuje bezpośrednio po „OK (skipped=…)”, a jedyny wiersz z „[candles]” pochodzi
     z atrapy testu `test_candles_timeout_is_reported`;
   - przebiegów z `8b88291` pod tym kątem nie sprawdzano.

   Ścieżkę techniczną `forecast:gold_candles` (trening → artefakt → predykcja → kontrakt, ścieżka na żywo; dane SYNTHETIC_TEST)
   sprawdził `models check` z `.venv_candles` z `env_all.sh`: DZIAŁA (`models_check_smoke_live.json`, `eb3d217`). Zestawu testów
   `tests/gold_candles` to nie zastępuje.
4. **`TestExportRedactsOwnerKey` w paczkach KLIENTA: biegną 2 z 3 testów.** `test_key_header_matches_owner_module` (porównanie z
   `licensing/owner.KEY_HEADER`) jest pominięty, bo paczka klienta nie ma `owner.py` (`pkgf_client_tests.log`,
   `pkgf2_client_tests.log`). W paczkach OWNER biegną 3 z 3 (`pkgf_owner_tests.log`, `pkgf2_owner_tests.log`).
5. **Gałęzie testów edycji KLIENTA z `372a72c`** biegną tylko bez plików OWNER (`OWNER_FILES = False`, `tests/_env.py`). Celowane moduły
   po `372a72c` (wiersz „Repozytorium po poprawkach testów paczek”) biegły w repozytorium, gdzie `licensing/owner.py` jest. Te gałęzie
   wykonały więc dopiero przebiegi rozpakowanych paczek KLIENTA: z pierwszego i z drugiego kompletu ZIP-ów.
6. **Paczki – sprawdzenie plików** (`zipfile` i `sha256sum` na `release/*_1_46_1.zip`, bloby git):
   - wpisy zip: `Apollo23_1_46_1.zip` 1827, `Apollo23_KLIENT_1_46_1.zip` 1820, `Apollo23_DESKTOP_1_46_1.zip` 2897,
     `Apollo23_DESKTOP_KLIENT_1_46_1.zip` 2890. `build_release.py` wypisuje liczbę wszystkich wpisów zip, a `build_desktop.py` liczbę
     wpisów `MANIFEST_DESKTOP_SHA256.txt` (2896 / 2889). Ten plik ma o jeden wiersz więcej (nagłówek), a sam nie jest w nim wpisany;
   - rozmiary i SHA256 drugiego kompletu (z `15ae875`) zgadzają się z `CHECKS.md`, z plikami `.sha256` i z blobami git w `309c5a7`. W tych ZIP-ach
     `backend/masterquo/__main__.py` jest w wersji z `15ae875`, a `desktop/rsrc_windows_amd64.syso` w wersji z `e0d2e85`;
   - zastąpiony pierwszy komplet (bloby git w `f13e278`):
     - `Apollo23_1_46_1.zip` – 74 971 352 B, SHA256 `aa3cf6849915635a4d41aff0ba8c83df7f4f658fd2f43774eaf70802cef8ab1f`;
     - `Apollo23_KLIENT_1_46_1.zip` – 74 937 914 B, SHA256 `c2e78c6590117214dccae7863cb74f0a68655d37e239d135b3054a8bde75f5fe`;
     - `Apollo23_DESKTOP_1_46_1.zip` – 95 389 497 B, SHA256 `de1764ec4ca2831c3ddf12662021d6f6e4521b9d21f288aeeac2d4d20e3c4649`;
     - `Apollo23_DESKTOP_KLIENT_1_46_1.zip` – 95 355 722 B, SHA256
       `2e6c290d7dc1d2bb6203468e9fecc9db12b0e01cf7415d2558b060efeb642f5b`.
7. **Zmiany statusów modeli względem Etapu 3** (tabela główna `ETAP3_MODELE.md` wobec `models_check_smoke_live.json` z `eb3d217`,
   126 id po obu stronach):
   - BŁĄD → DZIAŁA (11): dziesięć wymienionych w `CHECKS.md` oraz `analysis:montecarlo` (w `ETAP3_MODELE.md` BŁĄD – naprawa = D11);
   - NIEZWERYFIKOWANY → DZIAŁA (5): te same co w `CHECKS.md`;
   - NAPRAWIONY → DZIAŁA (4): `flow:markov3`, `mm:ste_flownet_ret`, `research:sdformerflow`, `si:MQ_MINIROCKET_RIDGE_V2`.

   Etap 3 miał DZIAŁA 95 i NAPRAWIONY 4, razem 99. Rachunek: 99 + 11 + 5 = 115. Pozostałe statusy bez zmian.
8. **Launchery w wierszu „Poprawka CLI”** (sprawdzone w plikach `.bat` i w kodzie, §2.9). `44_MASTERMODELS_NATIVE.bat` woła tylko
   `mm export-fixtures` i `mm mathbench-export` z jawnym `--out`; te polecenia nie używają folderu danych (`mm/fixtures.py`,
   `mm/mathbench.py`), więc dla tego launchera poprawka nie zmienia wyniku. Tego samego błędu dotyczyły natomiast opcje 7 i 8 w
   `32_CENTRUM_TRENINGU.bat` (`families list`, `families train-all`), których `CHECKS.md` nie wymienia.
9. **Komplet końcowy paczek 1.46.1** (po weryfikacji raportu; źródło: `git diff`, `pdftotext`, commit `1cb994e`). Paczki z `15ae875`
   miały w środku CHANGELOG sprzed wydania (sekcja „W toku”, wersja opisana jako 1.46.0, bez kroków operacyjnych 1.46.1 i QFENCE), nie
   miały tego raportu, a instrukcje PDF z `docs/` podawały wersję 1.46.0 i nazwy plików `…_1_46_0.zip`. Dlatego:
   - instrukcje PDF przebudowano generatorami (`tools/make_easy_guide.py`, `tools/make_manuals.py`, `tools/make_install_guide.py`) z
     nowymi zrzutami interfejsu 1.46.1 (Playwright, serwer demo w edycji KLIENT, testowa para kluczy, bez edycji tekstu w DOM) – commit
     `1cb994e`; `tests/test_install_guide.py` i `tests/test_audit_146_d_tools_1.py`: 29 testów OK;
   - 4 paczki zbudowano ponownie z commitu zawierającego ten raport. Kod programu jest taki sam jak w `15ae875`: poza `release/` i
     `MANIFEST_SHA256.txt` różnią się tylko `CHANGELOG.md`, `docs/arch146/ETAP5_RAPORT.md` i `docs/Instrukcja_*.pdf`;
   - raport jest w paczce, więc nie może podać jej skrótu ani wyników testów tej paczki. SHA256 końcowych paczek, wynik
     `verify_release --all`, porównanie zawartości ZIP-ów z drugim kompletem (plik po pliku) i wyniki testów offline w rozpakowanych
     paczkach OWNER i KLIENTA są w `release/Apollo23_*_1_46_1.zip.sha256`, w `MANIFEST_SHA256.txt` i w opisie commitu wydania, który
     następuje po tym raporcie.
