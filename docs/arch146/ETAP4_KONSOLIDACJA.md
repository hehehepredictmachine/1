# Etap 4 – konsolidacja architektury (raport, Apollo23 1.46.0 → 1.46.1)

Gałąź `claude/architektura-modele-146`. Baza Etapu 4: `cf5d941` (stan po wszystkich falach napraw; golden bazowy `final_wave_cf5d941`),
początek prac na `e4fd828`. Projekt: `docs/arch146/ETAP2_PROJEKT.md` §1–§6. Zasada nadrzędna: każdy ruch **neutralny** – żadna decyzja
handlowa, liczba, rekord, odpowiedź API ani plik w `data/` się nie zmienia; nowy moduł woła istniejący kod, stara ścieżka importu zostaje
jako alias zgodności. Stan opisany w tym raporcie sprawdzono w kodzie na `42a0fb0` (1.46.1).

**Wynik w liczbach** (policzone narzędziami na 1.46.1):

| Miara | Początek Etapu 4 | Dziś |
|---|---|---|
| pary krawędzi warstw w górę (`tests/data/layer_baseline.json` `count`) | 63 (`e4fd828`, `cf5d941`) | **50** |
| tras w `create_app` w jednej funkcji (`api/app.py`, 4215 linii w `7ba7ab0`) | 436 | 5 w `api/app.py` (201 linii) + 431 w 35 modułach `api/routes/` |
| tras API (OWNER / CLIENT) | 522 / 513 | 522 / 513 (bez zmian – kontrakt) |
| torów kosztów przez jeden resolver | 0 | 6 (`costs.TRACKS`), 17 miejsc jawnie poza (`OUTSIDE_RESOLVER`; inwentarz niepełny – §1) |
| schematów cech z odciskiem wyjścia buildera | 0 | 29 (+ 6 opisanych bez odcisku) |
| magazynów / adapterów w widoku ledgerów (`ledgers/view.py`: `stores()`, `ADAPTERS`, `AUX_ADAPTERS`) | 6 magazynów, 19 adapterów prognoz (fale napraw, bez `AUX_ADAPTERS`) | 15 magazynów, 19 + 11 adapterów |
| id producentów w `quant/ids.PRODUCERS` | – | 126 |

**Golden replay** (`PMW_BOOTSTRAP=0 python tools/golden_run.py replay` + `compare` z `final_wave_cf5d941`; pliki `replay_A_strategies`,
`replay_B_pack_summary`, `replay_B_pack_report`): **identyczne** po każdym obszarze (raporty niżej), po scaleniu fazy 1
(`scratchpad/golden/e4p1_merged/cmp.md`), po scaleniu fazy 2 (`scratchpad/golden/e4p2_merged/cmp.md`) i – powtórzone w Etapie 5 – na
1.46.1 `42a0fb0` (`scratchpad/e5docs/golden_42a0fb0/cmp.md`). Ścieżki raportów są w katalogu roboczym orkiestratora (scratchpad sesji),
nie w repozytorium.

## Kolejność scalania

| Scalenie | Obszar | Commity obszaru |
|---|---|---|
| `bf19cad` | DQ | `4131569`, `c349b22`, `e3dcee3`, `b3095cc` |
| `282266f` | koszty | `b57caa7`, `b586433`, `877116f`, `1ca948a`, `948972b`, `c41fbd1`, `2fd518b`, `58fdea9`, `fb45a97`, `417c70b` |
| `949f00c` | cechy + ledgery | `2923947`, `81bd248`, `ea83e07`, `4ea6e0a`, `587c4df` |
| `666d146` | trening | `9feac27`, `034d05e`, `f3bbea2` |
| `72ea1d7` | producenci | `1b203a3`, `834beeb`, `f60d6ba`, `21c87c3` |
| `280b6f1` | cykl `analysis↔strategies` + martwy kod | `e56a706`, `709dd2c`, `79e3749` |
| `505f75a` | poprawki recenzji po scaleniu fazy 1 | – |
| `082575f` | faza 2: composition root + routery API | `3dc336e`, `7ba7ab0` (krok A); `c4fff77`, `cef74ea`, `3633ed8`, `b2012df`, `4d1038b`, `857198e` (krok B) |
| `23cdfb2` | poprawki recenzji fazy 2 | – |

Każdy obszar przeszedł niezależną recenzję (wynik `ok`, bez uwag blokujących i poważnych na końcu); drobne uwagi, które zostały, są przy
obszarach; najważniejsze zebrano w §11.

## 1. Koszty – `costs/` PMW-COSTS-1

**Przeniesiono** (stary → nowy, shim):
* `risk/costs.commission_from_history`, `resolve_commission`, stałe `DEAL_ENTRY_*` / `DEAL_TYPE_*` → `costs/commission.py`; `risk/costs.py`
  re-eksportuje te same obiekty (`risk/costs.py:16-17`);
* tor ACTIVE – wzór `COST_STRESS` w `risk/engine.evaluate` → `costs.resolver.resolve` przez `risk/costs.active_cost_per_lot`
  (`risk/costs.py:36`, `risk/engine.py:136`);
* tor SH – krok 7 `sh/setup.evaluate` (`round_trip_price`, `sh/setup.py:248`) i strata na lot w `sh/risk.evaluate` → `costs.resolve`,
  `costs.sizing_loss_per_lot`;
* tor SCALP – `scalp/service.commission_price` → `costs.commission_price_side` (stara funkcja zostaje jako opakowanie,
  `scalp/service.py:747`); wzory `extra` / `extra0` bramki ekonomicznej → `scalp/strategy.cost_extra` (`scalp/strategy.py:590-598`);
* tory oceny SHADOW – `evaluation/service._active_cost` (EVALUATION_ACTIVE, `evaluation/service.py:160-164`) i `_sh`
  (EVALUATION_SH, `costs.extra_from_round_trip`, `evaluation/service.py:196`);
* tor QUANT_LABEL – `quant/events.spec_from_candidate` (`cost_price`, `be_offset_price`) → `costs.label_cost` / `costs.be_offset`;
* deklaracje: `costs.POLICIES` tylko do odczytu (6 torów, `costs/policy.py:176`) i inwentarz `costs.OUTSIDE_RESOLVER` (17 rekordów
  `CostSite`, `costs/policy.py:214`) – test pilnuje, że znacznik wzoru każdego zadeklarowanego miejsca nadal jest w jego pliku (nie
  pilnuje kompletności – uwagi recenzji niżej).

**Dowód neutralności:** golden identyczny (`scratchpad/e4fix_golden/cmp.md`; recenzja: `scratchpad/review_e4costs_r3/golden/cmp.md`).
Golden nie pokrywa torów ACTIVE / SH setup i sizing / scalp gate / evaluation / quant events, dlatego rozstrzygają testy
`tests/test_arch146_e4_costs.py` (25): porównanie z całymi starymi funkcjami z `git show cf5d941` (N = 300, stałe ziarno), testy miejsc
wywołania na kodzie produkcyjnym (`risk.engine.evaluate`, `sh.setup.evaluate`, `EvaluationService._active_cost`, `spec_from_candidate`)
oraz zamrożone sumy sha256 wyników bazy (`tests/data/arch146_e4_costs_base.json`, `TestFrozenAtBase`) działające także bez git.

