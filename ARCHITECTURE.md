# Apollo23 1.46.1 – architektura

Stan kodu gałęzi `claude/architektura-modele-146` po Etapie 4 przebudowy (konsolidacja), wersja `APP_VERSION = "1.46.1"`
(`backend/masterquo/version.py:5`). Każde twierdzenie poniżej ma odwołanie `plik:linia` albo nazwę modułu; liczby policzono narzędziami
na tym stanie kodu (`python tools/cycles.py`, `tests/data/layer_baseline.json`, `docs/arch146/routes_inventory.json`,
`quant/ids.PRODUCERS`, `tools/routes_inventory.py --check`).

Powiązane dokumenty:

| Dokument | Zawartość |
|---|---|
| `INTEGRATION_MAP.md` | mapa zależności 1.46.1: pakiety per warstwa, krawędzie w górę z baseline, punkty integracji producentów, domeny tras API, środowiska modeli |
| `docs/arch146/ETAP0_STAN_WYJSCIOWY.md` … `ETAP2_PROJEKT.md` | stan wyjściowy, diagnoza (140 pozycji), projekt docelowy i decyzje D1–D23 |
| `docs/arch146/ETAP3_MODELE.md` (generowany) | weryfikacja każdego producenta (`models check`) |
| `docs/arch146/ETAP4_KONSOLIDACJA.md` | raport Etapu 4: co przeniesiono, dowód neutralności, czego nie zrobiono |
| `docs/archiwum/ARCHITECTURE_1_18.md` | poprzednia treść tego pliku (audyt 1.18, rejestr ustaleń AR-01…AR-17) – archiwum |

Pliki generowane z kodu (nie edytuje się ich ręcznie): `docs/quant/INVENTORY.*`, `MAPA_MODELI_I_TRENINGU.*`, `docs/arch146/ETAP3_MODELE.md`,
`MODEL_CARDS/`, `docs/arch146/routes_inventory.json`, `tests/data/layer_baseline.json`.

## 1. Zasady

1. **Jedno źródło prawdy na pojęcie.** Każde pojęcie (model, cecha, ledger, koszt, kontrola danych, blokada treningu, polityka promocji,
   trasa API, środowisko modelu) ma jeden moduł, który je deklaruje. Tabela w §4 podaje ten moduł i test, który pilnuje, żeby nie powstał
   drugi rejestr.
2. **Widoki zamiast kopii.** Widoki producentów nie deklarują własnych id kanonicznych – id kanoniczne wyprowadza `quant/ids.py`
   (`resolve`, `sh_row_id`, `mm_module_id`): `quant/inventory.py`, `modelhub/catalog.py`, `sh/models.py`, `mm/inventory.py` (moduł nie
   importuje `quant/ids`, `mm/inventory.py:11-15`; id modułu MM wyprowadza `quant/ids.mm_module_id` w `quant/inventory` i `modelhub/catalog`).
   Dane opisowe zostają u nich: role i grupy SH (`sh/models.REGISTRY`, 40 wierszy), opisy, pliki i kategorie modułów MM
   (`mm/inventory.MODULES`, 20 modułów). Wyjątek: `tools/model_map.py` bierze wiersze z `quant/inventory.build()`, ale id swojej nakładki
   opisowej (`ELEMENTS`) wyprowadza poza `quant/ids` – własną tabelą aliasów nazwa → id kanoniczne `CANON` (11 kluczy, np.
   `"SCALP_A": "scalp:A_direction"`, `"LEGACY_ML_DT": "ml:legacy_s01_s12"`; `tools/model_map.py:180-183`) i regułami `LAB_` → `lab:`,
   `TH_` → `trainhub:` w `_canon` (`tools/model_map.py:188-195`); `quant/ids.resolve` nie zna żadnego z 11 kluczy `CANON` (zwraca `None`),
   choć wszystkie wartości są w `PRODUCERS` – to pozostałość wiersza „Modele” w §4 (status częściowo). `ledgers/view.py` to widok magazynów
   ledgerów (writery bez zmian). Pliki generowane powstają z tych widoków.
3. **Shimy (aliasy zgodności).** Przeniesiony kod zostawia starą ścieżkę importu jako cienki alias z opisem aliasu zgodności (docstring albo
   komentarz, np. „przeniesione do …, alias zgodności” w aliasach Etapu 4 – `training/promotion.py:3`, `training/dataset_ref.py:4`,
   `studio/lock.py:5-6`, komentarz `noqa` w `risk/costs.py:17` – oraz „Compatibility shim / alias” w aliasach fal napraw –
   `strategies/indicators.py:1`, `modelhub/contract.py:1`; `strategies/base.py:21` ma tylko komentarz „compatibility alias of the SAME
   class object”, bez docstringu). W aliasach obiekty są te same (`is`): `strategies/indicators.py` → `indicators/series.py` (I0076),
   `strategies/base.TFView` → `indicators/view.py` (`strategies/base.py:21-22`), `risk/costs.py` → `costs/commission.py` (`risk/costs.py:16-17`),
   `training/promotion.py` → `contracts/promotion.py`, `training/dataset_ref.py` → `contracts/dataset_ref.py`, `modelhub/contract.py` →
   `contracts/prediction.py` (ten sam obiekt modułu). Nie są tym samym obiektem: `studio/lock.Lock` – podklasa `locks.OwnerLock` z własnym
   hakiem żywotności (`_owner_alive` → `studio/lock._alive`, `studio/lock.py:22-26`; `Lock is OwnerLock` = False) – oraz `acquire_lock`,
   `release_lock`, `_lock_guard` w `training/core.py` – wrappery `locks.RunLock` (`training/core.py:153-173`; ten sam plik `RUNNING.lock`
   i ta sama odpowiedź `BLOKADA_TRENINGU_ZAJETA`). `masterquo.api.app` re-eksportuje każdą nazwę projektu sprzed podziału na routery (modele
   Pydantic, stałe, pomocniki, importy pakietu `masterquo`; `api/app.py:20-65`); usunięto tylko 12 nieużywanych już w `app.py` importów stdlib /
   fastapi / pydantic: `json`, `os`, `re`, `sys`, `time`, `Path`, `Body`, `Query`, `WebSocket`, `WebSocketDisconnect`, `BaseModel`, `Field`
   (opis commita `cef74ea`; `DROPPED_IMPORTS`, `tests/test_arch146_e4_api_split.py:55`).
