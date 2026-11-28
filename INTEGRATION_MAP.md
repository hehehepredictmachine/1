# INTEGRATION_MAP – Apollo23 1.46.1 · mapa zależności

Stan kodu gałęzi `claude/architektura-modele-146` po Etapie 4 (`APP_VERSION = "1.46.1"`, `backend/masterquo/version.py:5`). Zastępuje
opis 1.18 (przeniesiony bez zmian do `docs/archiwum/INTEGRATION_MAP_1_18.md`). Opis zasad, przepływu i jednego źródła prawdy:
`ARCHITECTURE.md`.

Źródła (wszystkie liczby policzone na tym stanie kodu):
* graf importów: `tools/cycles.edges()` – `ast` po 552 modułach `backend/masterquo` (bez `backend/vendor/` i pakietów `backend/*_runtime`),
  importy modułowe, w funkcjach i dynamiczne z literałem: 2834 importy (MODULE 1312, FUNCTION 1502, DYNAMIC 20);
* warstwy: `tools/cycles.LAYERS` (`tools/cycles.py:33-61`); krawędzie w górę: `tests/data/layer_baseline.json` (`count` = 50);
* trasy: `docs/arch146/routes_inventory.json` (generowany przez `python tools/routes_inventory.py`; `--check` = ZGODNE);
* producenci: `backend/masterquo/quant/ids.py` (`PRODUCERS`, 126 id); środowiska: `backend/masterquo/runtimes.py`.

## 1. Procesy

| Proces | Start | Rola | Połączenie z botem |
|---|---|---|---|
| bot | `python -m masterquo serve` (`03_START_MASTERQUO.bat`, `PepeMarketWizard.exe`) | FastAPI na 127.0.0.1 + wątki usług zbudowanych w `runtime.Runtime` | – |
| worker prognoz złota / scalp | `python -m gold_candles_runtime.worker` z `.venv_candles` (`forecast/service.py:100`) | inferencja gold_candles / Scalp A-B | stdin/stdout JSON |
| Kronos | `python -m kronos_runtime.worker` z `.venv_kronos` (`kronos/service.py:5`) | prognoza ścieżki ceny (SHADOW / OBSERVE) | proces potomny, Memory Governor |
| TSFM (Chronos-2, Granite TTM, TiRex-2) | `python -m tsfm_runtime.worker --model <id>` z `.venv_chronos2` / `.venv_granite` / `.venv_tirex2` (`tsfm/service.py:206`) | prognozy modeli bazowych | proces potomny na model |
| TabICL | `python -m tabicl_runtime.worker` z `.venv_tabicl` (`quant/tabicl.py:421`) | TabICLv2 dla Quant | proces potomny, slot ciężki Governora |
| rodziny głębokie | `python -m deep_runtime.worker` z `.venv_deep` (`modelhub/families/deep.py:5-7`) | SEQ_LSTM / SEQ_GRU / RL_PPO, NLP | proces jednorazowy albo `--serve` |
| SDformerFlow | `python -m sdformer_runtime.train` / `.infer` (`research/service.py:548`, `:622`); interpreter z torch: pierwszy istniejący z 6 venv modeli (`.venv_deep`, `.venv_tirex2`, `.venv_tabicl`, `.venv_chronos2`, `.venv_kronos`, `.venv_granite`), `MQ_SDF_PYTHON` tylko jako ostatnia możliwość (`research/service.torch_python`, `research/service.py:169-176`) | moduł badawczy | proces jednorazowy |
| trening | `python -m masterquo training run` (runner `training/runner.py`), `train-all`, CLI modułów | zadania treningu, artefakty | pliki w `data/`; blokady `locks.py` |
| Studio | `studio/app.py` – osobny proces, własny port i katalog danych | Data & Training Studio | nie importuje Runtime bota (`studio/app.py:1-2`); wspólna blokada eksportu `export[:<inst>]` |
| terminal MT5 | użytkownik | dane, konto, zlecenia | tylko przez `mt5/worker.MT5Worker` |

## 2. Pakiety per warstwa i ich zależności

Komponent = pakiet albo moduł najwyższego poziomu `masterquo`. Kolumna „importy modułowe” – zależności w czasie importu; „tylko importy
leniwe / dynamiczne” – zależności wyłącznie przez importy w funkcjach albo `import_module` / `__import__` z literałem (często na żądanie
API / CLI). Linie = suma linii plików `.py` komponentu. Indeks górny `Lk` oznacza zależność do warstwy
WYŻSZEJ (krawędź w górę, lista w §3). Pominięto wspólne narzędzia `paths`, `timeutil`, `version`.