**Czego nie zrobiono i dlaczego (not_done):**
* etykiety treningu ML / trainhub / extind (ETAP2 §5) – w `OUTSIDE_RESOLVER` (grupa TRAINING_LABEL: `ml/labels.py`, `trainhub/pipeline.py`,
  `extind/trainer.py`): każda ma własną, wersjonowaną bazę kosztów zapisaną z danymi i własną politykę nieznanej prowizji; to decyzja
  o zakresie – osobny krok (polityka w `POLICIES`, gałąź resolvera, dowód równości na ścieżkach etykiet);
* słownik kosztów replay / wyniku scalp (REPLAY_OUTCOME: `scalp/replay.py`, `scalp/service.py`, `scalp/cli.py`) – arytmetykę dzieli kilka
  linii na słowniku przeliczonym na stronę; przeniesienie tylko w całości;
* tor SH poza resolverem: `sh/replay.py` (zasila `validated_variant`, który może zmienić decyzję LIVE HEDGE na REDUCE / HOLD),
  `sh/service.py` (koszt hedge w decyzji LIVE i prowizja wyniku), `sh/pack/solver.py`, `sh/pack/replay.py`, `sh/train_cli.py`,
  `sh/scenario.py` – inne konwencje; ścieżki LIVE nietknięte;
* wykonanie i kalkulatory: `execution/manual.py`, `execution/paper.py` (LIVE / wykonanie), `lab/edge.py`,
  `strategies/ema_pullback_backtest.py` (bez decyzji);
* **flaga O7 / D2(b) `costs.unified_v2`** (ETAP2 §6 pkt 4) – nie dodana: nowy klucz `config.json` łamie zamrożony kontrakt, a wariant (b)
  w kodzie decyzji da się dowieść tylko jako nieosiągalny, nie jako poprawny; należy do decyzji D2 (z O2, ETAP2 §7). Opis:
  `costs/policy.py:22-28`.

**Uwagi recenzji, które zostały (sprawdzone w kodzie 1.46.1):** inwentarz `OUTSIDE_RESOLVER` nie wymienia producentów `round_trip_price`
zużywanych przez sizing SH spoza `sh/setup` (`sh/pack/engine.py:313` – spread poza kosztem + ograniczenie straty hedge;
`sh/service.basket_setups`, `sh/service.py:489-559` – sam spread, `SPREAD_ONLY`) ani kosztu hedge `sh/replay.py:304`
(`hedge_cost_price=sp + 2 * slip`; wpis `sh/replay.py` w inwentarzu ma inny znacznik – prowizję), `ml/backfill._spread` (`ml/backfill.py:42`),
`ml/features.py:321` (`cost_price` do cech stref) ani nieużywanego w kodzie produkcyjnym `quant/units.CostModel.price_cost_per_unit`
(`quant/units.py:120`; wywołują go tylko testy `tests/test_quant_core.py`). Test inwentarza `test_outside_resolver_inventory_is_current`
(`tests/test_arch146_e4_costs.py:135-153`) sprawdza, że znaczniki zadeklarowanych miejsc są w ich plikach i że 10 plików wskazanych
w poprzedniej recenzji jest na liście (`assertLessEqual(review, …)`, `:151-153`) – nie sprawdza kompletności, więc nowy wzór kosztu w innym
pliku przejdzie test; docstring `costs/policy.py:9-10` („`OUTSIDE_RESOLVER` lists the cost formulas that still compute their own cost”)
przypisuje inwentarzowi kompletność, której nie ma. `POLICIES['SH'].spread_policy = AS_COST` opisuje tylko producenta `sh/setup`; wpis
`sh/replay.py` ma wspólny powód `_R_OUTCOME` (`costs/policy.py:199-202`, `:235-239`), który opisuje słownik scalp. Liczby się nie
zmieniają – dotyczy dokładności deklaracji. Test
`TestFrozenAtBase` jest wrażliwy na zmianę pomocników innych testów i domyślnych ustawień (regeneracja wymaga commitu bazy). Commity
pośrednie `b57caa7`…`fb45a97` mają czerwony `test_arch146_w2_training_ml…test_same_semantics_as_risk_engine` (naprawiony w `417c70b`).

## 2. Cechy i ledgery – `features/schemas.py`, `ledgers/view.py`

**Przeniesiono:** nic (shimy niepotrzebne). Dodano:
* `features/schemas.py` PMW-FEAT-SCHEMAS-1 – 29 schematów (`id`, wersja, właściciel `moduł:funkcja`, lista cech, odcisk sha256 wyjścia
  buildera na zamrożonym syntetycznym fixture PMW-FEAT-FIXTURE-1); pokrycie sprawdza skan AST etykiet w kodzie (`scan_labels()` /
  `uncovered()`, test wymaga `{}`); 6 schematów bez odcisku z powodem (`NOT_REGISTERED`: `KRONOS_OHLCV_TIME_V1`, `TSFM_*`, `BASKET-FEAT-1`,
  `gold-candles-v2.0`, `CLOSE_ONLY`, `MQ_NEWTONIAN_QUOTES_V2`), 1 format modelu (`NOT_FEATURE_SCHEMAS`); etykiety = łańcuch, który niesie
  artefakt (np. `PMW_GRAPH50_V1:1c0ac94e7e25`, alias `PMW_GRAPH50_PORT_V1`);
* `ledgers/view.py` PMW-LEDGER-VIEW-1 – obok 19 adapterów prognoz / wyników `AUX_ADAPTERS` (11): ledger decyzji PMW-ARC-1
  (`decision_records`, `execution_intents`, `risk_reservations`), holdout / próby (`eval_ledger`, `lab_holdout_access`, `lab_trials`),
  pliki (`asge_trials.jsonl`, holdout SI / flow_context, `context_ind` zdarzenia i kalibracja); `DUPLICATE` intencji → `EXCLUDED`,
  wiersze asge przez `apollo.asge._sealed`, odczyt JSONL odporny na urwany znak UTF-8; 15 magazynów w `stores()`.

**Dowód neutralności:** diff tylko w 5 plikach (`features/__init__.py`, `features/schemas.py`, `ledgers/__init__.py`, `ledgers/view.py`,
test); ani `schemas.py`, ani `view.py` nie ma konsumenta w kodzie bota, API, CLI ani tools (sprawdzone: `ledgers.view` i
`features.schemas` nie mają importera w `backend/` ani `tools/` – tylko testy; `tools/cycles.edges()`). Golden identyczny (`scratchpad/e4fix/golden/cmp.md`; recenzja `scratchpad/rev_e4_feat2/golden/cmp.md`); równość
starego (`cf5d941`) i nowego `view.py` – `to_record` 19 adapterów prognoz na 7200 losowych wierszach = 0 różnic – sprawdził jednorazowy
skrypt recenzji (`scratchpad/rev_e4_feat2/eq/eq.py`, ziarno 146), nie test w repozytorium. Stały test `tests/test_arch146_e4_features.py`
(14: `TestFeatureSchemaRegistry`, `TestLedgerViewStores`) – odciski zamrożone i porównywane z bezpośrednim wywołaniem builderów właścicieli,
strażnik pokrycia etykiet, magazyny i adaptery widoku ledgerów na wierszach zapisanych przez writery właścicieli tam, gdzie działają offline
(inaczej zwykłe inserty / format JSONL, `tests/test_arch146_e4_features.py:376-378`); porównania z kodem bazy `cf5d941` w nim nie ma.

**Not_done:**
* odcisk w artefaktach (ETAP2 §4) – `tag()` / `check_manifest()` bez wywołującego (NOT WIRED, `features/schemas.py:28-32`): nowy klucz
  w manifestach i decyzja przy ładowaniu zmieniają pliki w `data/` i ładowanie; plan: addytywny `feature_fingerprint` tylko w nowych
  manifestach, stare = LEGACY, MISMATCH najpierw tylko raportowany;