4. **Kontrakty publiczne bez zmian.** Trasy `/api/v1`: METHOD + PATH, handler i klasa EXECUTION – `python tools/routes_inventory.py --check`
   = ZGODNE (porównuje tylko te pola, dla edycji OWNER, `tools/routes_inventory.py:164-172`; kodów błędów nie sprawdza); tabela tras
   (m.in. `status_code`, `response_model`), OpenAPI i statusy odpowiedzi GET – migawka bazy `7ba7ab0` w `test_arch146_e4_api_split`
   (`TestRouteTableVsBase`, `TestGetResponsesVsBase`), kod przeniesionych handlerów = baza wg `ast.dump` (`TestMovedCodeIdenticalToBase`).
   Dalej bez zmian: klucze `config.json`, formaty plików w `data/`, polecenia CLI i launchery `.bat`. Przebudowa tylko dodaje moduły; nie
   usuwa tras bez wywołującego (to decyzja właściciela).
5. **Neutralność każdego ruchu.** Każdy krok Etapu 4 z logiką ma dowód: golden replay (`tools/golden_run.py replay` + `compare` z bazą
   `final_wave_cf5d941`: `replay_A_strategies`, `replay_B_pack_summary`, `replay_B_pack_report` = identyczne) oraz, zależnie od obszaru
   (`tests/test_arch146_e4_*.py`, §6):
   * test równości starej i nowej ścieżki na losowych wejściach ze stałym ziarnem – koszty (N = 300, `test_arch146_e4_costs.py:34`),
     trening (240 sekwencji / manifestów, `test_arch146_e4_training.py`), DQ (240–3000 przypadków na tor, `test_arch146_e4_dq.py`),
     producenci (N = 400, `test_arch146_e4_producers.py:29`), `TFView` (240 zestawów barów, `test_arch146_e4_cycles_dead.py:136-138`);
   * migawka albo porównanie AST z bazą – composition root (migawka startu Runtime, sha / AST `TestLiveUntouched`), routery API (migawka
     tras i OpenAPI, `ast.dump` przeniesionego kodu), cechy (zamrożone odciski na stałym fixture). Porównanie widoku ledgerów na 7200
     losowych wierszach było jednorazowym skryptem, nie testem (`docs/arch146/ETAP4_KONSOLIDACJA.md` §2).
   Etap 5 powtórzył replay na stanie 1.46.1 (`42a0fb0`): wszystkie trzy pliki identyczne z bazą `final_wave_cf5d941`.
6. **LIVE: nietknięty i nie włącza się sam.** Przebudowa nie zmienia `start_mode`, `live_autobind`, `ModeManager`, `execution/gateway.py`
   ani ścieżek zleceń MT5 (strażnik `tests/test_arch146_e4_composition_root.py::TestLiveUntouched`).
   * **D1 – tylko opis.** Warunek `if not demo and mt5_factory is None:` (`runtime.py:138`) nigdy nie jest prawdziwy, bo fabryka MT5 jest
     ustawiana wcześniej (`runtime.py:114-120`), więc `apply_start_mode()` się nie wykonuje i `execution.start_mode = AUTO_LIVE` nie jest
     stosowany. Warunek zostaje bajt w bajt (komentarz `runtime.py:135-137`, opis pola `config.py:233-240`, `execution/modes.py:66-72`);
     status trybu raportuje `start_mode_effective = NOT_APPLIED`. Uwaga: docstring `execution/modes.py:69` wskazuje jeszcze dawny numer
     linii `runtime.py:87`.
   * **AUTO_LIVE tylko na jawne polecenie.** Przełączenie trybu (`ModeManager.set_mode`) wymaga rachunku REAL, danych nie-syntetycznych
     i potwierdzenia `LIVE <login>` (`execution/modes.py:164-170`). Tryb po starcie jest odtwarzany z zapisanego `execution.mode`
     (`execution/modes.py:57-59`); gdy zapisany tryb to AUTO_LIVE, a rachunek nie jest potwierdzony (`bound_account` = None),
     `execution.live_autobind` (domyślnie `True`, `config.py:241`) sprawia, że bramka sama wiąże rachunek REAL terminala na danych
     nie-syntetycznych i zapisuje `bound_account` – bez wpisywania `LIVE <login>` (`execution/modes.py:208-215`, opis `config.py:230-232`).
     Inny rachunek później nadal blokuje wysyłkę (`ACCOUNT_DIFFERS_FROM_CONFIRMED_*`); bramka blokuje też przy innym typie rachunku albo
     danych syntetycznych (`execution/modes.py:216-225`). W ścieżce SH nowy plan AUTO_LIVE wymaga zaliczonej walidacji replay na
     historii klienta (`sh/service.py:363-364`, `live_validation` `sh/service.py:1166-1190`).
   * **Execution Lock wycofany (1.24, decyzja użytkownika).** `config.py:227-228`; `GET /api/v1/execution/lock` zwraca `WITHDRAWN`,
     `POST` – 410 `EXECUTION_LOCK_WITHDRAWN` (`api/routes/market.py:115-125`); test `tests/test_execution_lock_withdrawn.py`. O wysyłce
     decydują: tryb wykonania, potwierdzony rachunek, STOP nowych wejść, licencja, limity ryzyka, ścieżka główna (O1) i strażnik portfela –
     wszystko w `ModeManager.gate()` (`execution/modes.py:195-250`).

## 2. Warstwy i strażnik importów

Mapa warstw to dane w `tools/cycles.py` (`LAYER_NAMES` `tools/cycles.py:31`, `LAYERS` `tools/cycles.py:33-61`). Kod ma **6 warstw
L0–L5** i 75 komponentów najwyższego poziomu pakietu `masterquo` (552 moduły `.py`); komponent bez warstwy = błąd testu.