**L0 liście** (21 komponentów, 30 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `assets` | 2 | 395 | – | – |
| `config` | 1 | 1000 | – | quant<sup>L4</sup>, strategies<sup>L3</sup> |
| `contracts` | 4 | 391 | – | – |
| `costs` | 4 | 600 | – | – |
| `events` | 1 | 119 | – | db<sup>L1</sup> |
| `localapi` | 1 | 87 | – | config |
| `locks` | 1 | 375 | registry_io | – |
| `masterquo` | 1 | 4 | – | – |
| `media` | 2 | 52 | – | – |
| `paths` | 1 | 71 | – | – |
| `prefs` | 1 | 124 | db<sup>L1</sup>, strategies<sup>L3</sup> | – |
| `presets` | 1 | 78 | – | config |
| `procs` | 1 | 181 | – | locks |
| `registry_io` | 1 | 122 | – | – |
| `resources` | 2 | 482 | sysres | – |
| `runtimes` | 1 | 99 | – | – |
| `secrets_store` | 1 | 125 | – | – |
| `settings_store` | 1 | 50 | – | – |
| `sysres` | 1 | 144 | – | – |
| `timeutil` | 1 | 71 | – | – |
| `version` | 1 | 14 | – | – |

**L1 dane** (9 komponentów, 36 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `data` | 3 | 453 | – | – |
| `db` | 2 | 135 | – | – |
| `licensing` | 9 | 1171 | – | – |
| `marketdata` | 5 | 807 | data | diagnostics<sup>L5</sup>, forecast<sup>L4</sup>, locks, mt5 |
| `markets` | 5 | 1013 | db, engine<sup>L3</sup>, indicators<sup>L2</sup>, strategies<sup>L3</sup> | orderflow<sup>L2</sup> |
| `mt5` | 6 | 1974 | config | stats |
| `news` | 2 | 137 | – | – |
| `notify` | 3 | 756 | config | – |
| `stats` | 1 | 281 | – | – |

**L2 analizy** (7 komponentów, 61 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `analysis` | 12 | 2154 | indicators | – |
| `analytics` | 17 | 2890 | – | config, db, extind<sup>L4</sup>, secrets_store |
| `indicators` | 12 | 1921 | – | analytics, lab<sup>L4</sup> |
| `orderflow` | 3 | 329 | – | – |
| `plans` | 3 | 410 | – | sh<sup>L3</sup> |
| `svp` | 4 | 895 | zones | analytics |
| `zones` | 10 | 2655 | analysis, analytics, indicators | – |

**L3 rdzeń handlowy** (7 komponentów, 88 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `baskets` | 8 | 3680 | orderflow | evaluation<sup>L4</sup> |
| `decision` | 5 | 1010 | – | config, db, evaluation<sup>L4</sup>, quant<sup>L4</sup>, risk, sh, tsfm<sup>L4</sup> |
| `engine` | 15 | 2983 | analysis, data, db, risk, stats, strategies | analytics, extind<sup>L4</sup>, indicators, scalp<sup>L4</sup> |
| `execution` | 7 | 2163 | config, db, mt5, risk | sh |
| `risk` | 4 | 486 | costs | – |
| `sh` | 25 | 8223 | costs, data, db, strategies | analysis, baskets, engine, kronos<sup>L4</sup>, lab<sup>L4</sup>, mm<sup>L4</sup>, modelhub<sup>L4</sup>, montecarlo<sup>L4</sup>, mt5, quant<sup>L4</sup>, svp, trainhub<sup>L4</sup>, tsfm<sup>L4</sup> |
| `strategies` | 24 | 3673 | analysis, db, indicators | – |

**L4 SHADOW / badania / modele** (18 komponentów, 245 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `apollo` | 6 | 730 | indicators | mm |
| `evaluation` | 9 | 1511 | analytics, costs, mm, sh, stats | baskets, ml, scalp |
| `extind` | 8 | 1519 | scalp | config, db, forecast |
| `features` | 3 | 1110 | – | config, extind, lab, ml, mm, modelhub, quant, research, scalp, sh, strategies, trainhub, zones |
| `forecast` | 6 | 1493 | data | config, db, diagnostics<sup>L5</sup>, licensing, locks, marketdata, mt5, runtimes, training<sup>L5</sup> |
| `kronos` | 7 | 1855 | contracts, data | ledgers, licensing, runtimes |
| `lab` | 56 | 15612 | analysis, analytics, extind | assets, db, ml, registry_io, scalp, sh, strategies |
| `ledgers` | 3 | 686 | – | apollo |
| `ml` | 17 | 4370 | db, strategies, zones | analytics, config, contracts, execution, extind, locks, mt5, risk, scalp, training<sup>L5</sup> |
| `mm` | 32 | 6627 | lab | mt5, registry_io, scalp, stats, strategies |
| `modelhub` | 35 | 11204 | contracts, mm, quant | agent<sup>L5</sup>, analysis, analytics, api<sup>L5</sup>, apollo, assets, baskets, config, db, engine, evaluation, events, extind, forecast, indicators, kronos, lab, locks, marketdata, ml, montecarlo, mt5, news, procs, registry_io, research, risk, runtime<sup>L5</sup>, runtimes, scalp, sh, strategies, svp, trainhub, training<sup>L5</sup>, tsfm, zones |
| `montecarlo` | 6 | 892 | data, quant | forecast, registry_io |
| `quant` | 16 | 5959 | costs, data, kronos, modelhub, settings_store, tsfm | config, lab, locks, marketdata, mm, procs, registry_io, runtimes, sh, trainhub, training<sup>L5</sup> |
| `research` | 9 | 2366 | – | modelhub |
| `scalp` | 12 | 3054 | analysis, costs | analytics, config |
| `trader_life_game` | 3 | 1074 | – | – |
| `trainhub` | 10 | 2211 | contracts, marketdata, quant | config, locks, mt5, registry_io, training<sup>L5</sup>, zones |
| `tsfm` | 7 | 2405 | contracts, kronos | ledgers, licensing, marketdata, resources, runtimes |

**L5 kompozycja** (13 komponentów, 92 modułów)

| Komponent | Moduły | Linie | Importy modułowe (bez paths / timeutil / version) | Tylko importy leniwe / dynamiczne |
|---|---|---|---|---|
| `__main__` | 1 | 488 | localapi | analysis, analytics, api, config, db, diagnostics, exports, extind, forecast, lab, licensing, ml, mm, modelhub, montecarlo, quant, runtime, scalp, secrets_store, sh, studio, train_all, trainhub, training |
| `agent` | 5 | 1339 | db | analytics, extind, lab, mm, strategies |
| `api` | 46 | 6266 | config, desktop, execution, licensing, media, presets, secrets_store, stats, sysres | analysis, analytics, apollo, baskets, engine, evaluation, exports, extind, forecast, indicators, kronos, lab, marketdata, markets, ml, mm, modelhub, montecarlo, notify, orderflow, plans, prefs, procs, quant, research, resources, runtime, scalp, sh, strategies, studio, svp, trader_life_game, trainhub, training, tsfm, wf32_services, zones |
| `bootstrap` | 1 | 300 | – | quant, tsfm |
| `desktop` | 1 | 164 | – | – |
| `diagnostics` | 1 | 411 | – | config, data, db, mt5, secrets_store |
| `exports` | 6 | 1523 | secrets_store | apollo, baskets, bootstrap, evaluation, forecast, lab, localapi, markets, ml, notify, orderflow, trader_life_game |
| `runtime` | 1 | 539 | agent, config, data, db, engine, events, execution, markets, mt5, news, notify, prefs, secrets_store | analytics, api, assets, baskets, bootstrap, decision, evaluation, extind, forecast, indicators, kronos, lab, licensing, ml, mm, modelhub, montecarlo, presets, procs, quant, research, resources, scalp, sh, stats, studio, svp, trainhub, training, tsfm, upgrade, wf32_services, zones |
| `studio` | 11 | 1877 | locks, training | analytics, config, indicators, localapi, marketdata, modelhub, mt5, quant, trainhub |
| `train_all` | 1 | 67 | localapi, training | – |
| `training` | 13 | 3891 | contracts, locks | config, db, diagnostics, forecast, lab, localapi, marketdata, ml, mt5, procs, registry_io, research, runtimes, sh, tsfm |
| `upgrade` | 4 | 610 | – | baskets, config, kronos, modelhub, quant, sh, strategies, trainhub, tsfm |
| `wf32_services` | 1 | 157 | – | apollo, baskets, markets, mm, mt5, notify, orderflow, sh, stats, trader_life_game |

**Silnie spójne składowe** (ten sam graf): importy modułowe – tylko `{modelhub, quant}` na poziomie pakietów i żaden cykl w czasie importu
między modułami (`tests/test_arch146_architecture.py::TestNoImportCycles`); wszystkie importy razem – jedna składowa 46 z 75 komponentów
(poza nią m.in. 17 z 21 liści L0 – w składowej są `config`, `localapi`, `prefs`, `presets`: przez leniwe `config -> quant.ids` /
`strategies.ids` (`config.py:319`, `:346`, `:834`, `:844`), modułowe `prefs -> strategies.registry` (`prefs.py:21`) i importy zwrotne
`localapi -> config`, `presets -> config`; dalej `data`, `db`, `risk`, `licensing`, `news`, `stats`, `orderflow`, `features`, `trader_life_game`,
`__main__`, `desktop`, `train_all`).

## 3. Krawędzie w górę (baseline)

`tests/data/layer_baseline.json`: **50 par** (początek Etapu 4: 63). 44 to importy leniwe (FUNCTION), 6 – modułowe. Klucz = para modułów,
linie informacyjnie. Nowa para = błąd `TestLayerGuard`; para usunięta tylko informuje.

| Kategoria | Par | Uzasadnienie (dlaczego zostaje) |
|---|---|---|
| A. liście L0 → wyżej | 5 | walidacja identyfikatorów i zapis w bazie z modułów bazowych: `config` czyta liście bez importów `quant/ids.py` (walidacja `decision.required_models`, `config.py:834`, `:844`) i `strategies/ids.py` (`config.py:319`, `:346`, I0083); `events.AppLog.write` zapisuje do bazy (`events.py:101`); `prefs` – preferencje konta w bazie i rejestr strategii (modułowo, `prefs.py:20-21`). Kandydaci na przeniesienie liści do L0 (`strategies.ids`, `quant.ids`) – poza Etapem 4 |
| B. dane L1 → wyżej | 9 | eksport i źródła MT5 (`marketdata/export.py`, `sources.py`) używają zegara serwera z `diagnostics` i pomocników eksportu `forecast/export` (`NoOrders`, prowizja, pomiar przesunięcia); `markets` (skaner innych rynków) uruchamia strategie (`markets/signals.py:28`) i strefy wolumenu `engine.volzones` (`markets/analysis.py:13`), wskaźniki z `indicators.series` (`markets/analysis.py:16`, Etap 4 zamiast `strategies.indicators`), zdolności orderflow (`markets/universe.py:139`, `:231`) |
| C. analizy L2 → wyżej | 5 | CLI płynności korzysta z pomocników extind (`analytics/liquidity_cli.py:51`, `:57`); dwa wskaźniki sięgają po implementacje laboratorium (`indicators/avwap.py:148` → `lab.context_ind.smc`, `indicators/smoothing.py:113` → `lab.flow_context.ma` – moduły lab z `pickle`, nie przeniesione); `plans` rozpoznaje koszyk SH (`plans/service.py:69`, `:114`) |
| D. rdzeń L3 → modele L4 | 19 | odbiorcy modeli w ścieżkach decyzji (zawsze leniwie, rola tylko zaostrza): koordynator – `quant.ids`, `tsfm.predictions`, `evaluation.contract` (`decision/coordinator.py:67`, `:372`, `:377`); silnik A – kontekst extind / scalp dla agenta (`engine/service.py:695-696`); SH – kontekst laboratorium (`sh/context.py:104`, `:173-175`, `:193-194`), wiersze rejestru modeli (`sh/models.py:203`, `:270`, `:297`, `:365`, `:427`), odbiorcy Kronos / TSFM / rodzin (`sh/service.py:331`, `:445`, `:601`, `:619`), Monte Carlo w kalkulatorze scenariusza (`sh/scenario.py:72`); koszyki – widok ekspozycji (`baskets/service.py:580`). Docelowo porty wstrzykiwane przez `runtime` (wzorzec `sh.predictions_provider`) – osobny krok |
| E. modele L4 → kompozycja L5 | 12 | pomocniki orkiestratora treningu (budżet RAM i limity procesu potomnego `training.core`: `ml/service.py:376` i `quant/service.py:751` – `limit_child`, `modelhub/families/service.py:320` – `limit_child`, `trainhub/jobs.py:290` – `_job_limit`, `ram_budget_mb`, `:309` – `close_job`; tożsamość procesu: `modelhub/families/service.py:844` – `_pid_alive`, alias `locks.pid_alive` w `training/core.py:145`, `families/service._alive` nieprzepięte na `locks`; `training.requirements`: `forecast/export.py:692`), zegar serwera `diagnostics` (`forecast/export.py:190`, `:199`, `:297`, `:413`), `models check --live` buduje `Runtime(demo=True)` (`modelhub/check.py:135`, `:141`), moduły smoke ćwiczą agenta, `training.cli` i `wf32_routes` (`modelhub/smoke/ml.py:81`, `:515-517`, `modelhub/smoke/lab.py:201`). Przeniesienie pomocników RAM do L0 – osobny krok (not_done obszaru trening) |

Pełna lista (źródło → cel, warstwy, rodzaj, linie):

| Kat. | Źródło | Cel | Warstwy | Rodzaj | Linie w źródle |
|---|---|---|---|---|---|
| A | `config` | `quant.ids` | L0 → L4 | FUNCTION | 834, 844 |
| A | `config` | `strategies.ids` | L0 → L3 | FUNCTION | 319, 346 |
| A | `events` | `db.database` | L0 → L1 | FUNCTION | 101 |
| A | `prefs` | `db.database` | L0 → L1 | MODULE | 20 |
| A | `prefs` | `strategies.registry` | L0 → L3 | MODULE | 21 |
| B | `marketdata.export` | `diagnostics` | L1 → L5 | FUNCTION | 56, 88 |
| B | `marketdata.export` | `forecast.export` | L1 → L4 | FUNCTION | 57, 251 |
| B | `marketdata.sources` | `diagnostics` | L1 → L5 | FUNCTION | 97 |
| B | `marketdata.sources` | `forecast.export` | L1 → L4 | FUNCTION | 67, 77 |
| B | `markets.analysis` | `engine.volzones` | L1 → L3 | MODULE | 13 |
| B | `markets.analysis` | `indicators.series` | L1 → L2 | MODULE | 16 |
| B | `markets.signals` | `strategies.adapter` | L1 → L3 | MODULE | 28 |
| B | `markets.signals` | `strategies.registry` | L1 → L3 | MODULE | 28 |
| B | `markets.universe` | `orderflow.trades` | L1 → L2 | FUNCTION | 139, 231 |
| C | `analytics.liquidity_cli` | `extind.cli` | L2 → L4 | FUNCTION | 51 |
| C | `analytics.liquidity_cli` | `extind.trainer` | L2 → L4 | FUNCTION | 57 |
| C | `indicators.avwap` | `lab.context_ind.smc` | L2 → L4 | FUNCTION | 148 |
| C | `indicators.smoothing` | `lab.flow_context.ma` | L2 → L4 | FUNCTION | 113 |
| C | `plans.service` | `sh.hedge_fsm` | L2 → L3 | FUNCTION | 69, 114 |
| D | `baskets.service` | `evaluation.exposure` | L3 → L4 | FUNCTION | 580 |
| D | `decision.coordinator` | `evaluation.contract` | L3 → L4 | FUNCTION | 377 |
| D | `decision.coordinator` | `quant.ids` | L3 → L4 | FUNCTION | 67 |
| D | `decision.coordinator` | `tsfm.predictions` | L3 → L4 | FUNCTION | 372 |
| D | `engine.service` | `extind.knowledge` | L3 → L4 | FUNCTION | 695 |
| D | `engine.service` | `scalp.indicators` | L3 → L4 | FUNCTION | 696 |
| D | `sh.context` | `lab.context_ind.fractal` | L3 → L4 | FUNCTION | 173 |
| D | `sh.context` | `lab.context_ind.smc` | L3 → L4 | FUNCTION | 174, 193 |
| D | `sh.context` | `lab.context_ind.vamd` | L3 → L4 | FUNCTION | 175, 194 |
| D | `sh.context` | `lab.market_v2` | L3 → L4 | FUNCTION | 104 |
| D | `sh.models` | `lab.protocol` | L3 → L4 | FUNCTION | 270 |
| D | `sh.models` | `mm.artifacts` | L3 → L4 | FUNCTION | 297 |
| D | `sh.models` | `modelhub.aggregate` | L3 → L4 | FUNCTION | 427 |
| D | `sh.models` | `quant.ids` | L3 → L4 | FUNCTION | 203 |
| D | `sh.models` | `trainhub.registry` | L3 → L4 | FUNCTION | 365 |
| D | `sh.scenario` | `montecarlo.engine` | L3 → L4 | FUNCTION | 72 |
| D | `sh.service` | `kronos.predictions` | L3 → L4 | FUNCTION | 601 |
| D | `sh.service` | `modelhub.families.service` | L3 → L4 | FUNCTION | 331, 445 |
| D | `sh.service` | `tsfm.predictions` | L3 → L4 | FUNCTION | 619 |
| E | `forecast.export` | `diagnostics` | L4 → L5 | FUNCTION | 190, 199, 297, 413 |
| E | `forecast.export` | `training.requirements` | L4 → L5 | FUNCTION | 692 |
| E | `ml.service` | `training.core` | L4 → L5 | FUNCTION | 376 |
| E | `modelhub.check` | `runtime` | L4 → L5 | FUNCTION | 135, 141 |
| E | `modelhub.families.service` | `training.core` | L4 → L5 | FUNCTION | 320, 844 |
| E | `modelhub.smoke.lab` | `training.cli` | L4 → L5 | FUNCTION | 201 |
| E | `modelhub.smoke.ml` | `agent.schema` | L4 → L5 | FUNCTION | 516 |
| E | `modelhub.smoke.ml` | `agent.service` | L4 → L5 | FUNCTION | 515 |
| E | `modelhub.smoke.ml` | `agent.tools` | L4 → L5 | FUNCTION | 517 |
| E | `modelhub.smoke.ml` | `api.wf32_routes` | L4 → L5 | FUNCTION | 81 |
| E | `quant.service` | `training.core` | L4 → L5 | FUNCTION | 751 |
| E | `trainhub.jobs` | `training.core` | L4 → L5 | FUNCTION | 290, 309 |

**Zmiana w Etapie 4: 63 → 50.** Usunięte (14): `forecast.dataset_state`, `modelhub.families.base`, `procs` → `training.core`; `forecast.export`,
`marketdata.export` → `studio.lock`; `ml.offline`, `ml.service` → `training.promotion`; `modelhub.families.run`, `trainhub.pipeline`,
`trainhub.registry` → `training.dataset_ref` (obszar trening: `locks.py`, `contracts/`); `zones.hlze` → `strategies.base` i
`strategies.indicators`, `zones.market`, `markets.analysis` → `strategies.indicators` (obszar cykl: `indicators/view.py`,
`indicators/series.py`). Dodana (1): `markets.analysis -> indicators.series` (L1→L2 zamiast L1→L3, te same funkcje). Obszary koszty, cechy
+ ledgery, producenci, DQ, composition root i routery API nie dodały żadnej pary (`api/routes/*` jest w warstwie `api`, L5).

## 4. Punkty integracji producentów

Jedno źródło id: `quant/ids.py` (moduł bez importów wewnętrznych – tylko `re`, `quant/ids.py:26`; dlatego importują go leniwie nawet L0
`config` i L3 `decision` / `sh`). `PRODUCERS` (`quant/ids.py:345-371`) = 126 id → tabela, która je deklaruje: `EXTRA_PRODUCERS` 34,
`ALIASES` 30, `RULES` 13, `FAMILY_OWNED` 12, `GROUPS[lab]` 11, `MM_MODULES` 11, `SERVICES` 9, `GROUPS[si_move]` 5, `NOT_IMPLEMENTED` 1.

| Widok / konsument | Co bierze z `quant/ids` | Gdzie widać | Uwagi |
|---|---|---|---|
| `sh/models.py` (`REGISTRY` 40 wierszy, `probe`, `matrix` `sh/models.py:197`, `:458`) | `mm_artifact_of`, `TSFM_MODELS` (`sh/models.py:298`, `:329`; import leniwy `:203`) | `/api/v1/sh`, `/api/v1/telemetry` (`api/routes/sh.py:32-67`), odbiorca SH `MatrixCache` (`runtime.py:271-272`) | role SH statyczne; StatusAdapter / UseAdapter nie istnieją (not_done) |
| `modelhub/catalog.py` (`build` `modelhub/catalog.py:207`) | `sh_row_id`, `mm_module_id`, `CATALOG_ROWS` (`modelhub/catalog.py:96-208`); kategoria RULE z ról wierszy SH (`RULE_ROLES` `modelhub/catalog.py:89`, `:219`) | `/api/v1/models/catalog` (`api/routes/models.py:22`) | kategoria `MODEL_PRETRAINED` → TRAINABLE w katalogu (`CAT_FROM_INV`) różni się od wierszy SH (kontrakt panelu – bez zmian) |
| `mm/inventory.py` (`MODULES` 20, `merge_run` `mm/inventory.py:215`) | nic nie importuje; id kanoniczne modułu wyprowadza `quant/ids.mm_module_id` (alias `mm:*` albo wpis `MM_MODULES`) w `quant/inventory` i `modelhub/catalog` | `/api/v1/mm/status` (`mm/service.py:118`) | widok bez zmiany kodu w Etapie 4 |
| `quant/inventory.py` (`build` `quant/inventory.py:438`) | każdy wpis = id `PRODUCERS` albo wiersz `group:<id>`: 129 wpisów (126 + 3 grupy) | `/api/v1/quant/inventory`, `docs/quant/INVENTORY.*` (`python -m masterquo.quant.cli inventory`) | opisy w `_ANALYSIS`, `_NOT_IMPLEMENTED` kluczowane id |
| `tools/model_map.py` (`build` `tools/model_map.py:210`) | wiersze z `quant/inventory.build()` | `MAPA_MODELI_I_TRENINGU.{md,json}` | nakładka opisowa kluczowana starymi id przez `CANON` (`tools/model_map.py:180-183`) i reguły `LAB_` / `TH_` w `_canon` (`tools/model_map.py:188-195`) – tabela aliasów nazwa → id kanoniczne poza `quant/ids` (uwaga recenzji, not_done) |
| `modelhub/check.py` (`models check`) | lista producentów z `quant/inventory.build()` (`modelhub/check.py:53-54`) | `docs/arch146/ETAP3_MODELE.md` (generowany), `43_MODELE_KONTROLA.bat` | walidacja rekordów PMW-PRED-2 (`modelhub/check.py:162`) |
| `decision/coordinator.py`, `config.py` | `canonical` (`decision/coordinator.py:67-68`), `unknown_required` (`config.py:834-845`) | ostrzeżenie o nieznanych `decision.required_models`, status koordynatora | dopasowanie REQUIRED po id kanonicznym |
| `modelhub/families/service.py`, `modelhub/families/run.py` | `TRAINHUB_FAMILY_ALIASES`, `EVENT_GRU_FAMILY` (`DELEGATED`, `delegated()`) | rodziny modeli | – |

Kopie list id poza `quant/ids` (wskazane w Etapie 4, niezmienione – inne obszary): `training/pepe_center.py:326-327`
(`TH_RF`, `TH_XGB`, `TH_SVM`, `SEQ_GRU_EVENT`), `api/routes/kronos_tsfm.py:149` (`_ts_mid`: modele TSFM), `sh/service.py:620` (odbiorcy TSFM,
obszar chroniony SH), `mm/service.py:34` (artefakty MM), `quant/adapters.py:30` (`SETUP_SCOPED`), `tools/integration_matrix.py:123`
(`FAMILIES`). Wpis `quant/ids.EXTRA_PRODUCERS['lab:M42_trade_pad']` wskazuje plik `api/app.py`, choć handler jest w
`api/routes/trading.py` (`quant/ids.py:111-114`).

## 5. Domeny tras API

`create_app(rt, port)` (`api/app.py:70-187`) montuje: 5 tras strony / sesji w `api/app.py`, 47 bloków `register(app, ctx)` z 35 modułów
`api/routes/*.py` w kolejności `api/routes/__init__.REGISTRATION` (`api/routes/__init__.py:62-110`), potem `wf32_routes` i `export_routes`
(`api/app.py:183-186`); `owner_routes` montuje blok licencji tylko w edycji OWNER (`api/routes/licensing.py:28-30`). Razem 522 trasy w edycji
OWNER, 513 w edycji CLIENT (9 tras `owner_routes` tylko OWNER). Metody: GET 290, POST 199, PUT 20, DELETE 9, PATCH 3, WS 1.

Klasy (`tools/routes_inventory.py:1-17`): **EXECUTION** – handler sięga ścieżki zleceń albo przełącza handel automatyczny (wyrażenie
`ORDER_PATH`, `tools/routes_inventory.py:41-42`); **PUBLIC** – ma klienta w repozytorium (frontend, desktop, tools, mql5, `.bat`, klient
CLI backendu); **LEGACY_UI141** – woła ją tylko zarchiwizowany panel 1.41 (`archive/ui_1_41`); **INTERNAL** – brak klienta (tylko testy albo
nic). Nic nie jest usuwane ani blokowane.

| Moduł | Trasy | EXECUTION | PUBLIC | LEGACY_UI141 | INTERNAL | metody |
|---|---|---|---|---|---|---|
| `api/routes/agent.py` | 7 | – | 2 | 5 | – | GET 3, POST 4 |
| `api/routes/analytics.py` | 24 | – | 1 | 15 | 8 | DELETE 1, GET 13, POST 10 |
| `api/routes/appearance.py` | 3 | – | 1 | – | 2 | GET 2, POST 1 |
| `api/routes/baskets.py` | 12 | – | 5 | – | 7 | DELETE 1, GET 6, POST 3, PUT 2 |
| `api/routes/core.py` | 5 | – | 4 | 1 | – | GET 5 |
| `api/routes/evaluation.py` | 4 | – | 3 | – | 1 | GET 4 |
| `api/routes/families.py` | 11 | – | 9 | 1 | 1 | GET 5, POST 6 |
| `api/routes/history_export.py` | 5 | – | – | 4 | 1 | GET 3, POST 2 |
| `api/routes/indicators.py` | 9 | – | 5 | 3 | 1 | DELETE 1, GET 6, POST 2 |
| `api/routes/kronos_tsfm.py` | 31 | – | 8 | 21 | 2 | GET 13, POST 15, PUT 3 |
| `api/routes/lab.py` | 22 | – | 6 | 13 | 3 | DELETE 1, GET 13, PATCH 1, POST 6, PUT 1 |
| `api/routes/licensing.py` | 3 | – | 3 | – | – | GET 1, POST 2 |
| `api/routes/liquidity.py` | 6 | – | 1 | 5 | – | GET 3, POST 1, PUT 2 |
| `api/routes/market.py` | 23 | – | 8 | 9 | 6 | GET 18, POST 5 |
| `api/routes/ml.py` | 21 | – | 6 | 10 | 5 | GET 8, POST 13 |
| `api/routes/mm.py` | 5 | – | 2 | 1 | 2 | GET 4, POST 1 |
| `api/routes/models.py` | 3 | – | 3 | – | – | GET 3 |
| `api/routes/montecarlo.py` | 4 | – | 3 | 1 | – | GET 3, POST 1 |
| `api/routes/nss.py` | 10 | – | – | 10 | – | GET 4, POST 6 |
| `api/routes/quant.py` | 14 | – | 12 | 1 | 1 | GET 6, POST 7, PUT 1 |
| `api/routes/research.py` | 10 | – | 7 | – | 3 | GET 5, POST 4, PUT 1 |
| `api/routes/scalp.py` | 5 | – | 2 | 2 | 1 | GET 5 |
| `api/routes/settings.py` | 4 | – | 4 | – | – | GET 1, POST 2, PUT 1 |
| `api/routes/sh.py` | 21 | 1 | 13 | 7 | – | GET 16, POST 5 |
| `api/routes/strategy.py` | 11 | – | 6 | 3 | 2 | GET 6, POST 5 |
| `api/routes/structure.py` | 41 | – | 1 | 31 | 9 | GET 32, POST 9 |
| `api/routes/studio.py` | 5 | – | 4 | – | 1 | DELETE 1, GET 2, POST 2 |
| `api/routes/svp.py` | 24 | – | 9 | 6 | 9 | DELETE 2, GET 11, PATCH 2, POST 9 |
| `api/routes/system.py` | 10 | – | 4 | 6 | – | GET 4, POST 6 |
| `api/routes/telegram.py` | 6 | – | – | 6 | – | GET 2, POST 3, PUT 1 |
| `api/routes/trading.py` | 18 | 9 | 3 | 5 | 1 | GET 2, POST 16 |
| `api/routes/trainhub.py` | 20 | – | 15 | 3 | 2 | GET 10, POST 10 |
| `api/routes/training.py` | 23 | – | 6 | 16 | 1 | GET 12, POST 10, PUT 1 |
| `api/routes/ws.py` | 1 | – | 1 | – | – | WS 1 |
| `api/routes/zones.py` | 10 | – | 5 | 2 | 3 | GET 7, POST 3 |
| `api/app.py` | 5 | – | 2 | – | 3 | GET 5 |
| `api/export_routes.py` | 4 | – | 1 | – | 3 | GET 3, POST 1 |
| `api/owner_routes.py` | 9 | – | 9 | – | – | DELETE 1, GET 3, POST 5 |
| `api/wf32_routes.py` | 73 | – | 38 | – | 35 | DELETE 1, GET 41, POST 24, PUT 7 |
| **razem** | **522** | **10** | **212** | **187** | **113** | |

Trasy EXECUTION (10): `POST /api/v1/auto`, `/execute`, `/lab/tradepad/execute`, `/manual/intents/{iid}/execute`,
`/manual/intents/{iid}/manage`, `/mode`, `/mode/primary-path`, `/positions/close`, `/positions/{ticket}/adopt` (wszystkie
`api/routes/trading.py`) i `/sh/plans/{pid}/close` (`api/routes/sh.py`). Bez klienta w repozytorium: 7 (`execution_without_client`
w inwentarzu); kontrakt sesja + CSRF + Origin sprawdza `TestRouteInventory`.

## 6. Środowiska modeli (`runtimes.py`)

Jeden rejestr 7 osobnych środowisk Pythona (I0117; dwie listy folderów venv zostały poza nim – niżej): `ENVIRONMENTS` (`runtimes.py:26-34`), kolejność kandydatów interpretera
`python_candidates` (zmienna → ścieżka z ustawień → `<root>/<venv>/Scripts/python.exe` → `<root>/<venv>/bin/python`, `runtimes.py:43-47`),
`find_python` (`runtimes.py:50-52`), wspólny budżet RAM procesu treningu `DEFAULT_RAM_BUDGET_MB = 8192` (`runtimes.py:23`; zmienna
`MQ_RAM_BUDGET_MB`), lista zmiennych procesu `ENV_VARS` (`runtimes.py:57-87`) renderowana do `.env.example` (`env_example_section`).

| Środowisko | Folder venv | Zmienna | Ustawienie z interpreterem | Pakiet procesu (`backend/`) | Kto uruchamia |
|---|---|---|---|---|---|
| candles | `.venv_candles` | `MQ_CANDLES_PYTHON` | `forecast.python_path` (config.json) | `gold_candles_runtime` (+ `gold_candles`) | `forecast/service.py:44`, `:100`; trening złota / scalp |
| kronos | `.venv_kronos` | `MQ_KRONOS_PYTHON` | `python_path` (`data/kronos/settings.json`) | `kronos_runtime` | `kronos/settings.py:111-115`, `kronos/service.py` |
| chronos2 | `.venv_chronos2` | `MQ_CHRONOS2_PYTHON` | `models.chronos2.python_path` (`data/tsfm/settings.json`) | `tsfm_runtime` | `tsfm/settings.py:243-247`, `tsfm/service.py:190-206` |
| granite_ttm | `.venv_granite` | `MQ_GRANITE_TTM_PYTHON` | `models.granite_ttm.python_path` | `tsfm_runtime` | jw. |
| tirex2 | `.venv_tirex2` | `MQ_TIREX2_PYTHON` | `models.tirex2.python_path` | `tsfm_runtime` | jw. |
| tabicl | `.venv_tabicl` | `MQ_TABICL_PYTHON` | – | `tabicl_runtime` | `quant/tabicl.py:80-83`, `:421` |
| deep | `.venv_deep` | `MQ_DEEP_PYTHON` | – | `deep_runtime` | `modelhub/families/deep.py:38-39` |

Moduły `forecast/service.py:44`, `training/core.py:461`, `quant/tabicl.py:83` i `modelhub/families/deep.py:39` wołają
`runtimes.find_python`; `kronos/settings.py:112` i `tsfm/settings.py:244` wołają `runtimes.python_candidates` i mają własne `find_python`
(`kronos/settings.py:115-116`, `tsfm/settings.py:247-248`). Poza rejestrem zostały dwie listy folderów venv:
* SDformerFlow nie ma własnego wpisu w `ENVIRONMENTS`: `research/service.torch_python` (`research/service.py:169-176`; wołają ją `:482`,
  `:519`, `:608`) szuka torch w 6 venv modeli we własnej kolejności (`.venv_deep`, `.venv_tirex2`, `.venv_tabicl`, `.venv_chronos2`,
  `.venv_kronos`, `.venv_granite`; w każdym `Scripts/python.exe`, potem `bin/python`), a `MQ_SDF_PYTHON` (`runtimes.py:59`) czyta dopiero
  na końcu, jako ostatnią możliwość (`research/service.py:176`) – zmienna nie zastępuje znalezionego venv;
* `modelhub/check.ENV_VENVS` (`modelhub/check.py:39`) – druga kopia listy 7 folderów venv (`models check`).

Pakiety `backend/*_runtime` nie należą do grafu `tools/cycles.py` (analizuje tylko `backend/masterquo`);
`models check` uznaje producenta za NIEZWERYFIKOWANY, gdy jego środowiska brak (`modelhub/check.py:1-25`).