* buildery bez etykiety schematu (wejścia rodzin modelhub: arima exog / kalendarz, garch, breakout, rl, kalman_ls, pairs, nlp TF-IDF) – poza
  skanem; dopisanie etykiet = nowe id u właścicieli (zmiana artefaktów);
* `gold_candles feature_frame` bez odcisku – działa w `.venv_candles`, a jego `contract_hash` (hash bajtów źródła sprawdzany przy ładowaniu)
  już unieważnia artefakt przy zmianie formuły;
* poza obszarem (zgłoszone, niezmienione): `apollo/asge.TrialLedger.__init__` czyta `asge_trials.jsonl` w trybie tekstowym poza `try` –
  urwany znak UTF-8 w ostatniej linii przerywa start Runtime (`Wf32Services.trials`); widok czyta ten plik odpornie.

**Uwagi recenzji, które zostały:** skan nie widzi G7 SMC Radar (`research/g7.py`: `PMW_G7_SRC_PORT_V2` / `_V1`, kolumny `rm:g7_*` są
wejściem MetaModeli Quant) – brak wpisu w `SCHEMAS` i `NOT_REGISTERED`; `evaluation/service.py` zapisuje `feature_schema=K.VERSION`
(`PMW-EVAL-CONTRACT-1`) – wartość nie-literał, `resolve()` zwraca `None`; `sdformer_runtime/data.py` poza `SCAN_ROOTS`
(`features/schemas.py:839`); filtr instrumentu w `records()` nie zawęża ledgerów bez kolumny instrumentu; docstring `_read_jsonl`
(`ledgers/view.py:494-495`) przypisuje właścicielowi asge pomijanie także linii z urwanym znakiem UTF-8; właściciel pomija tylko linię z błędem JSON
(`apollo/asge.py:181-184`), a urwany znak przerywa jego odczyt poza `try` (`for line in f` w trybie tekstowym, `apollo/asge.py:179-180`).

## 3. Trening – `locks.py` PMW-LOCKS-1, `contracts/promotion.py`, `contracts/dataset_ref.py`

**Przeniesiono:**
* nowy liść L0 `locks.py` – jedna usługa blokad: `train[:<inst>]` RUN_OWNER (`RUNNING.lock` + `RUNNING.lock.lck`), `export[:<inst>]`
  OWNER_HEARTBEAT (`<dane>/locks/pmw_export.lock`, PMW-LOCK-1), `registry:<plik>` OS_FILE, `job:<nazwa>` IN_PROCESS (`locks.py:12-24`);
  wejście usługi `training.core.LOCKS` / `lock_spec` (`training/core.py:127-136`);
* `training/core._pid_alive`, `_proc_start`, `pid_alive_as`, `lock_owner_alive` → `locks.pid_alive`, `proc_start`, `pid_alive_as`,
  `owner_alive` (aliasy w core, `training/core.py:145-148`); `acquire_lock` / `release_lock` / `_lock_guard` → `locks.RunLock` (cienkie
  wrappery, ten sam plik i odpowiedź `BLOKADA_TRENINGU_ZAJETA`);
* `studio/lock.Lock` → `locks.OwnerLock` (podklasa z hakiem żywotności, `studio/lock.py:22`); `studio/settings.export_lock_path` →
  `locks.export_lock_path`; `forecast/export` i `marketdata/export` biorą `locks.export_lock(...)` zamiast blokady Studio;
* `trainhub/registry.reg_lock`, `quant/metamodel._ptr_lock` → `locks.registry_lock` (te same pliki `.lock`, wrappery zostają);
  `ml/service._job_lock` → `locks.job_lock('ml:train:<inst>')`;
* `training/promotion.py` → `contracts/promotion.py`, `training/dataset_ref.py` → `contracts/dataset_ref.py` (stare moduły re-eksportują te
  same obiekty); `ml/service`, `ml/offline`, `trainhub/pipeline`, `trainhub/registry`, `modelhub/families/run` importują z `contracts/`.

**Dowód neutralności:** golden identyczny po każdym commicie z logiką (`scratchpad/e4tr/g1/cmp.md`, `scratchpad/e4tr/g2/cmp.md`; kontrola
na niezmienionym `cf5d941`: `scratchpad/e4tr/g0/cmp.md`); `tests/test_arch146_e4_training.py` (22) porównuje zamrożone kopie kodu `cf5d941`
z nowym: 240 sekwencji `RUNNING.lock` (3 implementacje), 240 sekwencji PMW-LOCK-1 z podstawionym zegarem, > 2000 przypadków tożsamości
procesu, 144 kombinacje polityki D6, 240 manifestów i 240 katalogów DatasetRef. Warstwy: −10 par w górę (lista w §9).

**Not_done:**
* implementacja usługi jest w liściu L0 `locks.py`, nie w `training/core.py` (L5) – inaczej `marketdata/export` (L1) i `forecast/export` (L4)
  dostałyby nowe krawędzie w górę do `training.core`;
* `train:<inst>` / `export:<inst>` nie dzielą pliku per instrument – dziś jeden runner i jeden eksport MT5 naraz (podział zmieniłby zachowanie);
* nie dodano wyłączności tam, gdzie jej nie ma (zmiana zachowania, osobna decyzja): kolejka TrainHub, `MAX_PARALLEL` i rezerwacja
  rodzina + instrument, `quant train`, a także – uwaga recenzji – 12_ / 17_ `.bat` (`gold_candles_runtime.plan_train` / `scalp_train`), CLI
  TrainHub poza kolejką bota i ML w bocie wobec runnera / `ml-offline` między procesami; ETAP1 trening#6 (jedna wyłączność treningu)
  pozostaje otwarte;
* krawędzie do `training.core` od pomocników budżetu RAM (`limit_child`, `_job_limit`, `ram_budget_mb`, `close_job`) z `ml.service`,
  `quant.service`, `trainhub.jobs` i `modelhub.families.service` (`:320` – `limit_child`) oraz `forecast.export -> training.requirements`,
  `modelhub.smoke.lab -> training.cli` – to nie blokady; przeniesienie do L0 = osobny krok;
* `families/service._alive` nieprzepięte (test podmienia `training.core._pid_alive`) – druga linia tej samej pary
  `modelhub.families.service -> training.core` (`modelhub/families/service.py:844`: `_pid_alive`, tożsamość procesu, alias
  `locks.pid_alive` w `training/core.py:145`), nie pomocnik RAM;
* D6 krok 1 (tylko liczy i loguje) dla pozostałych ścieżek aktywacji (trainhub, rodziny, gold / scalp, lab, mm, MC, MetaModel) – nowe wpisy
  logów łamią neutralność; model TP SH (`sh/train_cli`) daje tę samą odpowiedź co D6, ale nie jest przepięty (obszar chroniony SH);
* DatasetRef bez Legacy ML, MetaModelu Quant, SDformer, Granite i manifestów poszczególnych trenerów runnera (nowe pole = zmiana artefaktów).