| Warstwa | Pakiety / moduły | Rola |
|---|---|---|
| L0 liście | `masterquo` (pakiet), paths, timeutil, version, events, registry_io, sysres, secrets_store, resources, assets, media, prefs, config, presets, contracts, settings_store, localapi, runtimes, procs, costs, locks | infrastruktura bez logiki handlowej: ścieżki, zegar, wersje, szyna zdarzeń, zapis rejestrów, konfiguracja, rekordy kontraktów (PMW-PRED-2, promocja, DatasetRef), resolver kosztów PMW-COSTS-1, usługa blokad PMW-LOCKS-1, rejestr środowisk modeli |
| L1 dane | db, mt5, marketdata, data, markets, news, notify, licensing, stats | baza, most MT5, magazyn świec i eksport, jakość danych (rdzeń PMW-DQ-CORE-1), rynki, newsy, powiadomienia, licencja, statystyki |
| L2 analizy | indicators, analysis, analytics, svp, zones, orderflow, plans | analizy deterministyczne bez ścieżki zleceń (wskaźniki, `TFView`, strefy, profile) |
| L3 rdzeń handlowy | strategies, risk, engine, execution, decision, sh, baskets | decyduje, wymiaruje i wysyła: S01–S12, ryzyko, silnik ścieżki A, wykonanie, koordynator PMW-ARC-1, ścieżka B (SH), koszyki |
| L4 SHADOW / badania / modele | lab, ml, tsfm, kronos, quant, modelhub, trainhub, mm, extind, scalp, forecast, evaluation, montecarlo, research, apollo, trader_life_game, ledgers, features | producenci modeli i oceny SHADOW, widoki cech i ledgerów |
| L5 kompozycja | runtime, api, `__main__`, train_all, bootstrap, diagnostics, upgrade, desktop, agent, exports, studio, training, wf32_services | composition root, API, CLI, Studio, orkiestrator treningu |

**Strażnik.** `tools/cycles.py` zbiera przez `ast` wszystkie importy wewnętrzne – modułowe, w funkcjach i dynamiczne (`__import__` /
`import_module` z literałem) – dziś 2834 importy (MODULE 1312, FUNCTION 1502, DYNAMIC 20). Import z warstwy niższej do wyższej to
krawędź „w górę”; istniejące pary są w `tests/data/layer_baseline.json` (klucz „moduł → moduł”, linie tylko informacyjne). Test
`tests/test_arch146_w2_tools_cli.py::TestLayerGuard` nie przechodzi przy NOWEJ parze w górę albo komponencie bez warstwy.

| Punkt | Par krawędzi w górę |
|---|---|
| początek Etapu 4 (baseline w `e4fd828` = `cf5d941`) | **63** |
| dziś (`tests/data/layer_baseline.json` `count`, `python tools/cycles.py`) | **50** (44 leniwe FUNCTION, 6 modułowych) |

Ubyło 14 par, przybyła 1 (zastępuje głębszą: `markets.analysis -> indicators.series` L1→L2 zamiast `-> strategies.indicators` L1→L3).
Lista 50 par z kategoriami: `INTEGRATION_MAP.md` §3.

**Cykle, które zostały** (stan dziś, ten sam skrypt grafu na `tools/cycles.edges()`):
* importy modułowe: brak cyklu w czasie importu między modułami (`tests/test_arch146_architecture.py::TestNoImportCycles`); na poziomie
  pakietów jedyne silnie spójne składowe to `{modelhub, quant}`;
* wszystkie importy razem (z leniwymi): jedna składowa obejmuje 46 z 75 komponentów, w tym 4 liście L0 (`config`, `localapi`, `prefs`,
  `presets` – przez `config -> quant.ids` / `strategies.ids`, `prefs -> strategies.registry` i importy zwrotne do `config`). Cykl
  `analysis ↔ strategies` jest zerwany na importach modułowych (`analysis` nie importuje `strategies` w żaden sposób), ale droga
  przechodnia przez importy leniwe istnieje, np.
  `indicators.avwap -> lab.context_ind.smc` (`indicators/avwap.py:148`) i `indicators.smoothing -> lab.flow_context.ma`
  (`indicators/smoothing.py:113`) – nie przeniesione, bo to moduły laboratorium używające `pickle` (not_done obszaru cykl + martwy kod);
* pary z L0/L1 do `strategies`, których nie da się zerwać samym przeniesieniem wskaźników: `markets.signals -> strategies.adapter /
  strategies.registry` (skaner uruchamia strategie), `prefs -> strategies.registry` (import modułowy), `config -> strategies.ids` (walidacja
  id), `markets.analysis -> engine.volzones` (L1→L3) – wymagają liści L0 albo portów wstrzykiwanych przez `runtime`.

## 3. Przepływ danych