**Uwagi recenzji, które zostały:** wskaźniki aktywacji lab / mm / Monte Carlo wołają `RIO.file_lock(RIO.lock_for(...))`, nie
`locks.registry_lock` (ta sama implementacja, bez nazwy usługi); `lock_spec` / `LOCKS` są opisowe – kod produkcyjny importuje
`masterquo.locks` bezpośrednio. Niepoprawione docstringi `locks.py`: lista „Not locks, kept where they are (listed so that the inventory is
complete)” (`locks.py:27-30`) wymienia tylko kolejkę TrainHub, `MAX_PARALLEL` rodzin i `quant train`, bez 12_ / 17_ `.bat`, CLI TrainHub
i ML w bocie wobec runnera; `locks.py:5-7` przypisuje usłudze („Each of them is now ONE of the mechanisms below … The old places are thin
wrappers”) także blokady wskaźników lab / mm / Monte Carlo, które wołają `registry_io.file_lock` bezpośrednio (`lab/protocol.py:372`,
`:396`, `mm/artifacts.py:126`, `montecarlo/validate.py:342`). Spostrzeżenie poza obszarem: start treningu z panelu sprawdza
właściciela `RUNNING.lock` tylko po pid (zachowawcze `TRAINING_ALREADY_RUNNING` przy ponownie użytym pid).

## 4. Producenci – `quant/ids.PRODUCERS`

**Przeniesiono:**
* `quant/inventory._MM_TOOL` → `quant/ids.MM_MODULES`; id i kategorie usług z `quant/inventory._analysis_rows` → `quant/ids.SERVICES`;
  `ext:catboost` → `quant/ids.NOT_IMPLEMENTED`; `modelhub/catalog._FIXED_CANON` (zadeklarowany dwa razy) → `quant/ids.CATALOG_ROWS` – stałe
  prywatne bez importerów, bez aliasu (komentarze `quant/ids.py:320-325`);
* wyprowadzenie id wiersza SH i modułu MM (kopie w `quant/inventory` i `modelhub/catalog`) → `quant/ids.sh_row_id()`, `mm_module_id()`
  (`quant/ids.py:331-342`); usunięte nieosiągalne gałęzie `catalog._canonical_of`;
* literały: `('chronos2','granite_ttm','tirex2')` w `sh/models.probe` → `quant/ids.TSFM_MODELS` (`quant/ids.py:328`); rodziny DEEP
  w `quant/inventory._family_rows` → atrybut rodziny `RUNTIME == 'DEEP'`; lista reguł w `catalog.build` → role z `sh/models.REGISTRY`;
  `modelhub/families/service.DELEGATED` i `run.delegated()` → `TRAINHUB_FAMILY_ALIASES` + `EVENT_GRU_FAMILY`;
* nowe `quant/ids.PRODUCERS` = 126 id → tabela, która je deklaruje (`quant/ids.py:345-371`; tylko metadane, `_ALIAS_TO` / `resolve()` bez
  zmian); `sh/models`, `modelhub/catalog`, `mm/inventory`, `quant/inventory`, `tools/model_map` opisane jako widoki (model_map z wyjątkiem `CANON`, niżej).

**Dowód neutralności:** golden identyczny dwa razy (`scratchpad/e4prod/golden_c2/cmp.md`, `scratchpad/e4prod/golden_final/cmp.md`); pełny
zrzut widoków (`catalog.build`, macierz SH, inwentarz Quant JSON / MD, `merge_run` MM, mapa modeli, `required_ids`, aliasy, `DELEGATED`)
bajt w bajt równy bazie poza `generated_at` – jednorazowy skrypt (`scratchpad/e4prod/views_base.json` vs `views_final.json`), nie test;
testy `tests/test_arch146_e4_producers.py` (6: stare implementacje z `cf5d941` kontra nowe na ≥ 400 wejściach; `TestViewsIdenticalToBase` –
projekcja tożsamości widoków = baza, bez pełnych tekstów, pomijany bez git) i `tests/test_arch146_architecture.py::TestNoSecondIdSource`.

**Not_done:**
* pełny rekord producenta z ETAP2 §3 (kategoria, środowisko, moduł właściciela, StatusAdapter, UseAdapter, id REQUIRED) – `PRODUCERS` ma
  tylko id i tabelę; `quant/ids` musi zostać modułem bez importów (importuje go ścieżka decyzyjna), a adaptery stanu i użycia to wywołania
  kodu właścicieli – osobny krok; kategorie i środowiska są w `EXTRA_PRODUCERS`, `SERVICES` i nakładkach inwentarza;
* brakujący producenci z ETAP2 §3 / §4 (TiRex-2, TabICL, MetaModel, research – „poza rejestrem” w diagnozie) – nie dopisywani w Etapie 4,
  bo zrobiły to fale napraw; obszar tylko potwierdził: `tsfm:tirex2` w `ALIASES` (I0206, `quant/ids.py:53-55`), `quant:tabicl_v2`
  w `EXTRA_PRODUCERS` (`quant/ids.py:96`), `quant:metamodel` w `SERVICES` (I0529 – właściciel `quant` rozwiązuje się sam,
  `quant/ids.py:178`), `research:graph50`, `research:g7_smc_radar`, `research:sdformerflow` w `EXTRA_PRODUCERS` (`quant/ids.py:117-121`);
  wszystkie są w `PRODUCERS` (126 id);
* kopie list id poza obszarem: `training/pepe_center.py:326-327`, `api/routes/kronos_tsfm.py:149` (`_ts_mid`), `sh/service.py:620` (obszar
  chroniony SH, kolejność ma znaczenie), `mm/service.py:34`, `quant/adapters.py:30` (`SETUP_SCOPED`), `tools/integration_matrix.py:123`;
* niespójność kategorii katalogu (`CAT_FROM_INV`: `MODEL_PRETRAINED` → TRAINABLE vs wiersze SH PRETRAINED) – zmiana odpowiedzi
  `/api/v1/models/catalog`, decyzja o kontrakcie panelu;
* pliki generowane (`docs/quant/INVENTORY.*`, `MAPA_MODELI_I_TRENINGU.*`) nieodświeżane – wyjścia generatorów identyczne z bazą poza
  `generated_at`;
* stały test widoków porównuje tylko projekcję tożsamości: `TestViewsIdenticalToBase` sprawdza id, canonical_id, aliasy, kategorie, źródła,
  stany i oś use z commitem `cf5d941`, a nie pełne teksty (docstring „Scope = the identity projection”,
  `tests/test_arch146_e4_producers.py:239-242`) – celowo, żeby zmiana samego opisu po scaleniu innych obszarów nie dawała fałszywego alarmu;
  bez repozytorium git albo commitu bazy test jest pomijany (`skipTest`, `:244-250`), więc w paczce wydania nic nie sprawdza. Porównanie
  bajt w bajt pełnych widoków było jednorazowym skryptem (wyżej); świadoma zmiana id albo kategorii producenta wymaga przesunięcia
  `BASE_COMMIT`.

**Uwagi recenzji, które zostały:** `tools/model_map.CANON` (`tools/model_map.py:180-183`) i reguły `LAB_` / `TH_` w `_canon`
(`tools/model_map.py:188-195`) to wciąż tabela nazwa → id kanoniczne poza `quant/ids` (nakładka kluczowana starymi id; `quant/ids.resolve`
nie zna żadnego z 11 kluczy `CANON`); reguła AST `test_no_second_alias_table` przepuszcza słownik z kluczem nieznanym `quant/ids`,
a sprawdzanie literalnych krotek / list / zbiorów obejmuje tylko `VIEW_MODULES` (8 plików, `tests/test_arch146_architecture.py:98-100`)
i wymaga, by wszystkie elementy były nazwami producentów znanymi `quant/ids.resolve` (bez `:`; `tests/test_arch146_architecture.py:210-213`) –
lista z jednym obcym elementem przejdzie; `TestViewsIdenticalToBase` jest przypięty do `BASE_COMMIT = "cf5d941"` (`tests/test_arch146_e4_producers.py:30`)
– każda świadoma zmiana widoku wymaga przesunięcia bazy. Opis w kodzie niepoprawiony: docstring `quant/ids.py:20-22`
(„none of them declares an id of its own”), komentarz `quant/ids.py:307` („overlay keyed by canonical ids”) i docstring `TestNoSecondIdSource` (`tests/test_arch146_architecture.py:119`)
nadal zaliczają `tools/model_map` do widoków bez własnych id, wbrew `CANON` (`tools/model_map.py:180-195`). Usunięte w `505f75a`: kategoria
RULE tylko dla wierszy z rolami (`modelhub/catalog.py:219`).

## 5. Cykl `analysis↔strategies` i martwy kod

**Przeniesiono:**
* `strategies/base.TFView` → `indicators/view.TFView` bajt w bajt; `strategies.base.TFView is indicators.view.TFView`
  (`strategies/base.py:21-22`);
* `zones/hlze.py`, `zones/market.py`, `markets/analysis.py`: import `strategies.indicators` → `indicators.series` (te same obiekty funkcji co
  shim `strategies/indicators.py`, I0076), `hlze.consolidation_levels`: `TFView` z `indicators.view`;
* martwy kod backendu: usunięte `ProcessRegistry.unregister` (komentarz `procs.py:43`) i `kronos_tsfm._exc` (0 odwołań, także przez
  `getattr`); strażnik AST w CI `TestNoDeadDefinitions` (lista `ALLOW` z powodami, `tests/test_arch146_e4_cycles_dead.py:229`);
* martwy kod frontendu: usunięte eksporty `GROUPS`, `hsvToRgb`, `rgbToHsl`, `rgbToHsv`, `STATUS_PL`; strażnik `TestFrontendNoDeadExports`;
  pozycje #5 (I0112, OTC) i #7 (I0114) były zrobione przez fale napraw – potwierdzone testem `TestRetiredOtcCodeReconfirmed`.

**Dowód neutralności:** golden identyczny (`scratchpad/e4cd/golden_c1/cmp.md`, `scratchpad/e4cd/golden_final/cmp.md`); test w pliku
porównuje oryginalne ciało `TFView` z przeniesioną klasą na 240 losowych zestawach barów; jednorazowy skrypt: 300 przypadków `TFView`,
900 wywołań wskaźników ze stref i rynków, 100 wywołań `analysis.range_m5.detect` – wyniki bazy i worktree bajtowo równe; `vite build`
przed i po – bundle bajtowo ten sam. Warstwy: 63 → 60 w obszarze (−4 pary, +1 płytsza).

**Not_done:**
* cykl jest zerwany na importach modułowych, ale droga przechodnia przez importy leniwe zostaje (dziś jedna składowa 46 z 75 komponentów,
  m.in. `indicators.avwap -> lab.context_ind.smc`, `indicators.smoothing -> lab.flow_context.ma`) – moduły laboratorium z `pickle`
  (`context_ind/buffers.py`, `lab/protocol.py`) nieprzeniesione;
* pary L0 / L1 → L3 `strategies` (uwaga recenzji: opis commita `e56a706` „L1/L2 bez importu strategies” dotyczy tylko wskaźników i `TFView`):
  `markets.signals -> strategies.adapter`, `-> strategies.registry` (skaner uruchamia strategie), `prefs -> strategies.registry`,
  `config -> strategies.ids` (walidacja id); oraz `markets.analysis -> engine.volzones` – wymagają liści L0 albo portów;
* nieosiągalny stos wykresów 1.29–1.36 frontendu (`components/ChartPanel.tsx`, `components/ChartSettings.tsx`, `chartprefs.ts`,
  `chartview.ts`, `zones.ts`, `features/pmw133/overlays.tsx`, `features/pmw133/usePoll.ts` – dziś 1706 linii) – status UDOKUMENTOWANE
  w audycie 1.45, czytają go testy fal napraw i `tools/integration_matrix.py`; decyzja właściciela;
* `frontend/dist` – przebudowany przy wydaniu 1.46.1 (`42a0fb0`); zacommitowany `MANIFEST_SHA256.txt` jest wciąż z 1.46.0 (nagłówek
  `MANIFEST_SHA256.txt:1`, ostatni commit pliku `ee5888a`) i wymienia usunięte `backend/masterquo/baskets/otc.py` i `payoff.py`
  (`MANIFEST_SHA256.txt:207-208`; plików nie ma w `backend/masterquo/baskets/`) – odświeży go dopiero `tools/build_release.py` przy budowie
  paczek 1.46.1 (na tym stanie gałęzi jeszcze niezbudowanych);
* `InstrumentSpec.quantize_price` (0 wywołań) zostaje świadomie na liście `ALLOW` strażnika `TestNoDeadDefinitions`
  (`tests/test_arch146_e4_cycles_dead.py:232-233`; I0053 – `quant/units` to biblioteka badawcza, `PRODUCTION_API = binary_ev`);
* endpointów API nie usunięto: 4 trasy `/api/v1/baskets/otc*` (`GET /otc`, `PUT /otc/meta`, `POST /otc/ticks`, `POST /otc/payoff`,
  klasa INTERNAL w `docs/arch146/routes_inventory.json`) zostają jako kontrakt publiczny (odpowiedź 410 / RETIRED); pilnuje ich
  `TestRetiredOtcCodeReconfirmed.test_historical_labels_and_endpoints_kept` (obecność w `routes_inventory.json`,
  `tests/test_arch146_e4_cycles_dead.py:401-403`);
* reszta uwagi recenzji o korpusie skanu (poprawka `505f75a` objęła tylko pominięcie testu w paczce klienta): korpus
  `TestNoDeadDefinitions` obejmuje `frog_wizard_bot/` (`CORPUS_DIRS`, `tests/test_arch146_e4_cycles_dead.py:218`), którego nie ma
  w żadnej paczce (`tools/build_release.py:93` go pomija) – recenzja: „kruche na przyszłość”; niepoprawione.

**Usunięte w `505f75a`:** `TestNoDeadDefinitions` pomijany w paczce klienta (znacznik `licensing/_edition.py` – brak plików OWNER_ONLY dawał
3 fałszywe trafienia).

## 6. Jakość danych – rdzeń PMW-DQ-CORE-1 w `data/quality.py`

**Przeniesiono:**
* nowe prymitywy w `data/quality.py` (`data/quality.py:133-220`): `finite_values` (tryby `real` / `number` / `coerce` / `lenient`),
  `prices_positive`, `ohlc_ordered(tol)`, `ohlc_crossed(slack)`, `repeat_count`, `step_back_count`, `gap_pairs`, `weekday_seconds`,
  `weekend_closure`, `is_forming`, `is_stale`, `age_within`; polityka każdego toru w komentarzu `data/quality.py:112-131`;
* `find_gaps` i `classify_gap_series` → `gap_pairs`; ACTIVE `assess` (świeżość notowania) → `age_within`; SH `data_quality` (świeżość
  zamkniętej świecy) → `is_forming` / `is_stale`;
* Quant `snapshot.qc` → `repeat_count`, `step_back_count`, `gap_pairs`, `finite_values(lenient)`, `ohlc_ordered(tol=1e-9)`;
  `quant/snapshot._weekday_seconds` = alias `DQ.weekday_seconds` (`quant/snapshot.py:64`), `_session_break` woła `weekend_closure`
  (`quant/snapshot.py:67`);