```
 MT5 terminal ── mt5/worker.MT5Worker (jeden wątek wywołań, mt5/worker.py:51) ── mt5/bridge.MarketBridge (bufory M1…D1, konto, deale,
   │                                                                              ticki; mt5/bridge.py:90; DEMO: mt5/fake.FakeMT5)
   │  offline / trening: marketdata/ (export, store, sources, quality) – eksport historii MT5, magazyn świec, raport jakości
   ▼
 DQ: data/quality.py – rdzeń PMW-DQ-CORE-1 (geometria, kolejność, duplikaty, luki, świeżość; data/quality.py:72-261) + polityki torów
   │   (komentarz data/quality.py:112-131): ACTIVE assess (data/quality.py:316), SH sh/context.data_quality (sh/context.py:37), Quant
   │   snapshot qc, marketdata check_rows / report, eksport forecast, Kronos / TSFM, historia Monte Carlo
   ▼
 cechy: features/catalog.py (słownik PMW-FEAT-DICT-1) + features/schemas.py (29 schematów z odciskiem PMW-FEAT-SCHEMAS-1);
   │    buildery zostają u właścicieli (quant/features, trainhub, ml, mm, lab, extind, scalp, zones …)
   ▼
 producenci: quant/ids.PRODUCERS – 126 id (quant/ids.py:371); rekord predykcji PMW-PRED-2 (contracts/prediction.py, validate :215)
   ▼
 decyzja
   ├─ ścieżka A (ACTIVE, S01–S12): engine/service.EngineService.light_cycle (engine/service.py:268) → engine/active.ActiveEngine
   │    (strategies/s01…s12, strategies/selector.StrategyAutoSelector) → bramka trybu ModeManager.gate(path="ACTIVE")
   │    (engine/service.py:304) → koordynator model_gate_active (decision/coordinator.py:302)
   ├─ ścieżka B (SH: SCALPING / HEDGING): sh/service.SHService.cycle (sh/service.py:293) → sh/coordinator → sh/risk →
   │    ModeManager.gate(path="SH") (sh/service.py:146) → koordynator record_sh (sh/service.py:392)
   ├─ O1 – jedna ścieżka główna na instrument: PRIMARY_PATH_NOT_SELECTED / NOT_PRIMARY_PATH_* (execution/modes.py:233-238)
   ├─ role modeli (decision/coordinator.py:1-35): OBSERVE / ASSIST (hold) / REQUIRED (decision.required_models, config.py:673) –
   │    tylko zaostrzają, nigdy nie podnoszą werdyktu; Quant MetaModel tylko w ASSIST po walidacji i aktywacji; QFENCE: aktywny
   │    MetaModel starej semantyki producentów wstrzymuje każde nowe wejście (quant/service.py:179-190, decision/coordinator.py:149, 380)
   ▼
 ryzyko i koszty: risk/engine.evaluate (risk/engine.py:93), sh/risk, strażnik portfela risk/portfolio (state :25, check :79);
   │   costs/ PMW-COSTS-1 – resolver (costs/resolver.py:80) z polityką toru (costs/policy.POLICIES, 6 torów TRACKS costs/policy.py:176);
   │   17 miejsc kosztu poza resolverem jawnie w costs/policy.OUTSIDE_RESOLVER (costs/policy.py:214); inwentarz niepełny –
   │   niezadeklarowane wzory m.in. sh/pack/engine.py:313, sh/service.basket_setups, sh/replay.py:304, ml/backfill, ml/features (§4)
   ▼
 wykonanie: execution/gateway.ExecutionGateway.execute (execution/gateway.py:212): SIGNALS – bez zleceń; PAPER – execution/paper.PaperBroker;
   │   AUTO_DEMO – order_send przez worker (execution/gateway.py:353); AUTO_LIVE – start_mode nie jest stosowany (D1), przełączenie
   │   tylko z potwierdzeniem LIVE <login>; przy zapisanym trybie AUTO_LIVE bez rachunku live_autobind wiąże rachunek REAL sam (§1)
   │   SH: sh/executor (PAPER / AUTO_DEMO / AUTO_LIVE z walidacją); intencje i rezerwacje: decision/ledger.IntentLedger / RiskBook
   ▼
 ledgery: writery u właścicieli (decision_records, evaluation, quant, mm, ml, scalp, lab, kronos, tsfm …); jeden widok tylko do odczytu
   │   ledgers/view.py PMW-LEDGER-VIEW-1 (15 magazynów, 19 adapterów prognoz + 11 pomocniczych); ledgers/settle.py (rozliczenie Kronos / TSFM)
   ▼
 trening: training/runner.py (orkiestrator wieloetapowy) + blokady locks.py PMW-LOCKS-1 (train / export / registry / job; wejście
   │   training.core.LOCKS) + contracts/dataset_ref.py (PMW-DATASET-REF-1) + contracts/promotion.py (polityka promocji ML, D6);
   │   rejestry aktywacji przez registry_io.py (strict read, blokada OS, atomowy zapis; rodziny modeli – własny _atomic_json, §4)
   ▼
 models check: python -m masterquo models check [--smoke] [--live S] (modelhub/check.py) – lista producentów z quant/ids, wynik
     w docs/arch146/ETAP3_MODELE.md (generowany)
```

## 4. Pojęcie → jedno źródło prawdy

Status: **zrobione** – jedno źródło i strażnik; **częściowo** – źródło jest, ale część miejsc została poza nim (powód z not_done Etapu 4,
szczegóły w `docs/arch146/ETAP4_KONSOLIDACJA.md`).