* `marketdata/quality.check_rows` / `report`, geometria eksportu `forecast/export._geometry_ok`, wejście Kronos / TSFM
  (`kronos/quality._finite_pos` zostaje i woła rdzeń, `kronos/quality.py:26`), licznik kroków prognozy Kronos, historia Monte Carlo.

**Dowód neutralności:** golden identyczny na stanie każdego z 4 commitów (`scratchpad/e4dq/golden_s1…s4/cmp.md`); testy
`tests/test_arch146_e4_dq.py` (20) porównują każdy tor z poprzednim kodem na losowych seriach z lukami / duplikatami / złą geometrią /
NaN / inf / None / bool / tekstem: ACTIVE 240, SH 400, Quant 500, marketdata 300 + 250, geometria eksportu 3000, Kronos 400 + 3000, MC 250;
test mutacyjny recenzji: 15 z 16 mutantów wykrytych (16. – brak przypadku `o <= 0` – uzupełniony w `505f75a` stałymi przypadkami).

**Not_done:**
* deduplikacja z rewizjami (`kronos/quality`, scalanie chunków `forecast/export`, `marketdata/store.merge`) – trzy różne definicje
  „identycznej kopii” (zaokrąglenie 1e-10, równość krotek, `!=` pole po polu); ujednolicenie zmienia wynik dla NaN;
* `mm/data.quality` (numpy, tolerancja 1e-12) – skalarny rdzeń zmieniłby wydajność, numpy w liściu L1 – do decyzji (obszar SHADOW);
* kontrole wewnątrz wskaźników (`mm/smc_fvg.py:138`, `lab/flow_context/heikin.py:55`, `analytics/double_bottom.py:65`, a także
  `lab/context_ind/vamd.py:53`, `lab/flow_context/stop_distance.py:36`) – to nie bramki DQ, wyjątki dla None / tekstu różnią się od trybów
  rdzenia;
* świeżość świecy formującej ACTIVE (`BARS_NOT_UPDATING`, arytmetyka datetime) i wiek notowania SH (porównanie na `round(..., 2)`) oraz
  `STALE_LAST_BAR` Monte Carlo – `is_stale` na niezaokrąglonych floatach mógłby różnić się na granicy;
* `marketdata/report misaligned_to_tf` – jeden konsument; raport liczy świecę z NaN w `close` jako poprawną geometrię, `check_rows` przy
  imporcie ją odrzuca – wyrównanie = zmiana raportu (decyzja właściciela).

**Uwagi recenzji, które zostały:** `TestNoInlineGeometryLeft` pilnuje tylko 7 przeniesionych plików (nowa kopia gdzie indziej przejdzie);
`qc` buduje `times` z kluczy `t` z góry – teoretyczny `KeyError` dla listy bez `t` (wszyscy wywołujący podają wynik `normalise()`).

## 7. Composition root – `runtime.py` (faza 2, krok A)

**Przeniesiono:**
* `api/app.create_app`: `LocalSecurity(port)` → `runtime.compose_api_services(port)` przez `Runtime.compose_api` (`runtime.py:67-81`,
  `:326-333`; wołane jako pierwsze w `create_app`, `api/app.py:71`; nowy komplet na każde wywołanie jak dotąd) → `rt.api_services.security`,
  `rt.security`; re-eksport `masterquo.api.app.LocalSecurity` (`api/app.py:65`);
* rejestr procesów treningu (`train_procs`, `train_procs_lock`), rejestr zadań NSS (`nss_jobs`), `PresetStore` → `rt.api_services` (te same
  nazwy lokalne w handlerach, np. `api/routes/_shared.py:30`);
* `api/wf32_routes.register`: `IndicatorEngine` + blokada → `rt.api_services.indicator_engine` / `indicator_lock`
  (`api/wf32_routes._indicator_engine`, `api/wf32_routes.py:641-652`);
* atrapa Runtime (MagicMock w testach i `tools/routes_inventory.py`) dostaje komplet z tej samej funkcji (`api/app._api_services`,
  `api/app.py:190-201`);
* potwierdzone bez zmian (już w Runtime): Hyperliquid / Universe, AccountCenter, TrialLedger, ledger, journal, TLG → `rt.wf32_services`
  (I0088, `runtime.py:297-299`); Bootstrap → `rt.bootstrap` (I0092, `runtime.py:301-306`); rejestr procesów → `rt.procs` (I0100,
  `runtime.py:250-251`); warunek D1 bez zmian, dopisany tylko komentarz (`runtime.py:135-138`).

**Dowód neutralności:** golden identyczny (`scratchpad/arch/e4a/golden/cmp.md`; recenzja `scratchpad/rev_e4a/golden/cmp.md`); migawka startu
bazy `505f75a` w `tests/data/arch146_e4_runtime_base.json` (atrybuty usług, typy, kolejność i nazwy 41 wątków startowanych z wątku
głównego – `probe.threads_started_main`, 522 trasy) – po zmianie identyczna (`tests/test_arch146_e4_composition_root.py::TestRuntimeSnapshotVsBase`;
wątki startowane przez wątki usług nie są w migawce, `tests/test_arch146_e4_composition_root.py:70-71`, `:85-86`, not_done niżej); porównanie API baza vs worktree – „IDENTYCZNE (poza
polami zmiennymi w czasie)” (`scratchpad/arch/e4a/api_cmp_krokA.md`): 244 trasy GET; `TestLiveUntouched` – sha i AST `start_mode`,
`live_autobind`, `ModeManager`, `execution/gateway.py`, ścieżek zleceń względem bazy; Guard / CSRF / sesja i licencja jak w bazie.

**Not_done:**
* Studio (`studio/app.py`) – osobny proces z własnym portem i katalogiem danych, z założenia bez Runtime bota; przepięcie wymagałoby
  zbudowania Runtime w procesie Studio (MT5Worker, Database, ModeManager, migracje) – nie ten sam proces, nie neutralne;
* CLI (`__main__` profile / import-iv / export*, quant cli, train-all) – osobne procesy budujące tylko ConfigStore / Database;
  `Runtime(demo=False)` uruchomiłby migracje, naprawę venv, MT5Worker; `serve` i `models check --live` już używają Runtime;
* `OwnerLicenses` w `api/owner_routes.py:12` – plik tylko edycji OWNER; konstrukcja w `runtime.py` (plik paczki klienta) złamałaby
  mechanizm edycji (`verify_release.OWNER_ONLY`);
* stan lokalny tras zostaje w trasach (to nie usługi z konstruktorem): pamięci podręczne `_telemetry_cache` (`api/routes/sh.py:30`) i
  `_ranker` (`api/wf32_routes.py:331`) oraz blokada `_busy` (`api/export_routes.py:18`, jeden eksport naraz);
* `wf32_routes.register` wołane bezpośrednio na Runtime po `create_app` współdzieli silnik wskaźników tamtej aplikacji (w produkcji
  `create_app` jest wołane raz; silnik deterministyczny);
* zastrzeżenie dowodu: liczba 41 to wątki startowane z wątku głównego (kolejność `Thread.start` deterministyczna). Wątki startowane przez
  wątki usług (np. `quant-task_N` z wątku `quant-core`) mają kolejność zależną od czasu, więc test ich nie porównuje; ich posortowaną listę
  wątków żywych po 3 s porównano (baza vs worktree – identyczna) tylko jednorazowo.

**Uwagi recenzji, które zostały:** docstring `ApiServices` mówi „none of them … reads a file” (`runtime.py:55-57`), a `paths.data_dir()`
robi idempotentny `mkdir`; `_api_services` rozpoznaje Runtime przez `isinstance(rt, Runtime)` (`api/app.py:197`) – atrapa
`MagicMock(spec=Runtime)` dostałaby atrapę `LocalSecurity` (dziś żaden test tak nie robi). Usunięte w `23cdfb2`: migawka Runtime pomijana
w edycji KLIENTA; `wf32_routes` importuje `masterquo.runtime` tylko przy `api_services` (docstring opisuje współdzielenie pary).

## 8. Routery API – `api/routes/` (faza 2, krok B)

**Przeniesiono:**
* `api/app.create_app`: 431 z 436 tras (47 ciągłych bloków źródła) → 35 modułów `api/routes/<domena>.py`, 47 funkcji `register(app, ctx)`
  w kolejności `api/routes/__init__.REGISTRATION` (`api/routes/__init__.py:62-110`; komentarze z zakresem linii `create_app` bazy
  `7ba7ab0`); w `api/app.py` zostają Guard, lifespan, `/`, `_index`, `/assets`, `/static`, `/api/v1/health`, `/api/v1/session` oraz montowanie
  `wf32_routes` / `export_routes`; `create_app(rt, port)` – ta sama sygnatura;
* trzy instrukcje używane przed swoim blokiem (`_research`, `nss_jobs`, `_nss_job`) → `api/routes/_shared.define` (dosłownie);
* modele Pydantic → `api/schemas.py`; `SYMBOL_RX` → `api/routes/market.py`, `STUDIO_LAUNCH_WAIT_S` → `api/routes/studio.py`, `MEDIA_SLOTS` /
  `MAX_GIF_BYTES` → `api/routes/appearance.py`; `masterquo.api.app` re-eksportuje każdą nazwę projektu modułu bazy (modele Pydantic,
  stałe, pomocniki, importy pakietu `masterquo`; `api/app.py:20-65`) – usunięto tylko 12 nieużywanych już w `app.py` importów stdlib /
  fastapi / pydantic (`json`, `os`, `re`, `sys`, `time`, `Path`, `Body`, `Query`, `WebSocket`, `WebSocketDisconnect`, `BaseModel`, `Field`;
  opis commita `cef74ea`, `DROPPED_IMPORTS` w `tests/test_arch146_e4_api_split.py:55`);
* strażniki (commit `4d1038b`): I0089 / I0102 (`TestApiUsesPublicServiceInterface._api_files`, `rglob("*.py")`) skanują teraz `api/*.py`
  + `api/routes/*.py`; I0087 (`TestInstrumentSingleSource.test_no_literal_lists_in_group_files`) – `config.py`, `api/app.py`,
  `api/schemas.py`, `api/deps.py`, `api/routes/*.py`, `execution/modes.py` (bez reszty `api/*`: `wf32_routes`, `export_routes`,
  `owner_routes`, `security`, `common`; `tests/test_arch146_w2_platform_api.py:523-528`).

**Dowód neutralności:**
1. migawka tras zamrożona na bazie `7ba7ab0` (`tests/data/arch146_e4_api_routes_base.json`) – dla OWNER (522) i CLIENT (513) uporządkowana
   lista tras (typ, path, methods, name, endpoint, status_code, response_class, response_model, include_in_schema, dependencies),
   `user_middleware`, klucze exception handlerów i `app.openapi()` – po podziale identyczne (`TestRouteTableVsBase`; na 1.46.1 sha
   całego OpenAPI różni się tylko polem `info.version`, §10);
2. przeniesiony kod = baza wg `ast.dump` po normalizacji poziomu importu względnego (`TestMovedCodeIdenticalToBase`); recenzja: 578 funkcji
   (handlery i pomocniki z domknięć), 117 nazw z domknięć wskazuje te same obiekty;
3. odpowiedzi: sonda na Runtime(demo=True) – 285 tras GET, w tym 42 z parametrami ścieżki, statusy identyczne, 25 179 liści JSON, jedyne
   różnice to bieżąca świeca M5 zegara (`scratchpad/arch/e4b/api_cmp_krokB.md`); stały test `TestGetResponsesVsBase` – GET bez parametrów;
4. `python tools/routes_inventory.py` – diff wyłącznie w polu `handler` (431 tras z `api/app.py` na `api/routes/<x>.py`, ta sama nazwa
   funkcji) i `line`; method, path, class, editions, callers bez zmian (`TestRouteInventoryVsBase`); `--check` na 1.46.1 = ZGODNE;
5. golden identyczny (`scratchpad/arch/e4b/golden/cmp.md` dla `cef74ea`, `scratchpad/arch/e4b/golden_fix/cmp.md` dla `857198e`);
6. symulacja paczki klienta (usunięte pliki właściciela + znacznik `licensing/_edition.py`): baza i HEAD – 513 identycznych tras, 402 z Guard
   dla zablokowanej licencji, 403 bez CSRF, żaden moduł owner nie załadowany.

**Not_done:**
* `quant/ids.EXTRA_PRODUCERS['lab:M42_trade_pad']` wskazuje `backend/masterquo/api/app.py`, choć handler `lab_tradepad` jest w
  `api/routes/trading.py` (`quant/ids.py:111-114`, komentarz przy wpisie) – ścieżka należy do widoku porównywanego z bazą w
  `TestViewsIdenticalToBase`; poprawka razem z przesunięciem migawki widoków (nie zrobiona w Etapie 5 – zakres dokumentacji);
* stały test `test_arch146_e4_api_split` sprawdza tylko GET bez parametrów; pełne porównanie z parametrami – jednorazowa sonda (raport wyżej);
* opis commita `cef74ea` (testy, „które czytały tekst api/app.py”, „czytają teraz źródło API” – lista bez strażników I0089 / I0102
  i I0087) jest nieścisły i nie został poprawiony (historii się nie przepisuje): pominął dwa strażniki regresji. Między `cef74ea` a `4d1038b` (commity `cef74ea`, `3633ed8`, `b2012df`)
  `TestApiUsesPublicServiceInterface` (I0089 / I0102) i `TestInstrumentSingleSource.test_no_literal_lists_in_group_files` (I0087)
  przechodziły, choć nie skanowały `api/routes/*.py`, czyli 431 przeniesionych tras; naprawiono to w `4d1038b` (opis commita: „dwa
  strażniki regresji przechodziły, ale nie widziały 436 przeniesionych handlerów”; sprawdzenie mutacją w `api/routes/trading.py`).

**Uwagi recenzji, które zostały:** aliasy stałych w `api/app.py:33-35` służą tylko do importu – `mock.patch.object(api.app, "...")` nie
działa już na handlery (czytają globalne swojego modułu `api/routes/<x>.py`; w repozytorium brak takich użyć). `ETAP2_PROJEKT.md` §3
(linia z drzewem `routes/`) podaje pierwotną sygnaturę `register(app, rt, ctx)`; zaimplementowana to `register(app, ctx)` z `ctx.rt` (opis
stanu krok B w tym samym wpisie).

## 9. Liczba krawędzi warstw: 63 → 50

`tests/data/layer_baseline.json` w `e4fd828` (= `cf5d941`): 63 pary; dziś 50 (`python tools/cycles.py`: „par w górę: 50”, brak nowych
i usuniętych względem baseline).