| Pojęcie | Jedno źródło prawdy | Widoki / adaptery / aliasy | Test strażnika | Status |
|---|---|---|---|---|
| Modele (tożsamość producenta) | `quant/ids.py`: `ALIASES`, `GROUPS`, `FAMILY_OWNED`, `RULES`, `EXTRA_PRODUCERS`, `SERVICES`, `MM_MODULES`, `CATALOG_ROWS`, `PRODUCERS` (126 id, `quant/ids.py:345-371`) | `sh/models.REGISTRY` (40 wierszy), `modelhub/catalog`, `mm/inventory` (20 modułów), `quant/inventory` (129 wpisów = 126 + 3 grupy), `tools/model_map`, `docs/quant/INVENTORY.*`, `MAPA_MODELI_I_TRENINGU.*` | `test_arch146_architecture` (`TestCanonicalRegistry`, `TestNoSecondIdSource`), `test_arch146_e4_producers` | **częściowo**: `PRODUCERS` = id → tabela deklarująca; kategoria / środowisko / właściciel zostają w nakładkach inwentarza, StatusAdapter / UseAdapter nie istnieją (`quant/ids` musi zostać modułem bez importów – importuje go ścieżka decyzyjna); kopie list id poza `quant/ids`: `training/pepe_center.py:326-327`, `api/routes/kronos_tsfm.py:149`, `sh/service.py:620`, `mm/service.py:34`, `quant/adapters.py:30`, `tools/integration_matrix.py:123`; id nakładki mapy modeli poza `quant/ids` – tabela aliasów `tools/model_map.CANON` (11 kluczy, `tools/model_map.py:180-183`) i reguły `LAB_` / `TH_` w `_canon` (`tools/model_map.py:188-195`), §1 pkt 2 |
| Cechy | `features/catalog.py` (PMW-FEAT-DICT-1) + `features/schemas.py` (PMW-FEAT-SCHEMAS-1: 29 schematów z odciskiem, 6 `NOT_REGISTERED` z powodem, 1 `NOT_FEATURE_SCHEMAS`) | buildery u właścicieli bez zmian | `test_arch146_e4_features::TestFeatureSchemaRegistry` (`uncovered() == {}`, zamrożone odciski) | **częściowo**: `tag()` / `check_manifest()` bez wywołującego (NOT WIRED) – zapis odcisku w manifestach zmieniłby pliki w `data/`; buildery bez etykiety schematu (wejścia rodzin modelhub) i G7 SMC Radar (`research/g7.py`) poza skanem |
| Ledgery | writery u właścicieli; widok `ledgers/view.py` PMW-LEDGER-VIEW-1 (tylko odczyt) | `stores()` 15 magazynów, `ADAPTERS` 19, `AUX_ADAPTERS` 11 (ledger decyzji, holdout / próby, pliki JSONL); `ledgers/settle.py` | `test_arch146_e4_features::TestLedgerViewStores` | **zrobione** jako widok (bez migracji); widok nie ma konsumenta w kodzie bota; filtr instrumentu nie zawęża ledgerów bez instrumentu (decision_records, execution_intents, risk_reservations, asge_trials) |
| Koszty | `costs/` PMW-COSTS-1: `policy.POLICIES` (6 torów: ACTIVE, EVALUATION_ACTIVE, SH, EVALUATION_SH, SCALP, QUANT_LABEL), `resolver.resolve`, `commission` | `risk/costs.py` (alias + `active_cost_per_lot`), `sh/setup.py:248`, `sh/risk.py`, `scalp/strategy.py:590-598`, `evaluation/service.py:160-196`, `quant/events.py` wołają resolver | `test_arch146_e4_costs` (równość z kodem bazy, `TestFrozenAtBase`; inwentarz – tylko znaczniki zadeklarowanych miejsc, bez kompletności) | **częściowo**: 17 zadeklarowanych miejsc w `OUTSIDE_RESOLVER` (replay / wynik 7, LIVE 4, etykiety treningu ML / trainhub / extind 3, kalkulatory panelu 3); poza inwentarzem zostały też niezadeklarowane wzory: producenci `round_trip_price` sizingu SH spoza `sh/setup` (`sh/pack/engine.py:313`, `sh/service.basket_setups` `sh/service.py:489-559`), koszt hedge `sh/replay.py:304`, `ml/backfill._spread` (`ml/backfill.py:42`), `cost_price` cech stref w `ml/features.py:321` i nieużywany w kodzie produkcyjnym `quant/units.CostModel.price_cost_per_unit` (`quant/units.py:120`) (`docs/arch146/ETAP4_KONSOLIDACJA.md` §1); flaga O7 `costs.unified_v2` nie dodana (nowy klucz config = kontrakt; decyzja D2) |
| Jakość danych (DQ) | `data/quality.py` – rdzeń PMW-DQ-CORE-1 (`finite_values`, `prices_positive`, `ohlc_ordered`, `ohlc_crossed`, `repeat_count`, `step_back_count`, `gap_pairs`, `weekend_closure`, `is_forming`, `is_stale`, `age_within`, `weekday_seconds` – nowe prymitywy Etapu 4, `data/quality.py:133-220`; + wspólne kontrole fali 2: `ohlc_finite`, `geometry_ok`, `order_violations`, `duplicate_count`, `find_gaps` – `data/quality.py:76-111`, `classify_gap_series` – `:223`) | polityki torów w miejscu wywołania: ACTIVE, SH, Quant, marketdata, forecast export, Kronos / TSFM, Monte Carlo (aliasy `quant/snapshot._weekday_seconds`, `_session_break`, `kronos/quality._finite_pos`) | `test_arch146_e4_dq` (≥ 200 przypadków na tor, `TestNoInlineGeometryLeft`) | **częściowo**: deduplikacja z rewizjami (kronos/quality, forecast/export, marketdata/store.merge), `mm/data.quality` (numpy), kontrole wewnątrz wskaźników (mm/smc_fvg, heikin, double_bottom, vamd, stop_distance) i trzy wyrażenia świeżości (ACTIVE `BARS_NOT_UPDATING`, wiek notowania SH na zaokrągleniu, MC `STALE_LAST_BAR`) bez rdzenia – ujednolicenie nie byłoby bit w bit |
| Kontrakt predykcji | `contracts/prediction.py` PMW-PRED-2 (`validate` `contracts/prediction.py:215`; zgodny wstecz z PMW-PRED-1) | `modelhub/contract.py` = ten sam obiekt modułu (alias I0082); adaptery `modelhub/adapters.py`, `kronos/predictions.py`, `quant/adapters.py`; walidacja w czasie działania (wywołania `C.validate`): `quant/checks.py:78`, `modelhub/check.py:162`, `modelhub/smoke/__init__.py:125` | `test_arch146_w2_decision_eval::TestProducersDoNotImportModelhub` (`tests/test_arch146_w2_decision_eval.py:539`): `test_shim_is_the_same_module_and_leaf_is_stdlib_only` – alias = ten sam moduł (`assertIs(C, P)`), liść `contracts/prediction.py` bez importów względnych (`:555-561`); `test_no_modelhub_import_in_producers` – kronos / tsfm / trainhub bez importu `modelhub` (`:540`) | **zrobione** (fale napraw, I0082) |
| Blokady treningu i eksportu | `locks.py` PMW-LOCKS-1 (liść L0): `train[:<inst>]` RUN_OWNER, `export[:<inst>]` OWNER_HEARTBEAT, `registry:<plik>` OS_FILE, `job:<nazwa>` IN_PROCESS (`locks.py:12-24`) | `training/core.py` (`LOCKS`, `lock_spec`, wrappery RUNNING.lock `training/core.py:127-173`), `studio/lock.Lock` (podklasa `locks.OwnerLock`), `trainhub/registry.reg_lock`, `quant/metamodel._ptr_lock`, `ml/service._job_lock` | `test_arch146_e4_training` (równość z zamrożoną kopią kodu bazy) | **częściowo**: wyłączności, której dziś nie ma, nie dodano (kolejka TrainHub, `MAX_PARALLEL` rodzin, `quant train`, 12_/17_ `.bat`, CLI TrainHub, ML w bocie wobec runnera); wskaźniki lab / mm / Monte Carlo wołają `registry_io.file_lock` bez nazwy usługi |
| Promocja | `contracts/promotion.py` (polityka championa legacy ML, D6 / D7) | `training/promotion.py` (alias); `ml/service.py`, `ml/offline.py` | `test_arch146_e4_training::TestPromotionPolicyOneSource` | **częściowo**: jedyna promocja championa ML przez politykę; D6 krok 1 (liczy i loguje) dla pozostałych ścieżek aktywacji nie dodany (nowe wpisy logów); model TP SH nie przepięty (obszar chroniony) |
| DatasetRef | `contracts/dataset_ref.py` PMW-DATASET-REF-1 | `training/dataset_ref.py` (alias); runner, TrainHub, rodziny | `test_arch146_e4_training::TestDatasetRefOneSource` | **częściowo**: brak w Legacy ML, MetaModelu Quant, SDformer, Granite i manifestach poszczególnych trenerów runnera (nowe pole = zmiana artefaktów w `data/`) |
| Rejestry aktywacji | `registry_io.py` PMW-REGISTRY-IO-1 (strict read, `file_lock`, unikalny tmp + `os.replace`) | `lab/protocol.py`, `mm/artifacts.py`, `montecarlo/validate.py`, `quant/metamodel.py`, `trainhub/registry.py`, `training/core.py`, `locks.py` | `tests/test_arch146_registry_io.py` | **częściowo**: `registry_io` u wymienionych właścicieli (Etap 3); poza nim rodziny modeli zapisują atomowo własnym `_atomic_json` (`modelhub/families/base.py:101`), bez `registry_io` (żaden plik `modelhub/families` go nie importuje) |
| Instrumenty | lista bota w kodzie: `config.CanonicalAsset = Literal["XAUUSD", "BTC"]`, `config.ALLOWED_ASSETS = get_args(CanonicalAsset)` (`config.py:537-540`, I0087; `config.py` nie importuje `mq_instruments` – lista nie powstaje w czasie działania z pliku danych) | `config/instruments_v1.json` przez `mq_instruments.profiles()` (`backend/mq_instruments.py:14-19`; moduł wspólny bota i procesów treningu w `.venv_candles`) – równoległa kopia listy dla treningu, równość z listą bota pilnuje test; walidatory konfiguracji i API używają `ALLOWED_ASSETS` (`config.py:250`, `:577-580`, `api/deps.py:13-28`, `api/routes/core.py`, `ml.py`, `training.py`) | `test_arch146_w2_platform_api::TestInstrumentSingleSource` (`ALLOWED_ASSETS == tuple(mq_instruments.profiles())`, brak `mq_instruments` w `config.py`; `test_no_literal_lists_in_group_files` – brak literalnej pary `("XAUUSD", "BTC")` (reguła AST `_asset_tuple_literals`, `tests/test_arch146_w2_platform_api.py:496-507`) tylko w plikach `config.py`, `api/app.py`, `api/schemas.py`, `api/deps.py`, `api/routes/*.py`, `execution/modes.py` (`:523-528`) – bez reszty `api/*` (`wf32_routes`, `export_routes`, `owner_routes`, `security`, `common`) i reszty pakietu; nowa kopia w innym pliku przejdzie test) | **częściowo**: (1) poza `config.ALLOWED_ASSETS` zostało 35 literalnych kopii listy instrumentów w 27 plikach (ta sama reguła AST na całym `backend/masterquo`), m.in. `assets/registry.ALLOWED` (`assets/registry.py:18`) – lista dozwolonych instrumentów `AssetRegistry`, czyli bramka mapowania symboli bota (`SymbolNotAllowed` w `assets/registry.py:140`, `:316`, `:335`; importuje ją `lab/si_service.py:438`; nie korzysta z `config.ALLOWED_ASSETS`), `zones/market_service.py:34` (`INSTRUMENTS`), `trainhub/jobs.py:127`, `kronos/settings.py:38`, `training/pepe_center.py:30`, `studio/registry.py:12`, `trainhub/inference.py:22`, `sh/tpmodel.py:206`, `modelhub/catalog.py` (7 miejsc) i `choices` w CLI (extind, mm, quant, trainhub, training, montecarlo, lab, ml); (2) literalne zapasowe specyfikacje XAUUSD (`point`/`tick_size` 0.01, kontrakt 100) – dziś 21 miejsc w 16 plikach; `test_arch146_w2_platform_misc::TestI0119NoNewSpecFallbacks` pilnuje, by nie przybywało (lista znanych 26 / 19) |
| Composition root | `runtime.py` (`Runtime.__init__` `runtime.py:85-306`, `ApiServices` / `compose_api_services` `runtime.py:49-81`, `Runtime.compose_api` `runtime.py:326-333`) | API czyta `rt.api_services`, `rt.security`, `rt.wf32_services`, `rt.bootstrap`, `rt.procs` | `test_arch146_e4_composition_root` (migawka startu bazy, `TestLiveUntouched`) | **częściowo**: Studio i CLI to osobne procesy bez Runtime; `OwnerLicenses` w `api/owner_routes.py:12` (plik tylko edycji właściciela); stan lokalny tras: pamięci podręczne `_telemetry_cache` (`api/routes/sh.py:30`) i `_ranker` (`api/wf32_routes.py:331`) oraz blokada `_busy` (`api/export_routes.py:18`, jeden eksport naraz) |
| Trasy API | `docs/arch146/routes_inventory.json` generowany z `create_app` (`tools/routes_inventory.py`): 522 trasy (OWNER), 513 w edycji CLIENT | `api/routes/__init__.REGISTRATION` (47 bloków), `api/app.py` (Guard, strona, sesja) | `TestRouteInventory`, `test_arch146_e4_api_split` | **zrobione** (podział na routery); `quant/ids.EXTRA_PRODUCERS['lab:M42_trade_pad']` wskazuje jeszcze `api/app.py` zamiast `api/routes/trading.py` (`quant/ids.py:111-114`) |
| Środowiska modeli | `runtimes.py` (`ENVIRONMENTS` 7 środowisk, `ENV_VARS`, `python_candidates`, `find_python`) | moduły modeli wołają `runtimes.find_python` / `python_candidates`: `find_python` – `forecast/service.py:44`, `training/core.py:461`, `quant/tabicl.py:83`, `modelhub/families/deep.py:39`; `python_candidates` (z własnym `find_python` modułu) – `kronos/settings.py:112`, `tsfm/settings.py:244` | `test_arch146_w2_platform_api::TestRuntimesRegistry` (`test_every_backend_variable_is_documented`, `tests/test_arch146_w2_platform_api.py:772-780`: `.env.example` zawiera sekcję `runtimes.env_example_section()`, a każda zmienna MQ_/PMW_ czytana przez backend jest w `runtimes.ENV_VARS`; zmienne MQ_/PMW_ nie są kluczami .env) | **częściowo**: rejestr 7 środowisk (I0117), z którego korzystają wymienione moduły modeli; poza rejestrem: `research/service.torch_python` (interpreter z torch dla SDformerFlow – własna lista 6 folderów venv i własna kolejność ścieżek, `MQ_SDF_PYTHON` dopiero jako ostatnia możliwość, `research/service.py:169-176`) i `modelhub/check.ENV_VENVS` (druga kopia listy folderów venv, `modelhub/check.py:39`) |

## 5. Composition root i API

**Runtime (`runtime.py`) – jedyny composition root procesu bota.** `Runtime.__init__` (`runtime.py:85-306`) buduje i łączy wszystkie usługi:
MT5Worker, MarketBridge, AssetRegistry, ModeManager, EngineService, PaperBroker, ExecutionGateway, PositionManager, agent, legacy ML, Telegram,
skaner i sygnały, serwisy SHADOW (forecast, analytics, lab, extind, scalp, NSS, MM, SI, liquidity), SHService z PackEngine, EvaluationService,
strefy, wskaźniki, SVP, rodziny modeli, koordynator PMW-ARC-1, Kronos, TrainHub, Monte Carlo, Quant, TSFM, moduły badawcze, Centrum Treningowe
Pepe, rejestr procesów (`rt.procs`, I0100), koszyki, Memory Governor, LicenseGate, usługi wf32 (`rt.wf32_services`, I0088) i Bootstrap
(`rt.bootstrap`, I0092).

Etap 4 krok A dodał `ApiServices` (`runtime.py:49-64`) i `compose_api_services(port)` (`runtime.py:67-81`): obiekty, które wcześniej
budowały `api/app.create_app` i `api/wf32_routes.register` – `LocalSecurity(port)`, rejestry procesów treningu (`train_procs`,
`train_procs_lock`) i NSS (`nss_jobs`), `PresetStore`, `IndicatorEngine` z blokadą. `create_app` woła najpierw `_api_services(rt, port)`
(`api/app.py:71`, `:190-201`): na prawdziwym Runtime – `Runtime.compose_api(port)` (nowy komplet na każde wywołanie, jak dawniej;
ustawia `rt.api_services` i `rt.security`); na atrapie (testy, `tools/routes_inventory.py` z MagicMock) – ten sam `compose_api_services`.
`wf32_routes._indicator_engine` importuje `masterquo.runtime` tylko, gdy `rt` ma `api_services` (`api/wf32_routes.py:641-652`).