| Obszar | Usunięte pary | Dodane |
|---|---|---|
| trening | `forecast.dataset_state -> training.core`, `modelhub.families.base -> training.core`, `procs -> training.core`, `forecast.export -> studio.lock`, `marketdata.export -> studio.lock`, `ml.offline -> training.promotion`, `ml.service -> training.promotion`, `modelhub.families.run -> training.dataset_ref`, `trainhub.pipeline -> training.dataset_ref`, `trainhub.registry -> training.dataset_ref` (10) | – |
| cykl + martwy kod | `zones.hlze -> strategies.base`, `zones.hlze -> strategies.indicators`, `zones.market -> strategies.indicators`, `markets.analysis -> strategies.indicators` (4) | `markets.analysis -> indicators.series` (L1→L2 zamiast L1→L3) |
| koszty, cechy + ledgery, producenci, DQ, composition root, routery API | – | – (`costs`, `locks`, `contracts` w L0; `api/routes` w L5 razem z `api`) |

Pozostałe 50 par z kategoriami i uzasadnieniem: `INTEGRATION_MAP.md` §3.

## 10. Testy Etapu 4

| Plik | Testy (metody) | Obszar |
|---|---|---|
| `tests/test_arch146_e4_costs.py` | 25 | koszty |
| `tests/test_arch146_e4_features.py` | 14 | cechy + ledgery |
| `tests/test_arch146_e4_training.py` | 22 | trening |
| `tests/test_arch146_e4_producers.py` | 6 | producenci |
| `tests/test_arch146_e4_cycles_dead.py` | 18 | cykl + martwy kod |
| `tests/test_arch146_e4_dq.py` | 20 | DQ |
| `tests/test_arch146_e4_composition_root.py` | 14 | composition root |
| `tests/test_arch146_e4_api_split.py` | 20 | routery API |

Strażniki wspólne, które musiały przechodzić po każdym obszarze: `tests/test_arch146_architecture.py`,
`tests/test_arch146_w2_tools_cli.py::TestLayerGuard` / `TestRouteInventory`,
`tests/test_arch146_w2_platform_misc.py::TestI0119NoNewSpecFallbacks`. Etap 5 uruchomił je ponownie na 1.46.1: 22 testy OK.

**Przebieg w Etapie 5 na 1.46.1 (`42a0fb0`):** 8 plików `test_arch146_e4_*` – 139 testów, **1 porażka**:
`test_arch146_e4_api_split.TestRouteTableVsBase.test_middleware_exception_handlers_openapi`. Sha256 całego `app.openapi()` różni się od
migawki bazy `7ba7ab0` (`tests/data/arch146_e4_api_routes_base.json`) wyłącznie polem `info.version` – commit `0025646` podbił
`APP_VERSION` na 1.46.1, a `create_app` przekazuje go do `FastAPI(version=...)` (`api/app.py:79`); sprawdzone: po podstawieniu
`info.version = "1.46.0"` sha OWNER i CLIENT są równe migawce, a asercje per operacja, komponenty, middleware i exception handlers
przechodzą. To nie zmiana tras ani handlerów; poprawka należy do testu (pomijać `info.version` w sha całości albo zamrozić migawkę ponownie)
– Etap 5 nie zmieniał testów (zakres: dokumentacja). Pozostałe 138 testów OK; strażniki wspólne: 22 testy OK.

## 11. Co zostało po Etapie 4 (zbiorczo)

1. **Decyzje właściciela (nie neutralne):** flaga O7 / D2(b) `costs.unified_v2`; wyłączność treningu dla ścieżek bez blokady (ETAP1
   trening#6); D6 krok 1 dla pozostałych ścieżek aktywacji; zapis odcisku cech w manifestach; ujednolicenie deduplikacji DQ i `mm/data`;
   kategorie katalogu modeli; usunięcie nieosiągalnego stosu wykresów frontendu; trasy bez klienta (kontrakt).
2. **Osobne kroki neutralne (wymagają gałęzi resolvera / portów / migawek):** etykiety treningu i słowniki replay w `costs/`; tor SH poza
   resolverem; StatusAdapter / UseAdapter producentów; liście L0 dla `strategies.ids` / `quant.ids` i porty zamiast leniwych importów L3 → L4;
   pomocniki RAM treningu do L0; kopie list id poza `quant/ids` i `tools/model_map.CANON`; DatasetRef w pozostałych trenerach; ścieżka pliku
   `lab:M42_trade_pad`.
3. **Dokładność deklaracji (drobne uwagi recenzji):** kompletność `costs.OUTSIDE_RESOLVER` (niezadeklarowane wzory SH / ML i
   `quant/units.CostModel.price_cost_per_unit`; test sprawdza znaczniki zadeklarowanych miejsc, nie kompletność; docstring
   `costs/policy.py:9-10` przypisuje inwentarzowi kompletność – §1) i powód wpisu `sh/replay.py`; G7 i
   `PMW-EVAL-CONTRACT-1` w rejestrze cech, `sdformer_runtime` poza skanem; filtr instrumentu i docstring `_read_jsonl` w widoku ledgerów
   (urwany znak UTF-8 – właściciel asge pomija tylko błąd JSON – §2); nazwy usługi blokad dla wskaźników lab / mm / MC i docstringi
   `locks.py:5-7` (wskaźniki lab / mm / MC jako mechanizm usługi) i `locks.py:27-30` (lista „inventory is complete” bez 12_ / 17_ `.bat`,
   CLI TrainHub i ML w bocie – §3); docstring `quant/ids.py:20-22`, komentarz `:307` i docstring `TestNoSecondIdSource` (model_map bez własnych id, wbrew
   `CANON` – §4); reguła AST drugiej tabeli aliasów (słownik z kluczem nieznanym `quant/ids`; krotki tylko
   w `VIEW_MODULES` i tylko z samych nazw producentów – §4); docstring `ApiServices`; `TestNoInlineGeometryLeft`
   tylko dla 7 plików; `TestViewsIdenticalToBase` tylko dla projekcji tożsamości widoków i pomijany bez git (§4); korpus
   `TestNoDeadDefinitions` z `frog_wizard_bot/` spoza paczek (§5); migawka Runtime porównuje tylko wątki startowane z wątku głównego (§7);
   nieścisły opis commita `cef74ea` – strażniki I0089 / I0102 / I0087 do `4d1038b` bez `api/routes/*.py` (§8).
4. **Niespójności opisu w kodzie i dokumentach, zauważone w Etapie 5 (bez zmiany kodu):** `execution/modes.py:69` i `ETAP2_PROJEKT.md` §1
   pkt 5 wskazują martwy warunek D1 jako `runtime.py:87` – dziś `runtime.py:138`; opis pola `decision.required_models` (`config.py:673-676`)
   mówi, że nowe nieznane id jest odrzucane przy zapisie, a kod tylko ostrzega i zapisuje (`config.py:791`, `:821-839`, decyzja I0440).
   W `ETAP2_PROJEKT.md` §3 (drzewo docelowe – projekt, nie zmieniany w Etapie 5) zostają pierwotne sformułowania: `features/schemas.py`
   „rejestr 25 schematów” (dziś 29 z odciskiem + 6 opisanych), `routes/` „`register(app, rt, ctx)`” (dziś `register(app, ctx)`, opis stanu
   krok B w tym samym wpisie) i `costs/` „O7 za flagą (D2)” (`ETAP2_PROJEKT.md:81`) – flaga `costs.unified_v2` nie została dodana (§1
   not_done; stan podaje `ETAP2_PROJEKT.md` §4 i §6 pkt 4). Zacommitowany `MANIFEST_SHA256.txt` jest z 1.46.0 i wymienia usunięte
   `baskets/otc.py` i `payoff.py` (§5).
5. **Test do poprawy po podbiciu wersji:** `test_arch146_e4_api_split::test_middleware_exception_handlers_openapi` porównuje sha całego
   OpenAPI razem z `info.version` (§10).