**API (`api/app.py` + `api/routes/*`).** `create_app(rt, port)` (`api/app.py:70-187`, plik ma 201 linii; przed podziałem 4215):
1. `Guard` – middleware bezpieczeństwa (`api/app.py:81-115`): Host (421), Origin i CSRF dla metod zmieniających stan (403), sesja dla
   `/api/v1/*` (401), odrzucenie żądań cross-site / same-site (403), w edycji klienta bez licencji 402 dla API poza licencją / sesją / zdrowiem /
   zamknięciem; nagłówki `nosniff`, `no-referrer`, `DENY`, `no-store`;
2. `lifespan`, strona `/` z ciasteczkiem sesji i CSP, `/assets`, `/static`, `/api/v1/health`, `/api/v1/session` – 5 tras w `app.py`;
3. `_routes.register_all(app, Ctx(rt, sec, port))` (`api/app.py:181`) – 47 bloków `register(app, ctx)` w 35 modułach
   `api/routes/<domena>.py` w kolejności `create_app` sprzed podziału (`api/routes/__init__.py:62-110`; Starlette dopasowuje trasy w kolejności
   rejestracji); 431 tras; `routes/_shared.define` – 3 pomocniki używane przed swoim blokiem; modele Pydantic w `api/schemas.py`;
4. `wf32_routes.register` (73 trasy) i `export_routes.register` (4 trasy) – jak przed podziałem (`api/app.py:183-186`).

**Edycje OWNER / CLIENT.** `licensing/edition.edition()` (`licensing/edition.py:30-35`): znacznik `licensing/_edition.py` (dopisywany tylko do
paczki klienta) albo `PMW_EDITION=CLIENT` = CLIENT; inaczej OWNER, gdy istnieje plik właściciela. W edycji OWNER blok licencji montuje
`api/owner_routes.register` (`api/routes/licensing.py:28-30`, 9 tras generatora licencji). Wynik: OWNER 522 trasy, CLIENT 513;
`api/owner_routes.py` i `licensing/owner.py` nie wchodzą do paczki klienta (`tools/verify_release.OWNER_ONLY`).

**Klasy tras** (`docs/arch146/routes_inventory.json`, heurystyka `tools/routes_inventory.ORDER_PATH`): EXECUTION 10, PUBLIC 212,
LEGACY_UI141 187, INTERNAL 113. Trasy EXECUTION bez klienta w repozytorium: 7 (lista w `execution_without_client`). Nic nie jest usuwane ani
blokowane – to kontrakt publiczny. Podział tras na domeny: `INTEGRATION_MAP.md` §5.

## 6. Gdzie szukać

**Testy architektury** (katalog `tests/`; liczba metod testowych policzona przez `ast`):

| Test | Co pilnuje |
|---|---|
| `test_arch146_architecture.py` (11) | rejestr kanoniczny modeli (`TestCanonicalRegistry`), brak drugiego źródła id (`TestNoSecondIdSource`), brak cyklu w czasie importu (`TestNoImportCycles`), `backend/vendor/` bez zmian od 1.46.0 (`TestVendorUntouched`) |
| `test_arch146_w2_tools_cli.py::TestLayerGuard` | każdy komponent ma warstwę; brak nowej pary w górę względem `tests/data/layer_baseline.json`; wykrywanie importów leniwych i dynamicznych |
| `test_arch146_w2_tools_cli.py::TestRouteInventory` | `routes_inventory.json` = `create_app`; trasy zleceń w klasie EXECUTION i w teście kontraktu (sesja + CSRF + Origin) |
| `test_arch146_w2_platform_api.py::TestInstrumentSingleSource` | jedna lista instrumentów w kodzie (`config.ALLOWED_ASSETS`) równa `config/instruments_v1.json`, brak literalnych list instrumentów w `config.py`, `api/app.py`, `api/schemas.py`, `api/deps.py`, `api/routes/*.py`, `execution/modes.py` (I0087; pozostałe pliki – 35 kopii w 27 – poza skanem, §4) |
| `test_arch146_w2_platform_misc.py::TestI0119NoNewSpecFallbacks` | brak nowych literalnych zapasowych specyfikacji XAUUSD |
| `test_arch146_e4_costs.py` (25) | tory kosztów przez resolver = kod bazy (z git i bez git – `TestFrozenAtBase`), znaczniki zadeklarowanych miejsc `OUTSIDE_RESOLVER` w ich plikach i obecność 10 plików z recenzji (bez kompletności – nowy wzór kosztu w innym pliku przejdzie, `tests/test_arch146_e4_costs.py:151-153`), brak przełącznika polityki |
| `test_arch146_e4_features.py` (14) | pokrycie etykiet schematów cech, zamrożone odciski, widok ledgerów |
| `test_arch146_e4_training.py` (22) | blokady = zamrożona kopia kodu bazy, nazwy usługi, warstwy liści `contracts/` i `locks` |
| `test_arch146_e4_producers.py` (6) | równość starych i nowych wyprowadzeń id (N = 400); `TestViewsIdenticalToBase` – projekcja tożsamości widoków (id, canonical_id, aliasy, kategorie, źródła, stany, oś use) = baza `cf5d941`, bez pełnych tekstów (`tests/test_arch146_e4_producers.py:239-242`); bez git / commitu bazy (paczka wydania) test jest pomijany (`:244-250`). Pełne porównanie widoków bajt w bajt było jednorazowym skryptem (`docs/arch146/ETAP4_KONSOLIDACJA.md` §4) |
| `test_arch146_e4_cycles_dead.py` (18) | `TFView` przeniesiony bajt w bajt, L0–L2 bez importu `strategies.indicators` / `strategies.base`, brak martwych definicji (backend i eksporty frontendu) |
| `test_arch146_e4_dq.py` (20) | prymitywy rdzenia DQ, każdy tor = poprzedni kod, brak ręcznej geometrii w torach przeniesionych |
| `test_arch146_e4_composition_root.py` (14) | migawka startu Runtime bazy (pomijana w edycji KLIENTA), LIVE nietknięty, API czyta usługi Runtime |
| `test_arch146_e4_api_split.py` (20) | tabela tras i OpenAPI = migawka bazy 7ba7ab0 (OWNER i CLIENT), przeniesiony kod = baza, odpowiedzi GET, stare nazwy importowalne z `api.app`; na 1.46.1 `test_middleware_exception_handlers_openapi` nie przechodzi tylko przez `info.version` 1.46.0 → 1.46.1 w sha całego OpenAPI (`docs/arch146/ETAP4_KONSOLIDACJA.md` §10) |
| `test_arch146_registry_io.py`, `test_models_check.py`, `test_execution_lock_withdrawn.py` | rejestry aktywacji, `models check`, wycofany Execution Lock |

**Narzędzia:**

| Polecenie | Do czego |
|---|---|
| `PMW_BOOTSTRAP=0 python tools/golden_run.py replay --out <dir>` + `compare <bazowy> <dir> --report cmp.md` | dowód neutralności: deterministyczny replay ścieżki A i 20 wariantów SH pack |
| `python tools/routes_inventory.py [--check]` | inwentarz tras z `create_app` → `docs/arch146/routes_inventory.json` (`--check` tylko porównuje) |
| `python tools/cycles.py [--write-baseline]` | graf importów, pary w górę wobec baseline (`--write-baseline` tylko po przeglądzie zmiany) |
| `python tools/model_map.py` | `MAPA_MODELI_I_TRENINGU.{md,json}` z `quant/inventory.build()` |
| `cd backend && python -m masterquo.quant.cli inventory` | `docs/quant/INVENTORY.*` |
| `python -m masterquo models check [--smoke] [--live S]` (`43_MODELE_KONTROLA.bat`) | stan każdego producenta (`modelhub/check.py`) → `docs/arch146/ETAP3_MODELE.md` |
| `python tools/migration_check.py` | aktualizacja z poprzedniej wersji i rollback na kopiach danych |
| `python tools/verify_release.py --all` | kontrola paczek ZIP (ścieżki, sumy, manifest, pliki zabronione, edycja klienta) |
