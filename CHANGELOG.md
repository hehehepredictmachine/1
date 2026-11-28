# CHANGELOG

## 1.46.1 – Apollo23: jedna architektura, weryfikacja i naprawa modeli, fala napraw z triażu

Data: 2026-11-28. Gałąź: `claude/architektura-modele-146`.

Dokumentacja:
- raport końcowy: **`docs/arch146/ETAP5_RAPORT.md`**;
- opis etapów w `docs/arch146/`: ETAP0 (stan wyjściowy), ETAP1 (diagnoza 140 pozycji), ETAP2 (projekt i decyzje D1–D23), ETAP3 (tabela
  modeli), ETAP4_KONSOLIDACJA (z równoległej gałęzi dokumentacji Etapu 5, commit `a07b1c4`, scalonej w `4c0dcb1`), ETAP5_RAPORT.

Zasady:
- LIVE, Execution Lock i `start_mode` nietknięte: tryb wykonania, `start_mode` i `live_autobind` bez zmian;
- w ścieżce zleceń nie ma nowego zlecenia otwierającego (po stronie wejść są tylko dodatkowe odmowy przed wysłaniem). Inne wejścia niż
  dziś mogą się pojawić tylko pośrednio: przez efekt drugiego rzędu ścieżki A (selektor może wybrać i, po dzisiejszych bramkach,
  wykonać inny ważny setup; niżej i `docs/arch146/ETAP5_RAPORT.md` §3), po retreningu i aktywacji nowego modelu – jawnej (Quant,
  rodziny, TrainHub) albo wykonanej przez runner treningu (`training run` z profilem PELNY_TRENING, domyślnym: zwalidowane prognozy
  złota i scalp A, lab według reguły runnera; w runie bez `--tasks`, np. z `22_TRENUJ_WSZYSTKIE_MODELE.bat`, także promocja master
  models – wskaźnik SHADOW, w tym Event GRU, wejście MetaModelu Quant – i modeli SH (`sh_tp_model`); kalibrator Monte Carlo bez wpływu
  na decyzje, D11; `training/runner.py`: `t_activate`, `t_master_models`, `t_sh_models`, `t_monte_carlo`; raport §1) – lub po
  promocji (legacy ML, także w runnerze) albo, przy skonfigurowanym agencie, przez jego inne wejście (strefy S/R I0757, poziomy IQ
  I0180 / I0728 i pole `confirmed_at` I0729, widok narzędzi z chwili oceny z blokiem `after_as_of` I0756, stan migawki PMW-IND-1
  zamiast READY I0186, `poc_migration_bins` profilu PMW-IND w `get_pmw_indicators` = null zamiast 0 w pierwszych < 4 świecach sesji
  I0837): te pozycje nie zmieniają reguł bramki AI, ale weta agenta w polityce VETO mogą się zmienić w obie strony
  (`docs/arch146/ETAP5_RAPORT.md` §1, §2.1, §2.4, §2.5, §4.4).
  Są też nowe wysyłki zamykające i modyfikujące istniejące pozycje: ponowienia I0779, I0739, I0740, I0814 (redukcja hedge CAP) i
  I0815 (reszta częściowo wykonanej nogi TP), wznowione zarządzanie planami SH po wyniku OK bez wolumenu (I0812) i zarządzanie I0745
  (`docs/arch146/ETAP5_RAPORT.md` §2.7);
- `backend/vendor/` bez zmian;
- kontrakty publiczne bez zmian, są tylko dodatki;
- golden replay ścieżki A i 20 wariantów SH jest identyczny z Etapem 0 poza jedną opisaną zmianą ścieżki A (niżej);
- Etap 4 jest identyczny względem stanu po falach napraw.

* **Kroki operacyjne po aktualizacji** (pełne opisy: `docs/arch146/ETAP5_RAPORT.md` §2.0). Polecenia `quant train / list / activate /
  rollback / mode`, `trainhub` i `families` (poza `import-corpus`) wymagają jawnego `--instrument` (bez niego kod 2), a
  `indicator-context`, `structure-intelligence`, `ml-scalp` i `neural-scalp` przyjmują `--asset` (domyślnie XAUUSD; `--instrument` to
  tam błąd, kod 2). Niżej XAUUSD; dla BTC: `--instrument BTC` (`quant train / list / activate / rollback`, trainhub, families) albo
  `--asset BTC` (indicator-context, structure-intelligence, ml-scalp, neural-scalp). Wyjątek: tryb Quant (`quant mode`) jest jeden
  dla obu instrumentów (niżej). `training run` trenuje domyślnie XAUUSD i BTC, więc ręczną aktywację i wybór po runnerze trzeba
  powtórzyć z `--asset BTC`:
  * **Quant w ASSIST (QFENCE).** Dotyczy tylko instalacji z jawnie włączonym ASSIST; domyślnie Quant działa w SHADOW.
    * Aktywny MetaModel wytrenowany przed 1.46.1 wstrzymuje każde nowe wejście SH i ACTIVE (`QUANT_REVALIDATION_REQUIRED`), dopóki
      jego stare klucze nie znikną z `active` (rollback) po aktywacji modelu wytrenowanego przez 1.46.1 – nowy model jest zapisany pod
      kluczem grupy `G…` i starych kluczy nie zastępuje.
    * Nowy model trenuje się wyłącznie na wierszach `PMW-QUANT-FEAT-4`. Potrzeba co najmniej DEV 300 + CAL 100 + TEST 100 wierszy na
      grupę, zwykle tygodnie.
    * Do tego czasu właściciel wybiera: zostawić wstrzymanie albo przejść na SHADOW
      (`python -m masterquo quant mode SHADOW --instrument XAUUSD`).
    * Tryb Quant (OFF / SHADOW / ASSIST) jest jeden dla obu instrumentów: `quant mode` zapisuje go w `<dane>/quant/settings.json`
      bez klucza instrumentu, więc SHADOW i ASSIST obejmują też BTC. `--instrument` przy `quant mode ASSIST` wskazuje tylko instrument,
      którego aktywny zwalidowany MetaModel jest sprawdzany przed zapisem; ASSIST i QFENCE działają na aktywnym instrumencie bota.
      Modele i `active` są osobne dla każdego instrumentu.
    * Najpierw, zaraz po aktualizacji i przed `quant train`: retreningi i aktywacja producentów, których wyniki są cechami MetaModelu
      (polecenia niżej, „Zalecane retreningi”): TrainHub – każda używana paczka TH_* (I0050; w tym TH_RF, I0667), scalp A
      (I0045/I0738; runner sam aktywuje zwalidowany run) i lab (I0855; runner aktywuje tylko według swojej reguły: zwalidowany model
      zawsze, niezwalidowany tylko wtedy, gdy aktywny model rodziny nie jest zwalidowany – inaczej zostaje dotychczasowy, a kolumna
      `lab:<RODZINA>` i I0855 się nie zmieniają). Wiersze FEAT-4 zapisane przed aktywacją nowych paczek mają w kolumnach `fc:*`
      wyniki starych paczek i trafią do treningu – ledger nie odfiltrowuje ich po czasie aktywacji producenta.
    * Potem odczekać, aż w `training_evidence.groups[].missing` (`quant status`) będzie 0, i kolejno:
      1. `python -m masterquo quant train --instrument XAUUSD`;
      2. `python -m masterquo quant activate --instrument XAUUSD --task <G…> --version <V>` – wersja ze statusem `VALIDATED_SHADOW`
         z `python -m masterquo quant list --instrument XAUUSD`; inną `activate` odrzuca (`NOT_VALIDATED`, kod 3);
      3. tylko po udanym kroku 2: `python -m masterquo quant rollback --instrument XAUUSD --task <stary task_hash>`, powtarzać, aż
         klucz zniknie z `active`. Rollback bez nowego zwalidowanego modelu zostawia tryb ASSIST bez żadnych wstrzymań Quant (jak
         SHADOW), a przy `quant:metamodel` w `decision.required_models` – BLOCK każdego nowego wejścia (MISSING);
      4. ewentualnie `python -m masterquo quant mode ASSIST --instrument XAUUSD --confirm` (włącza ASSIST dla obu instrumentów).

      Kroki 1–3 dla BTC tak samo z `--instrument BTC`. Ten sam retrening zdejmuje ostrzeżenie D21.
  * **Kontekst wskaźników (`SCALP_INDICATOR_CONTEXT_V2`).** Stare artefakty abstynują (ABSTAIN). Retrening:
    `python -m masterquo indicator-context train --asset XAUUSD`, także przez `python -m masterquo training run --tasks indicator_context`.
    Aktywacja zawsze ręczna, bo runner jej nie robi:
    `python -m masterquo indicator-context activate --asset XAUUSD --run <RUN> --variant <V>`.
  * **Structure Intelligence – SpikingBrain (I0787).** Stare artefakty są INCOMPATIBLE, a SI abstynuje (`ARTIFACT_REJECTED`).
    * Retrening: `python -m masterquo training run --tasks structure_intelligence` albo opcja 16 w `26_STRUCTURE_INTELLIGENCE.bat`.
    * Potem ręczny wybór nowego kandydata BAR_EVENT_V1 jako SHADOW:
      `python -m masterquo structure-intelligence select --asset XAUUSD --candidate-id <ID>` (ID z wyniku treningu albo
      `structure-intelligence report --asset XAUUSD --run <RUN>`). Bez tego SI dalej abstynuje.
  * **Zalecane retreningi** (nowa semantyka działa tylko w nowych modelach, stare dostają wejście jak dotąd; TrainHub, scalp A i lab
    zasilają Quant, więc zaraz po aktualizacji, przed `quant train` – wyżej):
    * legacy ML – `python -m masterquo training run --tasks ml` (cechy stref `MQ-FEAT-1.3.0`, koszt etykiet `MQ-COST-1.2.0`, walidacja
      `MQ-VALIDATION-1.1.0`);
    * TrainHub – każda używana paczka TH_* (I0050). `python -m masterquo trainhub train --instrument XAUUSD` trenuje tylko domyślne
      TH_BASELINE, TH_LOGREG i TH_HGB; TH_RF (I0667) wymaga `--models TH_RF` (lista po przecinku) albo `--profile research` /
      `--profile full` (`--profile smoke` też obejmuje TH_RF, ale to test techniczny). W profilach research / full TH_RF trenuje się
      po TH_XGB, a po wyczerpaniu budżetu czasu kolejne modele są pomijane (`pominięto TH_RF: budżet czasu profilu …`), więc
      pewniejsze jest `--models …,TH_RF` (bez profilu nie ma budżetu czasu). Potem
      `python -m masterquo trainhub list --instrument XAUUSD` (klucz i wersja, np. `TH_RF_M5_H6`) i ręcznie
      `python -m masterquo trainhub activate --instrument XAUUSD --model-key <KEY> --version <V>`;
    * scalp ML / NSS – `python -m masterquo training run --tasks scalp_A,ml_scalp,neural_scalp`. Runner sam aktywuje tylko zwalidowany
      scalp A; nowe modele ML scalp i NSS wybiera się ręcznie:
      `python -m masterquo ml-scalp select --asset XAUUSD --side BUY|SELL --run <RUN> --role OBSERVE|SHADOW_GATE` i
      `python -m masterquo neural-scalp select --asset XAUUSD --run <RUN> --role OBSERVE|SHADOW_GATE`;
    * lab – `python -m masterquo training run --tasks lab`;
    * NLP_SENTIMENT – retrening poprawia tylko `data_kind` artefaktu (I0470). `data_kind` wynika z korpusu wczytanego w chwili
      `families train` i jest REAL tylko wtedy, gdy każdy wiersz korpusu ma oznaczenie REAL; wiersze zaimportowane przed 1.46.1 liczą
      się jako UNKNOWN_SOURCE, a `import-corpus` tylko dopisuje. Żeby artefakt był REAL, kolejno (raport §2.0 pkt 4):
      1. przy istniejącym korpusie przenieść (nie usuwać) `<dane>/model_families/_corpus/nlp_corpus.jsonl` (przy ustawionym
         `PMW_FAMILIES_DIR`: `$PMW_FAMILIES_DIR/_corpus/nlp_corpus.jsonl`);
      2. `python -m masterquo families import-corpus --file <plik> --data-kind REAL_USER_DATA`;
      3. `python -m masterquo families train --instrument XAUUSD --family NLP_SENTIMENT`;
      4. tylko przy zapisanej roli ASSIST: `python -m masterquo families use --instrument XAUUSD --family NLP_SENTIMENT --use SHADOW`
         (przy roli ASSIST `activate` odmawia artefaktowi bez bramki);
      5. `python -m masterquo families activate --instrument XAUUSD --family NLP_SENTIMENT --run <R>`.

      Trening przed krokami 1–2 daje (i po aktywacji włącza) artefakt UNKNOWN_SOURCE, więc trzeba go powtórzyć. Roli ASSIST
      NLP_SENTIMENT nie dostaje w żadnym przypadku: typ wyniku NLP_SENTIMENT (odbiorca tylko panel) nie ma odbiorcy ASSIST, więc
      `families use … --use ASSIST` zawsze odmawia (`ASSIST_NO_RECEIVER`, I0395), a rola ASSIST zapisana wcześniej nie ma skutku.
      CLI `families` czyta od 1.46.1
      `MASTERQUO_DATA_DIR` z `<root>/.env` jak bot (`15ae875`, niżej), więc te kroki działają w folderze danych bota także wtedy, gdy
      ustawiono go tylko w `.env`.
* **`python -m masterquo models check [--smoke] [--live S]`** + `43_MODELE_KONTROLA.bat` – jedna kontrola zdrowia wszystkich modeli z rejestru
  kanonicznego: rejestr i jego deklaracja stanu, środowisko modelu, import, smoke (trening → artefakt → predykcja → kontrakt na danych
  SYNTHETIC_TEST, w folderze tymczasowym), ścieżka na żywo (Runtime demo na symulatorze, tryb PAPER/SIGNALS sprawdzany). Brak środowiska /
  wag / terminala = NIEZWERYFIKOWANY, nigdy „działa”.
* **Rejestr kanoniczny modeli** (`quant/ids.py`): +35 producentów obecnych w kodzie, a nieobecnych w żadnym rejestrze (TiRex-2, TabICL,
  Markov3, moduły research, reguły ścieżki A, WF3.2 …); inwentarz 91 → 126 pozycji (`docs/quant/INVENTORY.*`, generowany z kodu).
  Rozwiązywanie id i nazwy kolumn cech Quant bez zmian (test).
* **Jeden moduł rejestrów aktywacji `registry_io`**: lab, mm, Monte Carlo, wskaźnik MetaModelu Quant i trainhub czytały nieczytelny plik jako
  pusty i zapisywały go z powrotem (ginął aktywny model, historia rollbacku, lista użytych bloków TEST); równoległe zapisy gubiły zmiany.
  Teraz odczyt ścisły, blokada pliku, atomowy zapis.
* Naprawy modeli i ścieżek (każda z testem, który na 1.46.0 nie przechodzi): Studio – wszystkie 28 zadań grupy runnera padały
  (`KeyError 'quick'`); import paczki Studio bez blokady rejestru trainhub; SDformerFlow – żaden wytrenowany checkpoint nie dawał się wczytać
  (`weights_only` + `TorchVersion`); STE-FlowNet – artefakt nie odtwarzał wybranego wariantu; NLP_SENTIMENT – ERROR przy nagłówkach starszych
  niż ~7 dni; Kronos – id ponownej prognozy wskazywało nieistniejący wiersz; TSFM – awaria modelu nie trafiała do dziennika; natywny MiniRocket
  V2 – wynik wskaźnika nie docierał do bota; katalog modeli – podwójny wiersz breakout; Markov3 – komórka SI pokazuje pochodzenie modelu;
  testy: `test_train_all` (/20), `test_families_u4` (ścieżka .venv_deep).
* Testy architektury (`tests/test_arch146_architecture.py`): jeden wiersz na producenta, stare rejestry są widokami rejestru kanonicznego,
  adapter albo uzasadnienie dla każdego producenta, dokładnie jeden wpis smoke, brak cykli importów, `backend/vendor` bez zmian.
* Koszyki: w `scores` sygnału koszyka FOREX (pola z Quant) identyfikator zdarzenia Quant ma nazwę `quant_event_id`. Pole `p_event`
  (ta sama wartość – tekst, nie prawdopodobieństwo) zostaje jako przestarzały alias na tę jedną wersję; zapisane wiersze ledgera
  koszyków bez zmian.
* **D20/D21 – prognozy złota (gold_candles) i scalp**: ręczny `activate` odrzuca, a `rollback` pomija run z oceną walidacji REJECTED /
  INSUFFICIENT_DATA / bez oceny (`registry_cli activate` – kod 1 z komunikatem na stderr; `registry_cli rollback` bez dopuszczonego
  wcześniejszego runu – kod 2 z komunikatem na stdout; `scalp_registry` activate i rollback – kod 2); `list` pokazuje ocenę i znacznik
  `[niezwalidowany – tylko ręcznie]` (SHADOW_UNVALIDATED – auto-aktywacja go nie wybiera), `validate` zapisuje w `revalidation.json` także
  `admissible`. Adapter prognoz złota publikuje horyzont odrzucony w walidacji jako DISABLED, a horyzont obejmujący przerwę rynku jako
  BLOCKED_DATA (wcześniej READY); horyzonty READY mają kalibrację CALIBRATED_DEV.
  **Wymagany krok operacyjny – retrening MetaModelu Quant (D21):** cechy `fc:forecast:gold_candles:*` takich horyzontów są teraz maskowane,
  a MetaModel wytrenowany wcześniej widział w nich wartości. Schemat cech celowo NIE jest podbijany (model INCOMPATIBLE wyłączyłby ASSIST
  i wszystkie HOLD-y Quant) – aktywny model działa dalej, a `quant status` i `quant list` (`retrain_required`) oraz
  `/api/v1/quant/status` (`metamodel.retrain_required`) pokazują „wymaga retreningu/rewalidacji (D21)”. Retrening:
  `python -m masterquo quant train --instrument XAUUSD` (najlepiej po zebraniu w ledgerze Quant wierszy zapisanych po tej zmianie), potem
  `quant list --instrument XAUUSD` i `quant activate --instrument XAUUSD --task <G…> --version <V>` dla wersji VALIDATED_SHADOW
  (klucz grupy `G…` z `quant list`; I0528); ostrzeżenie znika dla modelu
  wytrenowanego po zmianie.
  Fala 2b dodała dwie zmiany:
  * QFENCE: taki model w aktywnym ASSIST wstrzymuje każde nowe wejście aż do retreningu;
  * I0528: nowe modele mają klucz grupy `G…` w `--task`.

  Pełna kolejność kroków jest wyżej, w „Krokach operacyjnych”.
* **Quant – wersjonowana semantyka cech `PMW-QUANT-FEAT-3`** (D4, D8, D9): nowe wiersze ledgera i nowe MetaModele mają poprawione
  znaczenie cech (Kalman `*_CANDIDATE` = 0, DXY STALE = maska, kandydat SH koordynatora z reżimem migawki SH). Istniejące artefakty
  FEAT-1 dostają wejście jak przed 1.46 (bit w bit) i nie są unieważniane.
  * Skutek po aktualizacji: wiersze sprzed 1.46 zostają w ledgerze (kolumna `feature_version` dodana w miejscu, pusta = FEAT-1), ale nie
    trenują nowych modeli. Trening odpowiada INSUFFICIENT_EVIDENCE, dopóki nie dojrzeje co najmniej DEV 300 + CAL 100 + TEST 100 wierszy
    FEAT-3 (zwykle tygodnie); do tego czasu działa dotychczasowy artefakt FEAT-1. Licznik: pole `training_evidence` w
    `GET /api/v1/quant/status` i w `python -m masterquo quant status`.
  * Aktywacja pierwszego modelu FEAT-3 (zawsze jawna: `POST /api/v1/quant/models/activate` albo `quant activate`) zmienia w Quant ASSIST
    zbiór HOLD w obie strony – to inny model na innych cechach. Odpowiedź aktywacji podaje `feature_semantics`. Sam reżim w kandydacie SH
    tylko zaostrza: model FEAT-3 jest oceniany z reżimem i bez niego, HOLD, gdy wstrzymuje którakolwiek ocena.
  * TabICL bierze z ledgera tylko wiersze FEAT-3 (confidence jest poza werdyktem; w 1.46.1 służy tylko do prezentacji, I0537).
  * Powrót do starszej wersji: `docs/quant/ROLLBACK.md` (najpierw rollback aktywnego MetaModelu FEAT-3, bez treningu na ledgerze z
    wierszami FEAT-3).
  * **Stan w 1.46.1** (fala 2, I0561/I0566): bieżącą wersją nowych wierszy ledgera i nowych modeli jest `PMW-QUANT-FEAT-4`, czyli FEAT-3
    z reżimem kodowanym słownikiem jego źródła (`ctx:regime_sh=*`, `ctx:regime_active=*`).
    * Licznik `training_evidence` liczy wiersze FEAT-4, a wiersze FEAT-3 zostają w ledgerze, ale nie trenują.
    * Artefakty FEAT-1 i FEAT-3 dostają swoje wejście bit w bit. W aktywnym ASSIST obowiązuje je QFENCE (patrz „Kroki operacyjne”).
    * Confidence TabICL ma wpływ `PRESENTATION`, nie bierze udziału w rankingu (I0537).
* **Fala 2 – naprawy z triażu.** Triaż objął 869 zgłoszeń: OPEN 516, DUPLICATE 168, NOT_A_BUG 140, ALREADY_FIXED 45. Fala 2 to 31 grup
  i 479 pozycji:
  - według statusu: NAPRAWIONY 424, JUŻ_NAPRAWIONY 19, DUPLIKAT 9, NIE_NAPRAWIONY 27;
  - według klasy: S1 272, S2 180, S0 22 (wdrożone wyłącznie w wariancie bezpiecznym albo wcale), bez klasy 5 (P001–P004, QFENCE).

  Najważniejsze zmiany zachowania są zaostrzające albo neutralne dla zleceń. Wyjątki są zaznaczone niżej: efekt drugiego rzędu
  ścieżki A, zarządzanie istniejącą pozycją, sygnały ręczne CRYPTO, nowe modele po retreningu i inne wejście agenta. Pełna lista
  z kluczami i warunkami: `docs/arch146/ETAP5_RAPORT.md` §2.
  * Ścieżka A:
    * w czasie konfliktu LONG/SHORT wybrany setup nie jest wykonywany (I0749);
    * setup unieważniony albo po swoim oknie przestaje być wykonywalny (I0750, I0752) – to jedyna zmiana golden. Efekt drugiego rzędu:
      selektor może wcześniej wybrać i, po dzisiejszych bramkach, wykonać inny ważny setup (golden: 20 nowych wyborów, wybrane
      potwierdzone sygnały 605 → 607). Znany błąd z bazy, niezmieniony: w domyślnej polityce VETO setup potwierdzony ponad
      `agent.ai_wait_seconds` (60 s) temu dostaje w pierwszej decyzji po przełączeniu wyboru bramkę AI NOT_REQUIRED, zanim agent go
      oceni – dotyczy też wyborów zwolnionych przez I0750/I0752, do decyzji właściciela (raport §3, §5);
    * S11/S12 handlują tylko z jawnie zapisanym przełącznikiem (I0852).
  * SH i pakiet 20 wariantów:
    * nowe wejścia są wstrzymane w oknie wydarzenia makro HIGH (I0557), przy braku listy pozycji z MT5 w AUTO_DEMO / AUTO_LIVE
      (I0747), po dziennej stracie liczonej od doby brokera (I0746) i przez pełne okno duplikatów (I0825);
    * pakiet nie wchodzi na READY sprzed zmiany konfiguracji ani przy brakującym ATR M5 / EMA20 (I0819–I0822).
  * Ryzyko:
    * noga hedge, zlecenie w locie i wynik UNKNOWN zajmują miejsce we wspólnym `max_open_positions` (I0721, I0773, I0776);
    * Close By wchodzi do dziennej straty (I0807);
    * prowizja z historii nigdy nie spada poniżej dzisiejszej (I0735);
    * ryzyko pozycji na innym symbolu = max(dziś, symbol pozycji) (I0709).
  * Wykonanie:
    * zmiana trybu między walidacją a wysyłką nie wysyła zlecenia (I0725);
    * wejścia ręczne podlegają limitowi ryzyka i strażnikowi portfela (I0782), a jedna intencja daje jedno wejście (I0783);
    * rozliczenie w `trades` jest pełniejsze (I0711, I0712, I0726, I0727).
  * Zarządzanie istniejącą pozycją – bezpieczniejsze, ale bot może teraz zamknąć albo zmodyfikować realną pozycję tam, gdzie dotąd utykał:
    * ponawiane wyjście czasowe (I0779);
    * dosyłanie akcji, których terminal nie dostał, przez najwyżej 60 s (I0739);
    * ponawiane zamknięcie nogi hedge po odrzuceniu, najwyżej 5 prób z odstępem co najmniej 5 s (I0740);
    * ponawiana redukcja hedge do limitu CAP pakietu po odrzuceniu, z odstępem 5 s, najwyżej 5 prób (I0814);
    * ponowne żądanie reszty częściowo wykonanej nogi TP pod nowym id, gdy terminal anulował resztę (FOK/IOC) (I0815);
    * zarządzanie wszystkimi planami SH działa dalej po wyniku OK bez wolumenu – dotąd KeyError co tick je zatrzymywał (I0812);
    * TP wyrównany do ticka (I0778);
    * zarządzanie pozycji SH z wynikiem UNKNOWN (I0745).
  * Quant:
    * QFENCE;
    * REQUIRED `quant:metamodel` respektuje HOLD (I0771);
    * rekordy producentów nie są READY na nieważnych danych (DXY STALE, Kalman bez danych, lab syntetyczny, scalp A innego
      instrumentu …);
    * nowy klucz treningu per grupa (I0528).
  * Prognozy i modele:
    * bramki REQUIRED Kronos / TSFM / Granite są fail-closed (brak raportu walidacji, poza zakresem treningu, niepełne pasmo);
    * TS_ARIMA / TS_SARIMAX dają kierunek prognozy (I0396): jako REQUIRED wymagają zgodnego kierunku, a przy roli ASSIST zapisanej
      przed 1.46.1 świeża prognoza przeciwna wstrzymuje wejście ścieżki ACTIVE (`MODEL_ASSIST_HOLD`; w SH bez zmian);
    * fallback GPU → CPU (I0193, I0200) – sprawdzony testami na atrapie torch i stubie workera, na prawdziwym GPU niezweryfikowany;
    * TH_BASELINE nie jest głosem ani cechą (D12, I0642).
  * Agent i aplikacja Windows:
    * odpowiedź na pytanie użytkownika nie zdejmuje weta AI (I0866);
    * po czystym zatrzymaniu silnik nie jest automatycznie uruchamiany ponownie (I0715).
  * Mogą dać więcej sygnałów albo inne wejścia niż dziś:
    * ścieżka A – wybór selektora po zwolnieniu go przez setup unieważniony albo wygasły (wyżej);
    * sygnały i tickety ręczne koszyków CRYPTO (MANUAL_ONLY, bez zleceń MT5; I0765, I0767, I0768);
    * scalp SHADOW – efekt drugiego rzędu I0737: zablokowany kandydat nie zajmuje slotu cooldown, więc późniejszy kandydat może
      dostać READY_SHADOW (sygnał SHADOW, bez zleceń);
    * nowe modele po retreningu i aktywacji – jawnej (Quant, rodziny, TrainHub) albo wykonanej przez runner treningu (`training run`
      z profilem PELNY_TRENING, domyślnym; `training/runner.py`): w kroku `t_activate` zwalidowane prognozy złota i scalp A oraz lab
      według reguły runnera, a w runie bez `--tasks` (np. `22_TRENUJ_WSZYSTKIE_MODELE.bat`) także promocja master models
      (`t_master_models`: wskaźnik SHADOW, w tym Event GRU – wejście MetaModelu Quant) i modeli SH (`t_sh_models`: `sh_tp_model`);
      kalibrator Monte Carlo (`t_monte_carlo`) jest bez wpływu na decyzje (rekord DISABLED, D11) – albo po promocji (legacy ML, także
      w runnerze, `t_ml`): zbiór wstrzymań może się zmienić w obie strony;
    * przy skonfigurowanym agencie (klucz Anthropic) – inne wejście agenta: strefy S/R `sr_zones` (I0757), poziomy IQ w
      `indicator_context` (I0180, I0728) i pole `confirmed_at` (I0729), widok narzędzi z chwili oceny z najnowszym skanem w osobnym
      bloku `after_as_of` (I0756, S0 w wariancie bezpiecznym), stan migawki PMW-IND-1 (np. STALE) zamiast READY w
      `get_pmw_indicators` / `get_dxy_relation` (I0186) oraz `poc_migration_bins` profilu sesji PMW-IND w `get_pmw_indicators` =
      null zamiast 0 w pierwszych < 4 świecach sesji (I0837, mapa stref SEM-2). Te pozycje nie zmieniają reguł bramki AI, ale jego
      oceny (DISAGREE przy VETO) mogą się zmienić w obie strony; bez klucza bez zmian.
* **Etap 4 – konsolidacja architektury bez zmiany zachowania.** 8 obszarów, 37 commitów w obszarach, do tego 2 poprawki recenzji po
  scaleniu (`505f75a`, `23cdfb2`) i 7 scaleń; golden identyczny w każdym obszarze:
  * koszty: `costs/` (PMW-COSTS-1), 6 torów decyzyjnych przez jeden resolver, inwentarz `OUTSIDE_RESOLVER`;
  * cechy i schematy: `features/schemas.py`;
  * ledgery: `ledgers/view.py`;
  * DQ: `data/quality.py` (PMW-DQ-CORE-1);
  * blokady treningu: `locks.py` (PMW-LOCKS-1);
  * DatasetRef i polityka promocji: `contracts/`;
  * producenci: `quant/ids.PRODUCERS` jedynym źródłem id, pozostałe rejestry jako widoki;
  * cykl i martwy kod: cykl analysis↔strategies zerwany na importach modułowych, strażniki martwego kodu;
  * composition root: `rt.api_services` w `runtime.py`;
  * routery API: `api/app.py` → `api/routes/` (431 z 436 handlerów, 35 modułów; 5 tras zostaje w `api/app.py`).

  Szczegóły i 49 opisanych punktów `not_done`: `docs/arch146/ETAP5_RAPORT.md` §7 oraz `docs/arch146/ETAP4_KONSOLIDACJA.md`.
* **Zmiana golden ścieżki A** – jedyna w przebudowie; pozostawiona, bo jest bezpieczniejsza.
  * Przyczyna: I0750 (`c84df03`) i I0752 (`749b636`) – setupy unieważnione i wygasłe przestają zajmować wybór selektora. Bisekcja
    przypisała +1 / −1 wyborów wersji pośredniej I0749 (`c087f25`); po poprawce recenzji `913c4bc` I0749 jest tylko blokadą
    PERMISSION i według decision_impact I0749 i I0750 nie zmienia replayu (raport §3).
  * Wynik replayu (20 dni syntetycznych, ziarno 7): potwierdzenia per strategia ≤ bazy (np. S01 49 → 36), portfel AUTO 139 → 136
    transakcji, wybrane potwierdzone sygnały 605 → 607.
  * Żadna bramka wejścia nie jest poluzowana. Przełączenie wyboru przechodzi jednak przez znany błąd bazy w bramce weta AI (VETO,
    `ai_wait_seconds`; wyżej i raport §3).
  * Wycofanie: `git revert cfe300b c84df03 749b636` (`cfe300b` to późniejsza poprawka I0750 w tym samym bloku `tracker.py`). Konflikt
    w `tests/test_arch146_w2_strategies_analysis.py` trzeba rozwiązać ręcznie. I0749 zostaje, ale według decision_impact nie zmienia
    replayu; zgodność z bazą po cofnięciu potwierdzić ponownym `tools/golden_run.py replay` i `compare`. Wycofanie przywraca błąd
    wejścia w setup unieważniony.
* **Nie wdrożone (S0) – do decyzji właściciela.** Lista: `docs/arch146/ETAP5_RAPORT.md` §4, a decyzje D1–D23: `docs/arch146/ETAP2_PROJEKT.md` §7.
  * 23 pozycje triażu tylko w raporcie.
  * Decyzje: D2 i D3 nie wdrożone; D1 tylko opisowo; D4 tylko w wariancie zaostrzającym.
  * Wycofane:
    * D13 (agent Claude: `claude-fable-5-2` w cenniku i fallbacku) – nowe wejście: przy REQUIRED odpowiedź modelu zapasowego po
      odmowie dawała PASS, a przy domyślnym VETO wycena wyczerpywała budżet dzienny i DAILY_BUDGET_EXHAUSTED zdejmował weto AI
      (AI_NO_VETO). Został tylko szacunek kosztu poza budżetem;
    * D22 (Event GRU – jednostki wyrównane do końca) – luzowała blokadę MODEL_REQUIRED_STALE i bez retreningu zmieniała wejście
      MetaModelu FEAT-1 oraz rodziny SEQ_GRU_EVENT. Wymaga nowej wersji artefaktu Event GRU, włączanej jawnie.
  * 25 pozycji fali 2 NIE_NAPRAWIONYCH z dopiskiem S0 oraz 16 wdrożonych tylko w wariancie bezpiecznym.
  * 6 pozycji S2 naprawionych częściowo, z resztą S0 do decyzji (raport §4.5): I0216 (w roli ASSIST zmieniony plik artefaktu rodziny
    jest dalej wczytywany i liczony, jest tylko pole `integrity_violation`), I0834 i I0844 (globalny dotrenowany checkpoint Granite w
    ASSIST i w Quant), I0835 (ASSIST TSFM bez walidacji walk-forward), I0806 (optymalizator wag kompozytu badawczego na wierszach
    legacy), I0357 (cecha Quant GPR dalej strojona na każdej świecy).
  * Komponenty NO_SPEC (7) i NOT_IMPLEMENTED (CatBoost) – zgłoszone, nie implementowane: §6 raportu.
* **CLI: `.env` także w `sh`, `mm`, `montecarlo` i `families`** (`15ae875`; błąd z 1.46.0 wykryty przy weryfikacji raportu). Te
  cztery podpolecenia `python -m masterquo` jako jedyne obok `models` nie wczytywały `<root>/.env`. Przy `MASTERQUO_DATA_DIR`
  ustawionym tylko w `.env` pracowały w domyślnym folderze danych zamiast w folderze bota: np. `families train` / `activate` / `use`
  zmieniały rodziny modeli, których bot nie czyta, a `montecarlo validate` zapisywał (na danych REAL z przewagą nad bazowym także
  aktywował) kalibrację poza folderem bota.
  Dotyczy `31_MONTE_CARLO_WALIDACJA.bat`, `35_RODZINY_MODELI.bat`, opcji 7 i 8 w `32_CENTRUM_TRENINGU.bat` i ręcznych wywołań
  (`44_MASTERMODELS_NATIVE.bat` woła tylko `mm export-fixtures` / `mm mathbench-export` z jawnym `--out`, bez folderu danych). Teraz
  wczytują `.env` jak pozostałe polecenia; zmienna ustawiona w środowisku dalej wygrywa. Dane zapisane wcześniej w domyślnym folderze
  zostają tam. `models` celowo bez `.env` (własny tymczasowy folder; przy `--live` klucz z `.env` dałby płatne wywołania agenta).
  Bot, decyzje handlowe, LIVE i launchery bez zmian. Skutek: ręczne `sh train` (raport walidacji SH i promocja `sh_tp_model`),
  `sh pack-replay` (statusy wariantów pakietu), `mm train` (wskaźnik SHADOW) i `families train / activate / use` przy folderze z
  `.env` zapisują teraz w folderze bota, który je czyta – jak te same zadania z runnera treningu. Raport §2.9.
* **Testy (Etap 5; wszystkie wiersze z porażkami przed poprawką i ich przyczynami: `docs/arch146/ETAP5_RAPORT.md` §8):**
  * pełne testy i `--legacy` na 1.46.1 (`eb3d217`): 3896 testów, 1 porażka (skrót OpenAPI z numerem wersji w migawce bazy; test
    poprawiony w `af2d3db`) i 1 błąd (kolizja portu 8781 z równoległym przebiegiem; po poprawce oba moduły 23/23 OK osobno), lint OK;
    legacy: OPERATIONAL 85/85, MACRO_GUARD 287/287, M04N 96/96, OFFLINE 47/48 (`BRIDGE_TESTS.py::test_40` importuje `tkinter`, jak w
    Etapie 0);
  * repozytorium po poprawkach testów paczek (`8b88291`): 3900 testów, 0 porażek, 33 pominięte, lint OK; po `372a72c` celowane
    moduły: 58 testów OK;
  * poprawka CLI (`15ae875`): test regresji `TestDotenvInSubcommands` przed poprawką 8 porażek, po poprawce OK; pełny zestaw 3905
    testów, 0 porażek, 33 pominięte, lint OK;
  * rozpakowana paczka OWNER zbudowana z `8b88291` (po `6c6409e`, `8b88291`): 3900 testów, 0 porażek, 0 błędów, 60 pominiętych;
    przed poprawką 3 porażki + 4 błędy (pliki tylko z repozytorium);
  * rozpakowana paczka KLIENTA zbudowana z `8b88291`: 3862 testy, 0 porażek, 0 błędów, 119 pominiętych; przed poprawką 27 porażek +
    34 błędy (edycja klienta bez licencji, brak plików OWNER_ONLY i plików repozytorium, 1 prawdziwy błąd testu – wątki po nieudanym
    `setUp`); poprawki tylko w `tests/`;
  * rozpakowany drugi komplet ZIP-ów z `15ae875` (kod jak w komplecie końcowym; `PMW_BOOTSTRAP=0 python tools/run_tests.py`): OWNER 3905 testów, 0 porażek,
    0 błędów, 60 pominiętych; KLIENT 3867 testów, 0 porażek, 0 błędów, 118 pominiętych; lint OK; w obu biegnie i przechodzi
    `TestDotenvInSubcommands` (3 testy);
  * rozpakowany pierwszy komplet ZIP-ów z `372a72c` (zastąpiony): OWNER 3902 testy, 0 porażek, 0 błędów, 60 pominiętych; KLIENT
    3864 testy, 0 porażek, 0 błędów, 118 pominiętych; lint OK. W paczce KLIENTA biegną i przechodzą zabezpieczenia Guard
    (401 / 421 / 403), kontrakt tras EXECUTION (I0113) i redakcja klucza; przełączanie trybu po autoryzacji pominięte (402 bez
    licencji – zamierzone);
  * poza `CHECKS.md` (raport §8, „Uzupełnienia”): w paczkach KLIENTA z redakcji klucza biegną 2 z 3 testów (porównanie z
    `licensing/owner.KEY_HEADER` pominięte – brak `owner.py`), a zestaw `gold_candles` nie biegł w żadnym sprawdzonym przebiegu
    `run_tests` (`SKIPPED_NO_CANDLE_ENV` – brak `.venv_candles`; ścieżkę `forecast:gold_candles` sprawdził `models check`);
  * wcześniej: `505f75a` (po fazie 1 Etapu 4) 3864 testy, 0 porażek, 33 pominięte; testy API i strażników po fazie 2: 194 OK;
  * golden replay po fazie 1 i fazie 2 Etapu 4 oraz na HEAD `15ae875`: identyczny;
  * `routes_inventory --check`: ZGODNE (522 trasy OWNER, 513 CLIENT); `doctor`: brak błędów krytycznych; `quant inventory`: 126
    komponentów, 126 sklasyfikowanych, brakujące 0;
  * `migration_check` 1.46.0 → 1.46.1 na 1.46.1 (HEAD `f13e278`): 13/13 PASS – „1.46.1 startuje na kopii danych 1.46.0”, migracje
    bazy 27 → 29 zachowane, powrót do 1.46.0 działa (na kopii zapasowej i z `config.v1.bak.json`);
  * `check_requirements_win`, `go vet` / `go test`, `tsc` i `vite build`: OK; `integration_matrix`: 28/37 (macierz archiwalna UI 1.33);
  * `models check --smoke --live 60`, przebieg końcowy (`eb3d217`): DZIAŁA 115, NIEZWERYFIKOWANY 3, NO_SPEC 7, NOT_IMPLEMENTED 1,
    BŁĄD 0 (`docs/arch146/etap5/models_check_smoke_live.*`); wcześniejsze przebiegi wykryły 2 błędy samego narzędzia smoke:
    `analysis:montecarlo` (`bd0d842`) i `lab:TREE` (`33a18bc`).
* **Instrukcje PDF 1.46.1** (`1cb994e`): wszystkie cztery przebudowane generatorami – wersja 1.46.1 w stopce i w nazwach paczek
  (dotąd 1.46.0 / `…_1_46_0.zip`), nowe zrzuty interfejsu 1.46.1 w instrukcji „Krok po kroku” i w zrzutach licencji (Playwright na
  serwerze demo w edycji KLIENT, testowa para kluczy); kopie w `docs/` (trafiają do paczek) takie same jak w `release/`.
* **Paczki 1.46.1** – komplet końcowy zbudowany z commitu z tym CHANGELOG, raportem `docs/arch146/ETAP5_RAPORT.md` i instrukcjami
  PDF 1.46.1. Kod programu jak w `15ae875` (poza `release/` różnią się tylko `CHANGELOG.md`, `ETAP5_RAPORT.md` i `docs/Instrukcja_*.pdf`).
  SHA256, `verify_release --all` i testy po rozpakowaniu tego kompletu: pliki `release/Apollo23_*_1_46_1.zip.sha256`,
  `MANIFEST_SHA256.txt` i opis commitu wydania (plik w paczce nie może podać skrótu samej paczki). Zastąpione komplety: drugi, z
  `15ae875` (commit `309c5a7`; SHA256 `0849f0a7…`, `8924c023…`, `32f5f1e2…`, `bc4bcb7d…`; każda „weryfikacja OK”, `verify_release
  --all` OK, testy po rozpakowaniu – wyżej), i pierwszy, z `372a72c` (commit `f13e278`; `aa3cf684…`, `c2e78c65…`, `de1764ec…`,
  `2e6c290d…`). Liczby plików i rozmiary: raport §8.

## 1.46.0 – Apollo23: audyt całego kodu, naprawy z testami regresji, eksportery danych

Pełny opis jest w **`docs/AUDYT_1_45.md`**. Każde zgłoszenie ma tam plik:linia, wagę, dowód, poprawkę, status i test.

Zasady tego wydania:
- STOP, SL/TP strategii, limity i obliczenia ryzyka, dźwignia, tryb wykonania i ścieżki zleceń MT5 są **bez zmian**.
- Moduły workflow v3.2 zostają OFF/SHADOW/read-only.
- Identyfikatory wewnętrzne są bez zmian: `masterquo`, `PMW_*`, folder danych, nazwy exe, mutex, trasy API, klucze konfiguracji, ID strategii i modeli.
- Format, podpisy i klucz licencji PMW1 są bez zmian.

* **Audyt (ETAP 1).** Przegląd objął całe repozytorium: backend, frontend, aplikację Windows, narzędzia i testy.
  * 53 części kodu i 7 przekrojów: bezpieczeństwo lokalnego API, zasady v3.2, czas UTC i serwera, jednostki i ryzyko, pozostałości intro 3D/OTC/nazwy, inwentarz eksporterów, paczki i sekrety.
  * Smoke test 286 tras GET na serwerze demo.
  * Wynik: 999 zgłoszeń.
* **Naprawy (ETAP 2).**
  * 700 zgłoszeń naprawionych z testem regresji, który na kodzie 1.45.0 nie przechodzi.
  * 36 drobnych porządków bez testu (martwy kod, opisy) i 25 zgłoszeń, które załatwiły wcześniejsze poprawki tego wydania.
  * Testy regresji są w plikach (`tests/test_audit_146*.py`, `tests/js/audit146_*.test.mjs`, `desktop/audit146_*_test.go`).
  * Najważniejsze, bezpieczeństwo:
    * import checkpointów bez wykonywania kodu (`torch.load` bez pickle);
    * path traversal w importach paczek, komponentów i ścieżek z body API;
    * kontrola Host/Origin w Studio;
    * sesje panelu odporne na obce strony;
    * pełniejszy skan sekretów w paczkach;
    * znacznik edycji klienta w paczkach KLIENT: pusty `owner.py` nie zmienia już paczki klienta w wersję właściciela.
  * Dane:
    * brak danych to `null`/`UNAVAILABLE`, nie 0 (koszty, prowizje, wolumeny, kwotacje, historia deali, spread w backteście);
    * czas serwera bez zweryfikowanego offsetu nie jest zapisywany jako UTC (eksporty, czytniki, wykresy);
    * brak podglądu przyszłości (dataset SCALP_STRUCTURE, kontekst TabICL, extind as_of, kalibracje Lab).
  * Stabilność:
    * wątki nie giną po pierwszym wyjątku;
    * wyścigi na współdzielonych połączeniach SQLite usunięte;
    * cache i słowniki mają limity;
    * blokady treningu, rodzin modeli i Studio są odporne na ponownie użyty pid (Windows: koniec `os.kill(pid, 0)`);
    * rejestry modeli prognoz i scalp nie są nadpisywane pustym widokiem, gdy plik jest nieczytelny.
  * Pomiar w replay i walidacji: stop po luce po cenie open, spread z CSV brokera, kalendarz M1 Kronosa, okna DEV bez holdoutu.
  * TEST_INSTALACJI nie nadpisuje raportów walidacji bramkujących AUTO_LIVE.
  * Regresja z porządkowania importów (zmiana `contract_hash` prognoz) cofnięta.
* **Odbiór (ETAP 4): przegląd zgodności z zasadami.**
  * Cały diff 1.46 (387 plików) przejrzało 9 niezależnych recenzentów, a każde podejrzenie sprawdził osobny weryfikator.
  * 25 poprawek zmieniało zachowanie na żywo: które zlecenia idą do MT5 i kiedy, rozliczanie pozycji, bramki setupów, wejścia modeli, działanie „Zatrzymaj Apollo23”.
  * Dla tych poprawek **przywrócono zachowanie 1.45**. Gotowe poprawki, z odwołaniem do commitu, opisuje sekcja „Do decyzji”.
  * Przy odbiorze naprawiono też:
    * wyścig w nadzorcy silnika aplikacji Windows (`Stop()`);
    * zakładkę LICENCJA niedostępną w wąskim oknie.
* **Do decyzji właściciela.**
  * 161 zgłoszeń z tabeli i pozycje spoza tabeli **nie zostało zmienionych**.
  * Ich poprawka zmieniłaby zachowanie strategii, ścieżkę zleceń, ryzyko, wejścia wytrenowanych modeli albo wymagałaby usuwania historii lub nieodwracalnej migracji.
  * Lista z zalecanymi poprawkami jest w `docs/AUDYT_1_45.md`.
* **Eksportery danych (ETAP 3).**
  * Jeden moduł `backend/masterquo/exports/` z 15 eksporterami.
  * Formaty CSV i JSONL, czas UTC ISO-8601 (dane MT5 dodatkowo z czasem serwera z etykietą).
  * `manifest.json` z SHA-256, zakresem dat i liczbą wierszy.
  * Bez sekretów; dane realne i wirtualne w osobnych plikach.
  * CLI `python -m masterquo export-<nazwa>`, API `GET /api/v1/exports/...`.
  * Import kopii TraderLifeGame jest addytywny i idempotentny, z kopią przed importem.
  * Opis: `docs/EKSPORTY_DANYCH.md`.
* **Nazwa Apollo23 w warstwie wyświetlanej.**
  * Dotyczy: komunikatów konsoli i `.bat`, licencji, Studio (tytuł okna), tekstów Telegram i panelu (centrum treningowe, diagnostyka), launchera konsolowego, instrukcji PDF.
  * Nazwy paczek: `Apollo23_<wersja>.zip`, `Apollo23_KLIENT_…`, `Apollo23_DESKTOP_…`, `Apollo23_DESKTOP_KLIENT_…`.
  * Bez zmian: folder w ZIP, nazwy exe, folder danych, mutex, zmienne `PMW_*` i trasy API.
* **Instrukcje PDF** przebudowane:
  * teksty 1.46: dwie edycje (innym osobom tylko paczki KLIENT), bez OTC, intro filmowe;
  * nowe zrzuty obecnego interfejsu w instrukcji krok po kroku.
* **Testy:** Python: 2454 testy (pełny przebieg 2452 + 2 testy odbioru), 0 porażek, 26 pominiętych (osobne środowiska modeli, testy na żywo, OpenCL/ONNX, reportlab); w 1.45.0 było 1427 testów i 2 porażki. UI w przeglądarce (`test_ui_142`, Playwright): 8 OK. Go: `go vet` (Linux i Windows), testy i integracja nadzorcy silnika OK. Frontend: `tsc` OK. Paczki: `Apollo23_1_46_0.zip`, `Apollo23_KLIENT_1_46_0.zip`, `Apollo23_DESKTOP_1_46_0.zip`, `Apollo23_DESKTOP_KLIENT_1_46_0.zip`; `verify_release --all` OK.

## 1.45.0 – Apollo23: workflow v3.2 (TASK 001–025)
Wszystkie nowe moduły są domyślnie **OFF / SHADOW / tylko do odczytu**; żaden nie ma ścieżki zleceń i żaden nie zmienia STOP, SL, limitów
ryzyka, dźwigni ani trybu wykonania. Projektowanie interfejsu pominięte (zgodnie z poleceniem) – moduły mają API, a gra prostą stronę.
* **Apollo23 (T019):** nowa nazwa wyświetlana (menu, okno Windows, splash, licencja, zasoby wersji, Telegram, `health.display_name`).
  Identyfikatory wewnętrzne bez zmian: `masterquo`, `PMW_*`, folder danych `%LOCALAPPDATA%\PepeMarketWizard`, plik exe, mutex, licencje.
* **TraderLifeGame (T019):** trzecia kula menu zamiast OTC → trasa `#/trader-life-game`; 8 modułów (postać i klasy, Grand Master Coach w
  trybie RULES_ONLY, dziennik jako adnotacje nad transakcjami MT5 tylko do odczytu, kalendarz, XP / poziomy 1–100 / umiejętności, questy z
  weryfikacją zdarzeń, akademia 4 poziomy z testami ocenianymi na serwerze + symulator bez podglądu przyszłości, lifestyle + ranking lokalny).
  Salda realne / wirtualne / Trader Gold / XP rozdzielone. API `/api/v1/tlg/*`.
* **Wycofanie OTC (T020):** aktywny katalog 60 strategii / 6 koszyków / 2 profile; 30 strategii OTC tylko jako historia (`RETIRED`),
  stare ustawienia oznaczone jako wycofane bez kasowania, API OTC → 410 `RETIRED_PROFILE`.
* **Rynki (T003):** CRYPTO (Hyperliquid core, ręcznie), INDICES i FOMO_STOCK_PERPS (Trade[XYZ] HIP-3, RESEARCH_ONLY), seed FOMO 101
  rozpoznawany przez metadane venue (na żywo: 99 ACTIVE, SAMSUNG / SKHYNIX NOT_FOUND), 10 interwałów z deterministycznym M10, rejestr zdolności.
* **Order flow (T001/T002/T004):** jeden ledger transakcji, Volume Profile z transakcji (POC / VA), Footprint (A+B+U=V, imbalance), DOM +
  heatmapa z wykrywaniem luk; strona agresora tylko zweryfikowana (Hyperliquid NOT_VERIFIED → CP_SCALP_09 zablokowany na tej zdolności).
* **Wskaźniki i sesje (T007–T009):** silnik SMA / EMA / SMMA / LWMA (PMW_LEGACY_V1 = dotychczasowe wartości, MQL5_STANDARD_V1), zegar sesji
  z DST, odliczanie świecy, spread, ADR14, boksy sesji w czasie serwera + HUD.
* **Modele (T005/T006/T016/T010/T011/T012/T015):** ranker CART (net R, NO_TRADE/ABSTAIN), koder BAT z BTC/SATMA (przyczynowy), reguły
  asocjacyjne (filtr), test Pesarana–Timmermanna, rozkład prognozy 24–72 h, PELT z odroczonym przycinaniem.
* **ROI strategii (T014), SFB (T018), Telegram rachunku (T017), bootstrap + pełny ekran (T013), relacje (T021), pułapki (T022),
  SMMA-CCI (T023), generator strategii (T024), RiskLoot (T025)** – szczegóły w kodzie i testach `tests/test_wf32_*`.
* Aplikacja Windows: domyślnie pełny ekran bez ramki, auto-skalowanie i automatyczne wejście do panelu (można wyłączyć:
  `POST /api/v1/desktop/display`); rozdzielczość Windows nie jest zmieniana.

## 1.44.1 – nowe intro: film Apollo23
* **Intro to teraz film** `Apollo23_intro_land.mp4` (1920×1080, 30 kl/s, 15 s, H.264 + AAC) zamiast sceny 3D: pełny ekran z zachowaniem
  proporcji (czarne pasy, gdy okno ma inne proporcje), bez kontrolek odtwarzacza, z dźwiękiem (głośnik w prawym dolnym rogu wycisza –
  wybór zapamiętany).
* Po końcu filmu – to samo przejście do menu co dotąd (czarny kadr filmu płynnie przechodzi w kule FOREX / CRYPTO / OTC).
* Pominięcie: **klik w film**, **Spacja**, **Esc** albo „Przejdź do menu”. „Odtwórz intro” (R) gra film ponownie; intro gra raz na sesję.
* Film, którego nie da się odtworzyć (brak pliku, brak kodeka H.264/AAC, błąd) – od razu menu, bez komunikatu o błędzie.
* Aplikacja Windows: okno WebView2 dostaje `--autoplay-policy=no-user-gesture-required` (WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS), żeby film
  ruszył z dźwiękiem bez kliknięcia; gdy dźwięk i tak zostanie zablokowany, film gra bez dźwięku.
* Plik: `frontend/src/assets/Apollo23_intro_land.mp4` → build panelu `frontend/dist/assets/Apollo23_intro_land-<hash>.mp4` (w paczkach
  zwykłej i DESKTOP; serwowany przez bota z `/assets/`, z obsługą zakresów – Range).
* Usunięte: intro 3D (`frontend/src/features/intro3d`, generator bryły `tools/intro3d/build_body.mjs`, strona testu `intro-test.html`,
  three.js, fflate, testy intro 3D). Pakiet źródłowy
  `update_intro3d/` zostaje w repozytorium (nie trafia do paczek).

## 1.44.0 – Wersja KLIENTA z licencją offline (Ed25519)
* **Dwie edycje.** Wersja właściciela (z generatorem licencji) działa jak dotąd – bez licencji. Wersja **klienta** powstaje poleceniem
  `python tools/build_release.py --edition client` / `python tools/build_desktop.py --edition client` (PepeMarketWizard_KLIENT_… /
  PepeMarketWizard_DESKTOP_KLIENT_…) i **nie zawiera** generatora, funkcji podpisywania, klucza prywatnego ani historii licencji – kod
  generatora w panelu jest wycinany przy kompilacji (PMW_EDITION=CLIENT), a weryfikator paczek odrzuca paczkę klienta z takimi elementami.
* **Klucz publiczny wydawcy**: `backend/masterquo/licensing/client_config.py` → `PUBLIC_KEY_HEX`. Pusty = paczka klienta się nie zbuduje
  (czytelny błąd), a uruchomiony klient pokazuje błąd konfiguracji. Build sprawdza, że to nie jest klucz prywatny właściciela.
* **Ekran aktywacji** przed intro i menu: logo, **TWÓJ HWID** + Kopiuj, **KLUCZ LICENCYJNY** + Wklej + Aktywuj; komunikaty: zły format /
  podpis, licencja wygasła (z datą), inny komputer, cofnięcie / błąd zegara. Po aktywacji „Licencja aktywna”, zapis klucza w
  `%APPDATA%\PepeMarketWizard\license.dat`, przejście do intro i menu.
* **Weryfikacja przy każdym starcie** (i co 10 min): prefiks → base64url → podpis kluczem publicznym → v == 1 → exp → hw == get_hwid()
  (ta sama funkcja HWID co w generatorze). Zapisany ważny klucz = bez ekranu aktywacji; wygasły / inny komputer = powrót do ekranu z powodem.
* **Ochrona przed cofnięciem zegara**: ostatni znany czas w license.dat; zegar wcześniejszy o ponad 24 h = blokada „Wykryto cofnięcie
  zegara systemowego”. Z internetem (nagłówek Date HTTPS, 3 s) wygaśnięcie liczone z czasu z internetu, a różnica zegara > 24 h =
  „Błąd zegara systemowego”.
* **Zakładka LICENCJA** (wersja klienta): użytkownik, typ, wygaśnięcie, pozostałe dni, HWID + Kopiuj, **Zmień klucz**; ostrzeżenie na
  ekranie, gdy zostały ≤ 3 dni.
* **Blokada funkcji** – jeden moduł `licensing/gate.py`: bez ważnej licencji silnik (MT5, strategie, modele) nie startuje, API ekranów
  odpowiada 402, WebSocket jest zamykany, zmiana trybu i wejście w FOREX są odrzucane, bramka wykonania nie dopuszcza nowych wejść
  (zarządzanie otwartymi pozycjami i SL/TP bez zmian); Training Studio też wymaga licencji. Po aktywacji silnik startuje bez restartu.
* HWID: klucz jest przypisany do komputera tylko wtedy, gdy wydawca wpisze HWID klienta; klucz „bez przypisania HWID” działa na każdym
  komputerze (offline nie da się go przypiąć przy pierwszej aktywacji).
* Testy: `tests/test_license_client.py` (15) + test na rozpakowanej paczce klienta. Dokumentacja klienta: `docs/LICENCJA_PL.md`.

## 1.43.0 – Generator licencji (offline, Ed25519)
* **Nowa zakładka GENERATOR LICENCJI** w panelu systemowym (Ustawienia · Tryb pracy · STOP · Diagnostyka · Centrum Treningowe),
  ten sam wygląd. Narzędzie właściciela, bez logowania i haseł. Szczegóły formatu: `docs/LICENCJE_PMW1_PL.md`.
* **Para kluczy Ed25519** (PyNaCl / libsodium): „Utwórz parę kluczy”, klucz publiczny (hex) z „Kopiuj”, „Eksportuj kopię zapasową klucza
  prywatnego” (okno „Zapisz jako”), „Importuj klucz prywatny” (inny klucz – tylko po potwierdzeniu, poprzedni zachowany jako kopia).
  Klucz prywatny w `%APPDATA%\PepeMarketWizard\owner\private.key` – poza folderem programu, nigdy w kodzie, repozytorium ani paczce
  (`.gitignore`, weryfikator paczek sprawdza nazwę i treść).
* **Generator**: nazwa / ID użytkownika, HWID (Wklej, „Użyj HWID tego komputera”, „bez przypisania HWID”), ważność 7 / 30 / 90 / 365 dni,
  własna data (kalendarz) albo bezterminowa, notatka. Klucz `PMW1-…` = base64url(payload + podpis Ed25519),
  payload `{v:1, u, hw, iat, exp}`. Walidacja: puste ID, zły format HWID, data z przeszłości.
* **HWID**: MachineGuid (rejestr) + UUID płyty głównej (SMBIOS) → SHA-256 → `XXXXX-XXXXX-XXXXX-XXXXX` (Base32 Crockford).
* **Historia licencji** (SQLite w folderze właściciela): wyszukiwanie, sortowanie, kopiowanie klucza, usuwanie wpisu; status aktywna /
  wygasła liczony z daty.
* **Sprawdź klucz**: odczytane dane, poprawność podpisu, wygaśnięcie, przypisany HWID (ten / inny komputer).
* Zależności: `pynacl 1.6.2`, `cffi 2.1.1`, `pycparser 3.12` (sumy SHA-256 dla Windows x64, Python 3.12 / 3.13). Aplikacja DESKTOP po
  aktualizacji raz odświeży swoje środowisko Pythona (paczki pobrane wcześniej pip bierze z pamięci podręcznej).
* Testy: `tests/test_licensing.py` (16) – m.in. zmiana 1 znaku na każdej pozycji klucza = klucz nieważny, wygasły, bezterminowy,
  z HWID i bez, API z CSRF.
* Bez zmian: handel, strategie, STOP / SL, limity ryzyka. Licencje niczego jeszcze nie blokują w bocie.

## 1.42.11 – eksport danych i trening w aplikacji DESKTOP
* **Naprawa eksportu historii z MT5 w aplikacji DESKTOP:** proces eksportu (i każdy inny proces treningu na Pythonie bota) dostawał
  PYTHONPATH tylko z folderem `backend` – w aplikacji DESKTOP biblioteki (numpy, pandas, MetaTrader5 …) są dołączane właśnie przez PYTHONPATH,
  więc eksport kończył się od razu `ModuleNotFoundError: No module named 'numpy'`, a wszystkie modele głównego treningu były pomijane
  z „brak danych (eksport nie ukończony)”. Teraz procesy na Pythonie bota zachowują biblioteki aplikacji; osobne środowiska modeli
  (.venv_candles, .venv_kronos, .venv_granite …) nadal dostają tylko `backend`.
* Ta sama przyczyna – naprawione też: **Kierunek TH** („proces treningu zakończył się kodem 1”) i **rodziny modeli** („No module named 'numpy'”).
* **Centrum Treningowe Pepe:** przyczyna nieudanego eksportu jest pokazana przy każdym modelu i na początku podsumowania (było „błędy 0”).
  Przed Granite TTM i SDformerFlow Centrum zwalnia bezczynne modele prognoz (Kronos zostaje) i czeka do 15 min na wolną pamięć; gdy RAM
  nadal ≥ progu Memory Governor (80 %), pokazuje zajętość RAM i co zrobić – zamiast „za mało pamięci (LIMIT_HEAVY)”.
* Sprawdzone na Pythonie bez bibliotek z bibliotekami tylko w PYTHONPATH (jak w aplikacji DESKTOP): błąd odtworzony przed naprawą, po naprawie
  eksport + Legacy ML + prognozy świec, Kierunek TH i rodziny modeli (5/9) wytrenowane.

## 1.42.10 – naprawy treningu i Centrum Treningowe Pepe
* **Nowe Centrum Treningowe Pepe** – jeden prosty widok treningu wszystkich modeli bota (ikona biretu na pasku systemowym, zakładka
  w panelu systemowym, przycisk w ekranie MODELS): wybór instrumentu (OBA / XAUUSD / BTC), **TRENUJ** przy modelu albo **TRENUJ WSZYSTKO**,
  stan każdego modelu per instrument (wytrenowany / w toku / w kolejce / błąd z przyczyną / pominięty z powodem), kolejka z usuwaniem,
  ZATRZYMAJ, historia i log. Treningi idą po kolei, jeden naraz; główny trening jednym przebiegiem `training run` (eksport z MT5 i kontrola
  danych przed treningiem), dalej TrainHub, rodziny modeli, Granite TTM i SDformerFlow. Ustawienie **PROWIZJI** (XAUUSD / BTC) przekazywane
  do treningu. API: `GET /api/v1/pepe-training`, `POST …/train|cancel|remove`, `PUT …/settings`, `GET …/log`.
* **Naprawa:** po treningu SDformerFlow Memory Governor nie zwalniał miejsca treningu – kolejne treningi Granite i SDformerFlow były
  odrzucane do restartu bota.
* **Naprawa:** rodziny modeli (ARIMA / SARIMAX / GARCH / Kalman / breakout …) kończyły się „za mało świec M5: 0” bez wcześniejszego eksportu –
  teraz przy krótkim archiwum biorą zamknięte świece prosto z MT5. Awaria procesu rodziny była niewidoczna (zadanie wisiało jako „w toku”) –
  teraz log procesu i stan BŁĄD z przyczyną. „Trenuj wszystkie” uruchamiało ok. 12 procesów naraz – teraz najwyżej 2, reszta w kolejce.
* **Naprawa:** dostrajanie Granite TTM kończyło się „zbiór danych odrzucony: za mało świec: 0 < 5000”, gdy archiwum świec nie było
  wcześniej wyeksportowane – Centrum najpierw samo pobiera historię z MT5 (eksport przyrostowy). Gdy trwa inny ciężki trening (np. auto-trening
  SDformerFlow przy starcie bota), Centrum czeka na jego koniec zamiast pomijać Granite („trwa inny trening”). Granite bez wag jest od razu
  oznaczony jako niedostępny z instrukcją instalacji. Sprawdzone na żywo: eksport → czekanie → 6 epok → wersja dostrojona.
* **Naprawa:** stan Granite w panelu – wersje liczone osobno dla XAUUSD i BTC, data najnowszej wersji (była najstarsza).
* **Naprawa:** równoczesny zapis stanu zadania rodziny (proces treningu i bot) kończył się błędem `FileNotFoundError …json.tmp`.
* **Naprawa:** skrypty `11_EKSPORT_HISTORII_XAUUSD`, `16_EKSPORT_HISTORII_SCALP`, `19_REPLAY_SCALP`, `32_CENTRUM_TRENINGU`,
  `35_RODZINY_MODELI`, `36_STUDIO`, `37_QUANT_CORE` wymagały `.venv` i nie działały w aplikacji DESKTOP – teraz używają Pythona aplikacji.
* **Naprawa:** `33_KRONOS_INSTALUJ.bat` (od 1.42.8) miał końce linii LF zamiast CRLF – przywrócone CRLF.
* **Naprawa:** przyciski treningu Scalp ML, NSS i kontekstu wskaźników padały od razu („brak eksportu REAL_USER_DATA”), a panel pokazywał
  „uruchomiono” – w Centrum te modele trenują się w głównym przebiegu (najpierw eksport i kontrola danych).
* Instrukcje PDF (administrator, instalacja i trening): nowy rozdział „Centrum Treningowe Pepe” ze zrzutem; Kronos-small w opisie instalacji.
* Bez zmian: STOP / SL, limity ryzyka, dźwignia, strategie.

## 1.42.9 – Kronos zawsze, bez względu na zajętość RAM
* Decyzja użytkownika: **Memory Governor nigdy nie wstrzymuje ani nie zwalnia Kronosa** – prognoza Kronos-small (ok. 0,47 GB) jest liczona
  i pokazywana na wykresie przy każdej zajętości RAM, w każdym profilu pamięci (8 / 12 / 16 GB, AUTO, ECO, BALANCED) i w każdej roli (OBSERVE / ASSIST).
* Pozostałe modele (Chronos-2, TiRex-2, TabICLv2, Granite TTM, SDformerFlow) – reguły governora bez zmian; przy braku pamięci zwalniane są
  one, nie Kronos.
* Uwaga: przy bardzo pełnej pamięci Windows może korzystać z pliku stronicowania – Kronos działa wtedy wolniej, ale nie znika z wykresu.

## 1.42.8 – Kronos-small (prognoza na wykresie także przy małej ilości wolnej pamięci)
* **Kronos przełączony na `NeoQuasar/Kronos-small`** (24,7M parametrów; rewizja `901c26c`, `model.safetensors` sha256 `b082dfcb…`) z tym samym
  tokenizerem `Kronos-Tokenizer-base`, kontekst 512. Szczyt pamięci procesu **ok. 0,47 GB** (Kronos-base 1,07 GB). Sprawdzone na oficjalnych
  wagach: parity z oficjalnym `KronosPredictor` **PASS**, dane referencyjne autorów (pliki regresji dla Kronos-small) **PASS**.
* **Aktualizacja bez ręcznej instalacji:** jeśli Kronos był zainstalowany (wagi Kronos-base na dysku), bot przy starcie sam pobiera przypiętą
  parę Kronos-small (ok. 115 MB, te same sprawdzenia sum ze źródłem co instalator) i ładuje model; stare wagi zostają w folderze do ręcznego
  usunięcia. Nowa instalacja – jak dotąd `33_KRONOS_INSTALUJ.bat` (pobiera już Kronos-small).
* **Memory Governor:** Kronos-small jest modelem lekkim (jak Granite TTM) – nie czeka na gniazdo ciężkich modeli, nie jest zwalniany jako ciężki,
  a w roli ASSIST liczy (i startuje) także przy RAM komputera ≥ progu pauzy; w roli OBSERVE wstrzymywany jak inne opcjonalne prognozy.
* Historia: prognozy z lat 1.37–1.42.7 zachowują nazwę Kronos-base (`kronos:Kronos-base`); identyfikator bieżący `kronos:Kronos-small`.

## 1.42.7 – nowa animacja startowa 3D
* **Nowa animacja startowa 3D** (pakiet `PMW_PAKIET_INTRO_3D`) zamiast filmu: w galaktyce z ciemności wyłaniają się trzy postacie w garniturach,
  środkowa w czerwonej kominiarce; idą w stronę widza i zatrzymują się w połowie drogi; pojawiają się planety FOREX, CRYPTO, OTC; środkowa
  postać kładzie na nie dłoń – błysk i przejście do menu głównego (13,8 s). Scena 3D w czasie rzeczywistym (three.js 0.187.0, fflate 0.8.2),
  kod wzorca przeniesiony 1:1, bryła postaci bajt w bajt; każda klatka jest funkcją czasu. Test klatek 1:1 z wizualizacją: **9/9, 0 % różnicy**.
* Bez dźwięku (przycisk dźwięku ukryty); „PRZEJDŹ DO MENU”, Esc, „Odtwórz intro”, R, Ctrl+Alt+B, raz na sesję i ograniczenie ruchu – jak dotąd.
* Scena ładuje się dopiero przy odtwarzaniu (osobny fragment aplikacji) i jest zwalniana po wejściu do menu; poziom jakości PEŁNY / ŚREDNI /
  NISKI dobierany do komputera w pierwszych sekundach (w ciemności) i zapamiętany; brak WebGL albo utrata kontekstu → komunikat i menu.
* Film `intro.mp4` przeniesiony do `archive/` (nie wchodzi do wydania).
* Bez zmian: silnik MT5, strategie, modele, ryzyko.

## 1.42.6 – Kronos przy wysokiej zajętości RAM
* Zgłoszenie: okno Kronos na CHARTS puste z komunikatem „RAM ≥ 85 % – opcjonalne prognozy AI wstrzymane (Memory Governor)”. Governor
  mierzy zajętość RAM **całego komputera**; powyżej progu pauzy profilu (16 GB: 85 %) wstrzymywał wszystkie prognozy modeli, także tych,
  które od 1.42 biorą udział w decyzjach (ASSIST).
* Model w roli **ASSIST / REQUIRED** (Kronos, modele TSFM) przy RAM ≥ progu pauzy: governor od razu zwalnia **inne bezczynne** ciężkie modele
  (≥ 30 s bez pracy, nie ten, który właśnie liczy); model już załadowany **liczy dalej** (prognoza na załadowanym modelu prawie nie zajmuje
  nowej pamięci); niezaładowany startuje dopiero, gdy zajętość spadnie poniżej progu. Modele OBSERVE – bez zmian (wstrzymywane).
* CHARTS: komunikat wstrzymania Kronosa wskazuje Diagnostyka → Zasoby (co zajmuje pamięć, profil 8 / 12 / 16 GB / AUTO).
* Bez zmian: progi profili, dane rynkowe, pozycje, ryzyko i wykonanie (governor nigdy ich nie wstrzymuje).

## 1.42.5 – CHARTS 1:1 z wizualizacją
* **Ekran CHARTS przebudowany 1:1 według wizualizacji** (pakiet `PMW_PAKIET_CHARTS_1DO1`): wykres główny, okna RSI / MACD, okno Kronos i panel
  opcji w wyglądzie wzorca; rysowanie kodem wzorca (bez `lightweight-charts`), przejścia 2400 / 1500 ms w kuli FOREX. Test pikselowy 1:1
  (8 scenariuszy, zegar wirtualny, szum wzorca 0 %): **8/8**, różnice 0,003–0,022 %.
* **Dane wyłącznie z API bota** (ekran tylko odczytuje – żadnych zleceń ani zapisów): świece na żywo (XAUUSD + BTC z MT5), wskaźniki **jak
  silnik bota** (okresy EMA / RSI z profilu interwału, sygnał MACD = SMA(9) – zgodność ≤ 5e-6), Kronos (rola ASSIST, stany puste).
* **Strategie bota jako wskaźniki w koszykach** (FX_SMC, FX_SCALP, FX_HEDGE, S01–S12, SH) z markerami ▲▼, poziomami planu i kartą
  **PLAN BOTA**; wynik sygnału tylko ze stanu w bocie; TP3 tylko tam, gdzie strategia go definiuje (SH); szanse modeli tylko ze
  skalibrowanego prawdopodobieństwa (inaczej „—” ze stanem); komunikat czytnika ekranu o nowym sygnale; włączniki pamiętane lokalnie.
* **Backend**: poziomy sygnałów SH (wejście, SL, TP1–TP3 z udziałami, RR netto, BE, horyzont) zapisywane razem z sygnałem (migracja 0028)
  i zwracane przez `/api/v1/sh/signals` z wynikiem planu; sygnały koszyków zapisują `routed_auto` (czy reguła była w routingu AUTO).
* **Strefy bota tylko z wybranego interwału** (`/api/v1/market-zones`); liczenie stref uruchamia nowa zakładka **Ustawienia → Strefy
  rynkowe** (Przelicz / LIVE dla XAUUSD i BTC). Wybór interwałów pracy Kronosa przeniesiony do **Ustawienia → Kronos – interwały**.
* **Session Volume Profile każdej sesji** (port PMW-SVP-1, zgodność z silnikiem **27/27**, test w zestawie testów); profil widocznego
  zakresu z `GET /api/v1/svp/visible`.
* CHARTS działa także **bez WebGL** (widok uproszczony); poprawki: chip trybu wykonania nie zasłania nagłówka ekranów planet.
* Bez zmian: wykonanie MT5, strategie, modele, limity ryzyka i STOP.

## 1.42.4 – modele na komputerach 8 GB i 12 GB RAM, audyt kodu
* **Zmierzone szczyty pamięci procesów modeli** (CPU, float32): Kronos 1,07 GB · TiRex-2 0,94 · Chronos-2 0,84 · TabICLv2 0,67 ·
  Granite TTM 0,37; bot ok. 0,7 GB. Budżety profili wynikają z tych pomiarów.
* **`LOW_MEMORY_8GB`**: Granite TTM + **jeden** ciężki model w pamięci naraz – wszystkie modele (Kronos, Chronos-2, TiRex-2, TabICLv2)
  mogą pracować, przed załadowaniem jednego pozostałe są zwalniane; budżet procesów PMW 2,5–3,3 GB; SDformerFlow (trening) wyłączony.
* **Nowy `LOW_MEMORY_12GB`**: Granite TTM + **dwa** ciężkie modele naraz, bezczynny zwalniany po 5 min; budżet 3,5–5 GB.
* **Nowy `AUTO`** i automatyczne dopasowanie: profile AUTO / LOW_MEMORY_16GB / BALANCED na komputerze z ≤ 10 GB RAM działają jako
  LOW_MEMORY_8GB, z ≤ 14 GB – jako LOW_MEMORY_12GB (na 16 GB i więcej nic się nie zmienia). ECO / MANUAL / wybrane ręcznie 8 / 12 GB zostają.
  Diagnostyka → Zasoby pokazuje profil wybrany i faktycznie stosowany.
* **Audyt** (raport: `update_1_42/raport/AUDYT_1_42_4.md`): wyścig w walidacji biblioteki formacji (status COMPLETED widoczny przed
  zapisem raportu – `report_id` pusty) naprawiony; skrypty 23–31, 39 i `tools/trening.cmd`, `tools/ic.cmd` działają także w aplikacji
  Windows bez `.venv` (wspólny `tools/pmwpy.cmd`: `.venv` albo `runtime\python` + biblioteki aplikacji); drobne poprawki martwego kodu.

## 1.42.3 – TiRex-2 i TabICLv2 przy Smart App Control (numpy 2.5.5 zablokowany)
* Zgłoszenie z logu `instalacja_chronos2_granite_*.log` (po 1.42.2 Chronos-2 i Granite TTM instalują się poprawnie, parity PASS):
  TabICLv2 – `DLL load failed while importing _pocketfft_umath: Zasady kontroli aplikacji zablokowały ten plik`; TiRex-2 – mylące
  `cannot import name 'NP_SUPPORTED_MODULES' from 'torch._dynamo.utils'`. Wspólna przyczyna: Windows (Smart App Control) blokuje bibliotekę
  DLL **numpy 2.5.5**, używanej tylko w `.venv_tirex2` i `.venv_tabicl`; torch łapie tylko „brak modułu”, więc zablokowany DLL psuł import torch.
* `.venv_tirex2` i `.venv_tabicl` używają teraz **numpy 2.5.4** – tej samej wersji co Chronos-2 i Granite TTM (na tym komputerze ładuje się
  bez blokady); te same pliki koła i sumy SHA-256; zależności tirex-2 (`numpy>=2.1.3`) i tabicl spełnione; TiRex-2 i TabICLv2: parity PASS.
* TiRex-2 importuje numpy przed torch – blokada Windows pokazuje się jako `APP_CONTROL_BLOCKED` z prawdziwą przyczyną, nie „brak pakietu”.
* Ponowne uruchomienie instalatora wymienia numpy 2.5.5 → 2.5.4 w tych dwóch środowiskach (reszta zostaje, wagi nie są pobierane drugi raz).

## 1.42.2 – instalatory modeli po przeniesieniu folderu programu („did not find executable at …”)
* Zgłoszenie z logów `instalacja_kronos_*.log` / `instalacja_chronos2_granite_*.log`: folder programu skopiowany z innego miejsca /
  innego użytkownika Windows razem z gotowymi środowiskami `.venv_kronos`, `.venv_chronos2`, `.venv_granite`, `.venv_tirex2`,
  `.venv_tabicl`. Środowisko Pythona zapamiętuje w `pyvenv.cfg` bezwzględną ścieżkę do starego `runtime\python\python.exe` – instalator
  „używał istniejącego” i kończył się błędem PIP / VENV.
* Nowy `backend/mq_venv.py`: przy przeniesionym środowisku i tej samej wersji Pythona `pyvenv.cfg` jest przepinany na bieżący
  `runtime\python` (zainstalowane pakiety zostają, nic nie jest pobierane ponownie; kopia oryginału: `pyvenv.cfg.moved_bak`); gdy to
  niemożliwe (inna wersja Pythona, uszkodzenie) – środowisko jest odsuwane do `<nazwa>_old_<czas>` (nie kasowane) i tworzone od nowa.
* Działa w `33_KRONOS_INSTALUJ.bat`, `34_DEEP_INSTALUJ.bat`, `38_MODELE_CHRONOS2_GRANITE.bat`, `41_AI_TABICL_TIREX_INSTALUJ.bat`,
  `42_MODELE_8GB_GRANITE_TIREX.bat`, `10_PROGNOZY_INSTALUJ.bat` (`.venv_candles`) oraz przy każdym starcie bota (tylko przepięcie –
  procesy modeli startują bez ponownej instalacji).

## 1.42.1 – TiRex-2 na Windows bez kompilatora C++, profil 8 GB RAM (Granite TTM + TiRex-2)
* **Naprawa instalacji TiRex-2** (`VERIFY` z „Set TORCHDYNAMO_VERBOSE=1…”): pakiet tirex-2 0.5.0 ma bezwarunkowe `@torch.compile`
  na `ResidualBlock`; na Windows bez MSVC TorchInductor kończył się `InvalidCxxCompiler`. W procesie TiRex-2 TorchDynamo jest
  wyłączony – model liczy w trybie eager (te same wagi i wyniki; zgodność z oficjalnym API PASS, różnica 0,0). Wymuszenie kompilacji:
  `PMW_TIREX_COMPILE=1`. Wystarczy ponownie uruchomić `41_AI_TABICL_TIREX_INSTALUJ.bat tirex2` – zgodne pliki nie są pobierane drugi raz.
* **Profil pamięci `LOW_MEMORY_8GB`**: tylko Granite TTM (lekki) + jeden ciężki model naraz (TiRex-2 albo TabICLv2); Kronos, Chronos-2
  i SDformerFlow nie są ładowane; ciężki model zwalniany 90 s po ostatnim użyciu, a inny bezczynny ciężki proces – przed załadowaniem
  nowego; budżet procesów PMW 2–3 GB; progi RAM 85 / 90 / 94 %; 2 wątki (ciężkie) / 1 (lekkie).
* **`42_MODELE_8GB_GRANITE_TIREX.bat`**: instaluje tylko Granite TTM + TiRex-2 i (gdy bot nie działa) ustawia profil `LOW_MEMORY_8GB`.
* Wybór profilu pamięci wrócił do UI: **Diagnostyka → Zasoby** (poziom, RAM, procesy modeli, zmiana profilu z potwierdzeniem).

## 1.42.0 – nowy interfejs: cinematic, kula FOREX, panele systemowe; stary interfejs usunięty; modele ASSIST i zlecenia koszyków FX
* **Interfejs (pełna przebudowa)**: `#/menu` – film intro (raz na sesję, „PRZEJDŹ DO MENU”, ESC, ograniczenie ruchu) i menu
  PEPEMARKETWIZARD TEAM z planetami 01 FOREX · 02 CRYPTO · 03 OTC (CRYPTO / OTC: „tryb w przygotowaniu”, bez zmiany profilu bota);
  `#/forex` – przelot do kuli FOREX, panele MODEL A (predykcje modeli) i MODEL B (silnik sygnałów) z prawdziwych danych, cztery planety:
  **CHARTS** (wykres, wskaźniki, strefy, profil wolumenu, plan, sygnały AI, okno Kronos + wybór interwałów pracy Kronosa),
  **SIGNALS** (sygnały silnika / scenariuszy / SH, bramki ścieżki, ocena wszystkich modeli, strategie, wyniki),
  **MODELS & BACKTEST** (obserwatorium modeli, trening, backtest, Monte Carlo z raportem), **ROI** (PAPER / AUTO_DEMO / AUTO_LIVE);
  `#/system?p=settings|mode|stop|diagnostics` – szuflada paneli systemowych nad bieżącym ekranem (ta sama logika co w 1.41).
* Stary interfejs 1.41 przeniesiony do `archive/ui_1_41/` (poza buildem i paczkami). Przekierowania starych adresów:
  `#/wykresy` → CHARTS, `#/pepe-signal`/`#/sygnal` → SIGNALS, `#/trening`/`#/modele` → MODELS, `#/profits` → ROI,
  `#/ustawienia` → Ustawienia, `#/system-control` → Tryb pracy, `#/diagnostyka` → Diagnostyka, pozostałe (`#/galaxy`, `#/neural-city`, …) → menu.
* Okno startowe Windows: nowy wygląd (czarna głębia, PEPEMARKETWIZARD TEAM, linie postępu) i przycisk **WEJDŹ**; protokół z Go bez zmian.
* Nowy endpoint tylko do odczytu: `GET /api/v1/montecarlo/validations/{run_id}/report`.
* **Modele: OBSERVE → ASSIST** (decyzja użytkownika, jednorazowa migracja `data/upgrade/1.42.0.json`): Chronos-2, Granite TTM i TiRex-2 na
  ścieżkach ACTIVE / SCALPING / HEDGING oraz Kronos na SCALPING / HEDGING. ASSIST może tylko **wstrzymać** wejście przy świeżej prognozie
  przeciwnej do strony setupu – nigdy nie otwiera pozycji. Nie wymaga raportu walidacji (żaden raport nie jest wymyślany); REQUIRED
  ustawione wcześniej przez użytkownika zostaje. Moduły MQL5 pracują dalej w analizie (ACTIVE).
* **90 strategii – zlecenia FOREX**: plany koszyków FX_SMC / FX_SCALP / FX_HEDGE (PositionPlan na symbolu bota) trafiają do istniejącej
  ścieżki SH: koordynator → wspólny silnik ryzyka z Twoimi limitami → intent + atomowa rezerwacja ryzyka → executor. Jeden plan na
  zdarzenie, każdy sygnał najwyżej raz, świeżość ≤ 3 świece (max 30 min), unieważnienie gdy cena jest za SL lub minęła TP1.
  Przełącznik `baskets.profiles.FOREX_MT5.execution` = `AUTO_SH` | `SIGNALS_ONLY`. CRYPTO / OTC – nadal ręcznie.
* Bez zmian: tryb wykonania rachunku, STOP, limity ryzyka, stawki, dźwignia, SL, strategie złota, silnik, MQL5.

## 1.41.0 – pełna aktualizacja: zachowanie strategii złota, TiRex-2 + TabICLv2, 6 modułów MQL5, 3 rynki, 9 koszyków / 90 strategii
* **Zachowanie złota**: inwentaryzacja 38 strategii i 29 modeli przed/po, raport `strategy_preservation.json`, kopia konfiguracji
  `data/backups/pre-1.41.0`, migracja idempotentna; stare strategie bez nowych bramek i bez drugiej trasy wykonania.
* **TiRex-2** w runtime TSFM (pin rewizji + SHA-256, worker JSON-lines, governor) i **TabICLv2** jako estymator confidence Quant
  (`100 × p_event_raw`, UNCALIBRATED, asynchronicznie, kontekst z ledgera / przyczynowej rekonstrukcji); automatyczna instalacja w tle.
* **Moduły MQL5**: SDformerFlow (port PyTorch, prawdziwy trening/checkpoint/resume/fine-tune, bootstrap na H1), graf cech Cellular 10K,
  COA i BChimp (optymalizacja kompozytu badawczego), G7 SMC Radar, Exponential Trend Channel (cechy as-of); osobne osie stanu.
* **Trzy profile rynku**: FOREX_MT5, CRYPTO_FOMO_PERPS (publiczne dane Hyperliquid, MANUAL_ONLY), OTC_GOLD_POCKETOPTION (własny feed,
  WAITING_FOR_OTC_FEED); **9 koszyków × 10 = 90 strategii** na wspólnych detektorach DET-1, selektor OFF/AUTO/MANUAL_SELECT,
  deduplikacja zdarzeń, konflikty, 30 planerów hedge, OTC_PAYOFF_GATE (CALL+PUT 100 @ 80% = −20), ledger SIGNAL_SIMULATION.
* **Centrum treningu**: komponenty TH_SDFORMERFLOW i ETC_LOG_CHANNEL, job OPTIMIZE, import/eksport, aktywacja, rollback.
* UI: nowe sekcje w „Wykresy bota” i karta komponentów w Centrum treningu (bez przebudowy menu). Szczegóły: `docs/AKTUALIZACJA_1_41_PL.md`.

## 1.40.6 – Granite TTM na Windows 11 z Smart App Control (WinError 4551)
* Zgłoszenie z logu instalacji: Chronos-2 zainstalował się poprawnie, a sprawdzenie Granite TTM kończyło się
  `OSError: [WinError 4551] Zasady kontroli aplikacji zablokowały ten plik … torch\lib\shm.dll`. Windows (Smart App Control) blokował
  bibliotekę **torch 2.11.0** ze środowiska Granite, a **torch 2.14.1** (Chronos-2, Kronos) ładował się na tym samym komputerze bez problemu.
* `.venv_granite` używa teraz **torch 2.14.1** – tej samej wersji co Chronos-2 i Kronos (te same pliki koła, sumy SHA-256 bez zmian).
  `granite-tsfm 0.3.11` deklaruje zachowawczo `torch<2.12`; zgodność sprawdzona na torch 2.14.1: test identyczności i zgodności
  z oficjalnym API (parity PASS), determinizm, brak zaglądania w przyszłość, prognoza testowa i dotrenowanie – OK. Instalacja Granite
  przebiega z `--no-deps` (wszystkie 64 pakiety przypięte z sumami; sprawdzone dla Windows cp313 / cp312).
* Ponowne uruchomienie instalatora na istniejącym `.venv_granite` wymienia torch 2.11.0 na 2.14.1 (reszta zostaje).
* Gdy Windows zablokuje bibliotekę modelu, instalator mówi to wprost (kod `APP_CONTROL_BLOCKED`, „Smart App Control / zasady kontroli
  aplikacji”) zamiast mylącego „brak pakietu – powtórz instalację”.

## 1.40.5 – instalacja Kronos na Windows (FileNotFoundError przy pobieraniu wag)
* Zgłoszenie z logu instalacji: pobieranie `NeoQuasar/Kronos-base/model.safetensors` kończyło się `FileNotFoundError` dla pliku
  `…\.partial\NeoQuasar__Kronos-base@<40 znaków rewizji>\.cache\huggingface\download\<…>.incomplete`. Biblioteka huggingface_hub
  w trybie `local_dir` tworzy taki plik tymczasowy; ścieżka miała ok. 270 znaków – ponad limit 260 znaków (MAX_PATH) Windows.
* Instalator Kronos pobiera teraz pliki bezpośrednio (jak instalator Chronos-2 / Granite): krótki folder roboczy `.partial\model` /
  `.partial\tokenizer`, plik `*.part`, wznawianie przerwanego pobierania (również po ponownym uruchomieniu instalatora), te same
  kontrole ze źródłem (LFS SHA-256 / git blob SHA-1, rozmiar) i ten sam manifest. Najdłuższa ścieżka w folderze wag: ok. 110 znaków.
* Sprawdzone: prawdziwe pobranie wag Kronos-base + tokenizera (przerwane w połowie i wznowione), `verify` – OK; test instalatora
  pilnuje braku drzewa `.cache` i długości ścieżek.

## 1.40.4 – samonaprawa składników bota (ModuleNotFoundError: No module named 'click.core')
* Zgłoszenie z logu: silnik kończył start błędem `ModuleNotFoundError: No module named 'click.core'` – w folderze składników
  `%LOCALAPPDATA%\PepeMarketWizard\pyenv\cp313-…` brakowało pliku pakietu (zwykle kwarantanna antywirusa, czyszczenie dysku albo
  przerwane kopiowanie). Launcher sprawdzał tylko znacznik `ok.json`, więc uszkodzony folder uznawał za gotowy.
* **Sprawdzenie przy każdym starcie**: każdy plik zapisany przez pip w listach `*.dist-info/RECORD` (ścieżka + rozmiar) musi istnieć
  z tym rozmiarem, a pakietów musi być tyle, ile pinów w `requirements-win.txt` (ok. 30 ms). Uszkodzony folder jest usuwany (albo
  odkładany jako `.broken-…`, gdy pliki są zablokowane) i składniki instalują się ponownie.
* **Druga linia obrony**: jeśli silnik mimo to zakończy start błędem importu (`ModuleNotFoundError` / `ImportError` / `DLL load failed`),
  launcher sam instaluje składniki ponownie i uruchamia silnik drugi raz.
* Testy Go: wykrycie brakującego / obciętego pliku i brakującego pakietu, rozpoznanie błędu importu; sprawdzenie na prawdziwej
  instalacji 42 pakietów bota – bez fałszywych alarmów.

## 1.40.3 – audyt błędów aplikacji i launchera
Przegląd: analiza statyczna Pythona (ruff) i Go (go vet, staticcheck dla Windows), 189 endpointów GET w trybie demo i rzeczywistym bez
terminala (0 błędów 500, 0 wyjątków w logach), wszystkie 41 ekranów w Chromium (0 błędów JS), wszystkie 46 plików .bat (odwołania
do skryptów, wymagań i modułów). Poprawione:
* **Okno nie robi się puste po błędzie ekranu**: globalna osłona błędów pokazuje komunikat z przyczyną oraz przyciski „Menu główne” /
  „Odśwież”, znika po przejściu na inny ekran; brakujący fragment ekranu (aktualizacja przy otwartym oknie) – jedno automatyczne odświeżenie.
* **Launcher po aktualizacji**: jeżeli na porcie działał silnik innej wersji z tego samego folderu danych (np. uruchomiony z .bat),
  launcher go zatrzymuje i uruchamia bieżącą wersję zamiast podłączać się do starej; silnika innego folderu nigdy nie zatrzymuje.
* **Launcher i inne instalacje Pythona na komputerze**: pip, sprawdzanie składników i silnik nie dziedziczą `PYTHONHOME`, `PYTHONPATH`
  ani ustawień `PIP_*` (`PIP_REQUIRE_VIRTUALENV`, `PIP_USER`, `PIP_TARGET`…), które psuły wbudowanego Pythona lub instalację;
  proxy zostaje. Zapis folderu składników ponawiany przez ~10 s (blokady antywirusa).
* **Awaria okna** (panic w dowolnym wątku) zapisuje ślad w `logs\launcher_crash.txt`.
* **Pliki .bat**: tryb UTF-8 Pythona we wszystkich skryptach uruchamiających Pythona – znaki spoza cp1250 w logach nie przerywają skryptu.
* Odczyt wyjścia procesów potomnych (Studio, MiniRocket) w UTF-8 z zastępowaniem – brak `UnicodeDecodeError`; instalatory modeli
  wymuszają `PIP_USER=0` (pip.ini z `user = true`).
* Testy: `test_ui_error_boundary.py` (wszystkie ekrany bez błędów JS, osłona, odświeżenie), testy Go (wymiana starego silnika,
  czyste środowisko Pythona).

## 1.40.2 – poprawka instalatora modeli (Granite TTM, Chronos-2, Kronos, deep)
* **Instalacja z aplikacji desktop nie kończyła się**: instalator uruchomiony z aplikacji dziedziczył `PYTHONPATH` bota (folder `backend`
  i pakiety bota). pip w `.venv_granite` / `.venv_chronos2` / `.venv_kronos` / `.venv_deep` uznawał pakiety bota w tej samej wersji
  (np. `scipy 1.18.1`) za „już zainstalowane” i pomijał je – środowisko modelu było niekompletne, a sprawdzenie instalacji kończyło się błędem.
  Teraz każdy krok instalatora dostaje czyste środowisko (bez obcego `PYTHONPATH`, `PYTHONHOME`, nadpisań `PIP_*`, bez katalogu
  użytkownika); ustawienia proxy i PATH zostają. Ponowna instalacja na istniejącym, niepełnym środowisku je uzupełnia (nie trzeba nic usuwać).
* Test `tests/test_installer_env.py`; pełna instalacja Granite TTM uruchomiona tak jak z aplikacji (z zanieczyszczonym `PYTHONPATH`) – OK.

## 1.40.1 – poprawka startu aplikacji desktop („silnik zakończył się podczas startu”)
* **Start silnika odporny na awarię pojedynczej części**: każdy podsystem (MT5, modele Chronos-2 / Granite TTM / Kronos, Memory Governor,
  Quant Core, …) startuje osobno; błąd jednego jest zapisywany z pełnym śladem w `logs/engine_console.log`, zdarzeniem `START_DEGRADED`
  i polem `start_failures` w `/api/v1/health` – reszta aplikacji działa, zamiast kończyć cały proces.
* **Memory Governor na Windows**: pomiar pamięci procesów przez `kernel32` / `psapi` z jawnymi prototypami ctypes (64-bitowy HANDLE, BOOL);
  gdy Governor nie da się uruchomić, modele działają jak w 1.39 (bez zarządzania pamięcią), a silnik startuje.
* **Diagnostyka**: błąd przed uruchomieniem serwera kończy się kodem 5 z komunikatem „BŁĄD STARTU SILNIKA” i śladem w logu oraz
  w `logs/engine_crash.txt`; awarie natywne (DLL, ctypes) zostawiają stos wszystkich wątków (faulthandler).
* **Launcher desktop**: okno błędu pokazuje ostatnie linie logu z tego uruchomienia (bez szukania pliku); kod 3 = port zajęty,
  kod 4 = inna kopia silnika trzyma folder danych → launcher czeka do 60 s i podłącza się, gdy tamta odpowie; nieudany start nie wpada
  już w cichą pętlę ponownych uruchomień.

## 1.40.0 – IBM Granite TTM zamiast FinCast, Memory Governor (16 GB) + harmonogram AI, trening Granite, nowy panel WTC$PEPE, optymalizacja UI
* **Granite TTM** (`ibm-granite/granite-timeseries-ttm-r2`, R2 512-96, Apache-2.0, 0,8 M parametrów, `.venv_granite`, granite-tsfm 0.3.11): wybrany
  walk-forwardem na prawdziwych danych XAUUSD (Q4 2025) spośród 4 wariantów R2 / R2.1; normalizacja tylko z okna kontekstu, prognoza punktowa,
  parytet z oficjalnym API, 349 MB RSS procesu. Wyniki: żaden model (Granite, Chronos-2, Kronos) nie pokonał prognozy „ostatnia cena” – rola OBSERVE.
* **FinCast wycofany** (RETIRED): nie jest instalowany ani ładowany (silnik, kod vendor, wymagania usunięte); historia prognoz zostaje pod `fincast`;
  ustawienia migrowane z kopią `settings.v139.bak.json` i historią zmian; role nie przechodzą na Granite.
* **Kontrakt PMW-PRED-2** rozszerzony o checkpoint, snapshot, opóźnienie, świeżość, stan walidacji i profil danych; Granite w ModelHub, koordynatorze
  ACTIVE, odbiornikach SH (grupa korelacji TSFM_PRICE – bez podwójnego liczenia), porównaniu modeli i panelach.
* **Memory Governor + harmonogram AI** (`resources/governor.py`): pomiar RAM systemu i procesów (bez psutil), progi 75 / 80 / 85 %, budżet PMW 6 / 8 GB,
  wspólny slot ciężkiej inferencji (Kronos / Chronos-2), wstrzymanie opcjonalnych prognoz jako STALE z powodem, zwalnianie bezczynnych ciężkich
  procesów pod presją, wątki CPU z profilu, bramka treningu. Profile LOW_MEMORY_16GB (domyślny) / ECO / BALANCED / MANUAL; konfiguracja v15 (kopia
  `config.v14.bak.json`); API `/api/v1/resources`.
* **Trening Granite** w Centrum treningu: eksport z walidacją, osobny proces, zamrożony backbone, podział z embargo, test na niewidzianych danych,
  wersje z SHA-256, aktywacja tylko gdy lepszy od bazowego, powrót do BASE, przerwanie.
* **WTC$PEPE** – nowy układ panelu z paczki `WTC_PEPE_2_1_HTML` (radar sygnałów, prognozy modeli, stan rynku, tarcza makro, KPI, matryca modeli z pamięcią
  procesów, karta Granite TTM, 14 modułów → prawdziwe ekrany) na danych bota; wartości demonstracyjne paczki nie są pokazywane.
* **Wydajność UI** (zmierzone w Chromium): menu Galaxy 0,7 → ~34 FPS (filmy boczne przeskalowane 720×1280 → 240×426, bez rozmycia tła / filtrów
  na zmieniających się warstwach, planety przesuwane transformacją, adaptacyjna jakość wg rzeczywistego czasu klatki), Chart Lab montowany na
  żądanie i bez przebudowy przy identycznym odpytaniu, wykresy Multi-Chart rysowane dopiero gdy widoczne. Szczegóły: `docs/WYDAJNOSC_UI_1_40_PL.md`.
* Dokumentacja: `docs/MIGRACJA_FINCAST_GRANITE_1_40_PL.md`, ROLLBACK 0e, instrukcja PDF (Granite, Memory Governor), `38_MODELE_CHRONOS2_GRANITE.bat`.

## 1.39.0 – LIVE od startu, GARCH w PMW_HG09, intro startowe, menu Galaxy V2, WTC PEPE 2.1 (Chart Lab + SVP), instrukcja PDF
* **LIVE od startu (na polecenie użytkownika)**: `execution.start_mode = "AUTO_LIVE"` (konfiguracja v14, kopia `config.v13.bak.json`);
  przy starcie z prawdziwym terminalem `ModeManager.apply_start_mode()`. `execution.live_autobind = true`: pierwsza decyzja na rachunku
  **REAL** wiąże LIVE z tym rachunkiem (`LIVE_AUTOBIND`); DEMO i dane syntetyczne nigdy nie są wiązane; inny rachunek dalej blokuje
  (`ACCOUNT_DIFFERS_FROM_CONFIRMED_…`). Symulator (`--demo`) nie stosuje trybu startowego.
* **Zdjęte bramki walidacji** (wybór użytkownika „Bramki walidacji”): VALIDATED wariantów SC/HG, skalibrowany model zdarzeń i znana
  prowizja nie blokują już AUTO_LIVE – są ostrzeżeniami planu; REDUCE na NETTING bez walidacji dozwolone z ostrzeżeniem. **Bez zmian**:
  STOP, limity ryzyka (konfigurowane przez użytkownika), spread, deduplikacja, uzgadnianie z MT5, wymóg rachunku REAL, ścieżka główna.
* **GARCH (VOL_GARCH) w PMW_HG09**: `volatility_method = VOL_GARCH` liczy sigmę z aktywnego, zatwierdzonego modelu rodziny VOL_GARCH
  (GARCH(1,1), pakiet arch; `TF.garch_sigma` przyczynowo, parametry zamrożone w planie); bez gotowego modelu `NO_DATA / GARCH_NOT_READY` –
  bez cichego zastępstwa. Przełącznik i stan modelu w panelu „Pakiet 20 strategii”; `/api/v1/sh/strategies` zwraca `garch`; replay
  `sh pack-replay --garch-json`.
* **Intro startowe** (`features/galaxy/BootScreen.tsx`, port `boot_overlay` z paczki): 8,5 s, „$PEPEMARKET WIZARD” + „They call us cult
  but we are something more”, siatka cyfrowa → sieć neuronowa; POMIŃ INTRO / Esc, Ctrl+Alt+B / ↻ INTRO, ograniczone animacje → koniec,
  twardy limit czasu, nigdy nie blokuje aplikacji (montuje się pod spodem), raz na sesję.
* **Menu główne Galaxy V2** (`#/menu`, `features/galaxy/`): 1:1 z referencją FULL NEURAL MESH – 7 planet (WTC PEPE w środku), pełna sieć
  K7 = 21/21 animowanych połączeń (n(n−1)/2 przy dodawaniu planet), boczne emitery AI (wideo + canvas), dolne błyskawice, edytor
  „Projektuj” (przeciąganie, nazwa, rozmiar, pozycja, kolor, **sekcja bota**, efekty, dodaj / usuń, eksport / import JSON, reset).
  Planety otwierają prawdziwe ekrany (WTC PEPE → #/pepe-wtc, Brain Signal → #/pepe-signal, PEPE$BANK → #/lightning, PEPE$ROI → #/profits,
  Models → #/modele, Signals → #/sygnal, Settings → #/ustawienia); bez sekcji – „Niepołączony moduł”. Status z backendu (MT5 ONLINE /
  DEMO SIM / OFFLINE / UNKNOWN), nigdy udawane „AI ONLINE”. Dawne menu Neural City: `#/neural-city`. JOIN THE CULT otwiera Galaxy.
* **WTC PEPE 2.1** (`features/towers/chartlab/`): CUSTOMIZE CHART – motywy, Candles / Hollow / Heikin Ashi / Line / Area, EMA×2, VWAP, BB,
  RSI, MACD, ATR (osobne panele), SVP, SMC (okres, kolor, grubość), presety (zapis, wczytanie, import / eksport JSON ze schematem
  `PMW-CHARTLAB-1`, reset). Session Volume Profile z POC i Value Area dla okna lub ostatniej sesji London / New York / Asia (UTC),
  największy impuls 3 / 5 / 8 / 12 świec. Wszystko na prawdziwych świecach `/api/v1/candles` (bez danych syntetycznych paczki demo).
* **Instrukcja PDF** `release/Instrukcja_Instalacja_Modele_Trening_PepeMarketWizard.pdf` (`tools/make_install_guide.py`): instalacja bota,
  tryb LIVE, Kronos-base / Chronos-2 / FinCast, rodziny modeli, trening i aktywacja, GARCH w HG09, Centrum treningu, walidacja, menu,
  aktualizacja i powrót. Podręczniki administratora / użytkownika: rozdział 1.39.
* Testy: `test_live_start.py`, `test_sh_pack.py` (GARCH), `test_ui_galaxy.py`, `test_ui_wtc_chartlab.py`, `test_chartlab_calc.py`
  (+ `tests/js/chartlab_calc.test.mjs`), `test_install_guide.py`, `test_ui_sh_pack.py` (przełącznik HG09); testy menu przeniesione na `#/neural-city`.

## 1.38.0 – Pakiet 20 strategii XAUUSD: 10 HEDGING (PMW_HG01–HG10) + 10 SCALPING (PMW_SC01–SC10)
* **Katalog** (`sh/pack/catalog.py`, `config/sh_strategy_pack_v2.json`): jedno źródło nazw, rodzin, klastrów, grup logiki, TF, parametrów,
  polityk hedge, wersji i hasha wariantu; status walidacji per wariant (bez danych MT5 użytkownika: NOT_VALIDATED). Jawna konwencja
  1 pip XAUUSD = 0,10 USD (`PMW_XAU_PRICE_0_10_V1`).
* **Detektory** 20 wariantów (wspólne cechy przyczynowe liczone raz na TF i cykl; SELL = dokładne lustro BUY), **solver** dwóch TP
  (SC: TP1 ≥ 25 pips, RR planu netto ≥ 2; HG: TP1 ≥ 40 pips, RR koszyka netto ≥ 3 w scenariuszu celu), koszty bez podwójnego spreadu,
  nieznana prowizja = scenariusz, `TARGET_UNREACHABLE` / `RR_NOT_ESTIMABLE` zamiast odsuwania celu lub skracania SL.
* **10 polityk hedge** na istniejącym koszyku (`Basket.policy`): jedna aktywacja, ratio ≤ 0,50 bieżącej bazy, limit po partialu,
  timeout = wyjście koszyka, intencja `HEDGE` w IntentLedger + rezerwacja RiskBook, NETTING = odmowa z powodem, STOP blokuje nowy hedge.
* **Integracja** w istniejącym cyklu SH: arbitraż po `signal_id` (jedno wejście na ekspozycję, deterministyczny priorytet), ryzyko
  z profilem wariantu, DecisionCoordinator ze `strategy_id`, plany z planowanymi absolutnymi TP1/TP2 (bez BE), kontrola poślizgu po fillu.
  Legacy SCALPING/HEDGING i S01–S12 bez zmian. Migracja 0027 (`strategy_id`, `signal_tf`; stare = LEGACY_*).
* **Plan PMW-PLAN-2 i wykresy**: strzałka potwierdzonego sygnału, Entry/SL/TP1/TP2 bez TP3, RR netto vs brutto, stan hedge; warstwa
  „Pakiet 20” z filtrami, panel „Pakiet 20 strategii” na stronie Strategie, tożsamość wariantu i TF w PEPE$SIGNAL, pełne M3
  (180 s, brak zastępczego M15), token generacji odpowiedzi.
* **Replay / walidacja** (`python -m masterquo sh pack-replay`, zadanie runnera `sh_pack`, `39_PAKIET_20_WALIDACJA.bat`): te same detektory,
  solver i polityki; STOP_FIRST, 3 odcinki walk-forward, bootstrap blokami dni, stres kosztów, HEDGE vs NO_HEDGE vs REDUCE; werdykt per wariant.
* Testy: `tests/test_sh_pack.py` (24), `tests/test_ui_sh_pack.py`. Dokumentacja: `docs/strategies20/`.

## 1.37.0 – Trzy przetrenowane modele prognoz: Kronos-base, Chronos-2, FinCast (prawdziwa inferencja, SHADOW)
* **Kronos → Kronos-base** (`NeoQuasar/Kronos-base` @ `2b554741`, 102,3M; tokenizer bez zmian). To największy publiczny wariant – Kronos-large (499,2M)
  według autorów nie jest udostępniony (sprawdzone: karta modelu i lista repozytoriów organizacji). Ten sam serwis, ten sam proces, bez drugiej
  instancji; po załadowaniu sprawdzana jest tożsamość checkpointu (liczba parametrów 102 310 592), przy braku pamięci stan RESOURCE_LIMIT –
  **bez cichego przejścia na Small/Mini**. Historyczne rekordy „Kronos-small” zachowują nazwę. Po aktualizacji z 1.36 Kronos ma stan
  „brak zweryfikowanych wag” do czasu `33_KRONOS_INSTALUJ.bat` (lub przycisku „Zainstaluj model Kronos”).
* **Chronos-2** (`amazon/chronos-2` @ `29ec3766`, 120M, Apache-2.0) i **FinCast** (`Vincent05R/FinCast` @ `2d7d90b1`, ok. 1B, Apache-2.0):
  każdy w osobnym procesie i własnym środowisku (`.venv_chronos2`, `.venv_fincast`), oficjalne API (Chronos2Pipeline / FFM z kodu autorów,
  `weights_only=True`, `strict=True`), przypięte rewizje + rozmiar + SHA-256 każdego pliku, test zgodności adaptera z oficjalnym wywołaniem.
* **Instalator** `38_MODELE_CHRONOS2_FINCAST.bat` (`tools/tsfm_setup.py`): środowisko, pakiety z sumami (Windows), pobieranie z wznowieniem,
  instalacja offline (`--from-dir`), weryfikacja i prognoza testowa; przyciski „Zainstaluj / Sprawdź” w panelu. Wagi nie wchodzą do paczki.
* **Połączenie z botem**: wspólna migawka zamkniętych świec, kolejka z deduplikacją, historia i rozliczanie (`tsfm_forecasts`, migracja 0026: MAE,
  pinball, pokrycie 80%), kontrakt PMW-PRED-2 (REGRESSION, cena, UNCALIBRATED – bez sztucznego prawdopodobieństwa), ModelHub, koordynator (ACTIVE)
  i SH (SCALPING / HEDGING). Role **OBSERVE** (domyślnie) / **ASSIST** (aktualna przeciwna prognoza = czekaj) / **REQUIRED** (brak / nieaktualna /
  niezgodna prognoza = brak wejścia) – ASSIST i REQUIRED tylko po pozytywnej walidacji na danych rzeczywistych dla bieżącego checkpointu
  i z potwierdzeniem. Modele mogą wyłącznie wstrzymać setup; Execution Lock, limity ryzyka, spread, deduplikacja zleceń i STOP bez zmian.
* **Walidacja walk-forward PMW-TSFM-WF-1**: trzy modele na tych samych punktach startu vs „ostatnia cena” i momentum (MAE, RMSE, kierunek +
  test dwumianowy, pinball, pokrycie, szerokość pasma); brak łączenia modeli bez osobnej walidacji.
* **UI** (bez zmian wyglądu i nawigacji): nowa zwijana sekcja „Modele prognoz” na stronie „Wykresy bota” – status, checkpoint, urządzenie,
  czasy, linie prognoz z przełącznikami per model (nieaktualne – kropkowane), porównanie, walidacja, role.
* API: `/api/v1/models/foundation` (+ `/forecast`, `/compare`, `/history`, `/validation`, `/job/{name}`, `/install`, `/verify`, `/refresh`, `/validate`, `/use`).
* Testy: `tests/test_tsfm_bot.py`, `tests/test_ui_foundation.py`, kategoria prawdziwych wag `tests/test_foundation_real.py` (w środowiskach modeli),
  zaktualizowane testy Kronosa. Dokumentacja: `docs/MODELE_KRONOS_CHRONOS2_FINCAST_1_37_PL.md`.

## 1.36.0 – Main Menu V2 (8 wież) + wieże PEPE$WTC V4 i PEPE$SIGNAL V1
* **Menu główne V2 – stół neuronowy**: trzech Pepe przy okrągłym stole z **ośmioma** wieżami (PEPE$WTC, PEPE$SIGNAL, PEPE$BANK, PEPE$ROI, STRATEGIES,
  MARKET NEWS, TRAINING LAB, SETTINGS). Małe logo w lewym górnym rogu, nawigacja na górze, bez paneli informacyjnych i bez przycisków na dole.
  Wieże i pasek wywołują ten sam kontroler i otwierają istniejące sekcje; Esc, fokus, klawiatura, reduced motion, pauza, Studio w górnym pasku.
  Tryb 2.5D (brak modeli 3D i riga Pepe – opisane w panelu ⓘ). Menu nie pobiera danych MT5.
* **PEPE$WTC V4** (`#/pepe-wtc`, aliasy `#/wtc`, `#/pepe-wtc`): wykres główny, Multi-Chart Workspace (dodawanie/usuwanie, niezależny TF), Indicator Manager
  tylko z warstwami bota (BB = N/A), Kronos M1/M5 (OFF/AUTO/MANUAL z realnym statusem), AI Live Zones (silnik stref, AUTO/MANUAL, filtr typów),
  **Volume Profile Auto Zones** (silnik PMW-SVP-1: POC, VAH/VAL, HVN, LVN, warstwa na wykresie), Setup Builder z R:R bez zlecenia, checklista, konsensus, MTF.
* **PEPE$SIGNAL V1** (`#/pepe-signal`, aliasy `#/signal`, `#/brain-signal`): jeden rejestr sygnałów (bot-signals + scenariusze silnika + SCALPING/HEDGING),
  filtry, lista wirtualna, wykres sygnału z Entry/SL/TP przewinięty do czasu setupu, warunki ENTRY/TRIGGER/INVALIDATION z checklisty strategii,
  narracja z faktów, tabela z sortowaniem i paginacją, oś zdarzeń, oceny modeli (stan, wersja, czas, semantyka wyniku), konsensus, metryki, MTF.
* `ChartPanel`: opcjonalna osobna warstwa `overlay` i sterowane warstwy 1.33 (bez zmian na istniejących stronach).
* Dawne panele `#/trading-intelligence` i `#/wind` działają bez zmian (menu boczne wież CULT ma do nich wpisy).
* Testy: `tests/test_ui_towers.py` (nowy), `tests/test_ui_neural_city.py` (8 wież). Raport: `docs/wdrozenie_1_36/RAPORT_WDROZENIA_PL.md`.

## 1.35.0 – PMW Quant Core (wspólny silnik obliczeń i Quant MetaModel, SHADOW)
* **Inwentaryzacja wszystkich komponentów** (`docs/quant/INVENTORY.md/.json`, `python -m masterquo quant inventory`):
  * 89 komponentów z rejestrów kodu (SH 37, rodziny 16, Trainhub 6, MM 20, lab, SI, flow, analizy); wiersze grupowe rozwinięte, 78 aliasów złożonych;
  * CatBoost = NOT_IMPLEMENTED, a `sdom` / `quant_momentum` / `renko` / `head_shoulders` / `data_grabber` / `chart_sync` = NO_SPEC (bez odtwarzania algorytmów z nazw);
  * cztery osobne miary pokrycia (katalog ≠ gotowość).
* **Kanoniczne identyfikatory i aliasy** (`quant/ids.py`): TH_RF/TH_XGB/TH_SVM rodzin = modele Trainhub; SEQ_GRU_EVENT = `mm:event_engine_dir3`.
  Jeden artefakt to jeden głos i jeden trening; na granicy koordynatora nigdy nie pojawia się `?`.
* **Snapshot danych** z QC (zamknięte świece, `available_at`, NATIVE/RESAMPLED, luki raportowane bez wypełniania, tick volume jako aktywność feedu), **kontrola kontraktów**
  (NaN/Inf/bool, jednostki, rozkłady, FUTURE_TIME, STALE, LATE_GENERATION, SYNTHETIC≠REAL) i **harmonogram DAG** (jeden właściciel, deadline, atomowa publikacja generacji).
* **Adaptery modeli spoza `all_predictions()`**: reguły SH, wskaźniki, DXY, strefy, Monte Carlo (MODEL_SIMULATED), MM (Kalman, breakout, multi-indicator, SMC, align mean, GPR),
  lab, scalp A oraz **Event GRU**. W 1.33 Event GRU nie miał żadnej ścieżki na żywo – teraz ją ma.
* **Rdzeń numeryczny, jednostki, koszty, EV** (`quant/numeric.py`, `quant/units.py`): koszty z podstawą (spread w cenach nie jest odejmowany drugi raz, nieznana prowizja ≠ zero);
  EV binarne / scenariuszowe; G=2R, L=1R, p=0,6 → 0,8R, próg 1/3.
* **EventSpec i symulator planu** (partiale, BE po potwierdzonym TP2 od następnej świecy, timeout, luka przez stop, polityka świecy niejednoznacznej ustalona z góry, koszty raz).
* **Quant MetaModel**: regresja logistyczna zdarzenia + ridge net R, walk-forward OOF z purge, kalibracja na osobnym bloku, jednokrotny test, ablacja, kryteria promocji,
  artefakty JSON z manifestem i rollbackiem; status z dowodów (`INSUFFICIENT_EVIDENCE` / `VALIDATION_FAILED` / `VALIDATED_SHADOW`).
* **Integracja**:
  * SHADOW domyślnie, zgodność wykonawcza z 1.34;
  * ASSIST tylko po walidacji i jawnym potwierdzeniu – wyłącznie wstrzymanie przez istniejący koordynator (`MODEL_QUANT_HOLD`);
  * API `/api/v1/quant/status|predictions|assessment|jobs|mode|inventory|models/*`, CLI `python -m masterquo quant …`, `37_QUANT_CORE.bat`;
  * sekcje w Koordynatorze decyzji i Centrum treningu.
* **Poprawki istniejących modułów**:
  * `evaluation/engine.py` nie traktuje już Wilsona z liczności kalibracji jako niepewności p(x) (PMW-EVAL-ENGINE-2);
  * koordynator nie traktuje czasu z przyszłości jako wieku 0 (`MODEL_REQUIRED_FUTURE_TIME`).
* Meta-model **nie był trenowany na danych rzeczywistych** (brak terminala i danych użytkownika w środowisku budowania): ledger zaczyna się zbierać po aktualizacji.
  Bez migracji bazy; nowe pliki tylko w `<dane>/quant/`.

## 1.34.2 – przycisk Studio w menu Neural City
* Przycisk **Studio** (stan i uruchamianie Pepe Data & Training Studio, 1.33) był w bocznym menu dawnego menu głównego i zniknął razem z nim.
  Teraz jest na pasku narzędzi Neural City (prawy dolny róg) oraz, jak dotąd, w górnym pasku paneli i w menu bocznym wież.
* Wykryte przez końcową regresję UI (`test_ui_pmw133`); test sprawdza teraz oba miejsca.

## 1.34.1 – poprawka instalacji na Windows
* **Błąd w 1.33.0 i 1.34.0:** instalacja zależności na Windows kończyła się „[BLAD] Instalacja pakietow nie powiodla sie”.
  * Przyczyna: statsmodels 0.15 wymaga pakietu `formulaic` (oraz `interface-meta` i `wrapt`), których nie było w
    `requirements/requirements-win.txt`. Instalacja `pip --require-hashes` zatrzymuje się na pierwszej nieprzypiętej zależności.
  * Testy w kontenerze Linux instalowały pakiety bez sprawdzania sum i błędu nie wykryły.
* **Poprawka:** `formulaic==1.2.2`, `interface-meta==2.0.1` i `wrapt==2.5.2` dodane z sumami SHA-256 kół Windows (cp312, cp313).
  Pełne domknięcie zależności sprawdzone dla Windows x64, Python 3.13 i 3.12. Bot przechodzi testy modeli z tymi wersjami.
* **Nowe narzędzie `tools/check_requirements_win.py`:** symuluje instalację każdego pliku requirements dla Windows (markery Windows,
  sumy, Python 3.13 i 3.12). `tools/build_release.py` uruchamia je przed budową paczki i przerywa ją przy błędzie.
* Bez innych zmian względem 1.34.0.

## 1.34.0 – Menu główne Neural City V7.0 i launcher JOIN THE CULT (TASK 001)
* **Menu główne Neural City** (`#/menu`): neuronowy Pepe przy holograficznym stole z siedmioma wieżami według zatwierdzonej grafiki.

  | Wieża | Otwiera istniejący panel |
  |---|---|
  | **PEPE$WTC** | Trading Intelligence |
  | **PEPE$SIGNAL** | Wind Portal |
  | **PEPE$BANK** | Lightning Tower |
  | **MARKET NEWS** | Kontekst rynku |
  | **STRATEGIES** | Strategy Lab |
  | **SETTINGS** | Ustawienia |
  | **PEPE$ROI** | Profits |

  * Wieże i górny pasek uruchamiają jeden kontroler z sekwencją SELECTED → STOP_ROTATION → PEPE_REACH → CONTACT → PORTAL → NAVIGATE.
    Esc anuluje, podwójne kliknięcie jest ignorowane, po powrocie fokus wraca na wieżę.
  * Karty Winratio / ROI (Dietz) / Equity pokazują dane bota ze znacznikiem źródła albo N/A.
  * Tryb **2.5D**: pierścienie hologramów, cząsteczki, prąd, rdzeń, gest Pepe, portal, intro z lotem przez sieć neuronów.
  * Jakość Cinematic / Balanced / Performance, pauza, ograniczony ruch.
  * Na małym ekranie pod sceną pojawia się lista wież.
* **Aliasy tras** (stare i nowe nazwy): `#/wtc`, `#/pepe-signal` (`#/brain-signal`), `#/pepe-bank` (`#/ai-agent`), `#/market-news`,
  `#/strategies`, `#/settings`, `#/pepe-roi` (`#/leaderboard`).
* **Nowe etykiety** w menu bocznym wież, tytułach okna i mapie ekranów.
* **Launcher JOIN THE CULT** (przeglądarka i okno Windows): tłem jest dostarczona grafika Pepe przemawiającego (proporcje zachowane),
  przycisk jest na dole pośrodku.
  * Animacje: fade-in, poświata, hover, kliknięcie.
  * Przejście do panelu dopiero po sprawdzeniu połączenia z silnikiem; błąd zostawia launcher z komunikatem.
  * Wszystkie dotychczasowe funkcje okna startowego pozostają.
* **Grafiki:** `tools/neural_city_assets.py`. Stare nazwy wież i przykładowe liczby z grafiki są usunięte inpaintingiem, a sumy są
  w `frontend/public/assets/neural/zrodla.json`.
* **Testy:** `tests/test_ui_neural_city.py` (9). Testy launchera i menu przeniesiono z `test_ui_cult.py`, który zostaje dla paneli wież.
* **Opis:** `docs/NEURAL_CITY_I_LAUNCHER_1_34_PL.md` (mapa tras, zmienione pliki, ograniczenia, brakujące zasoby 3D).
* **Bez zmian:** wnętrza paneli, strategie, modele, ryzyko, wykonanie, MT5, konfiguracja i baza bota. Ustawienia animacji menu są
  zapisywane tylko w przeglądarce.

## 1.33.0 – wszystkie aktualizacje: audyt i 15 rodzin modeli, wskaźniki + DXY + plany Scalp/Hedge + SVP, Data & Training Studio, architektura decyzji
* **Audyt modeli (AUD):**
  * kontrakt prognoz PMW-PRED-2: liczby skończone (nigdy bool), schematy wyników per zadanie, horyzont bez wymyślania, JSON bez NaN;
  * interwał M3 w całym łańcuchu;
  * `dxy_missing` = rzeczywista dostępność DXY;
  * Kronos REQUIRED powiązany z odciskiem ustawień;
  * ARIMA / SARIMAX dopasowywane na zwrotach skalowanych do wariancji 1, bo SARIMAX na H1 nie zbiegał.

  Lista znalezisk i napraw: `docs/AUDYT_I_NAPRAWY_MODELI.md`.
* **15 rodzin modeli (PMW-FAM-1):** TS_ARIMA, TS_SARIMAX, VOL_GARCH, MICROSTRUCTURE, PAIR_COINT, STATARB, KALMAN_LS, BREAKOUT, TH_RF, TH_SVM,
  TH_XGB, SEQ_LSTM, SEQ_GRU, RL_PPO, NLP_SENTIMENT oraz adapter SEQ_GRU_EVENT.
  * Każda ma trzy osie stanu, magazyn artefaktów (manifest, sumy, próbka inferencji), aktywację wyłącznie ręczną, rollback i role
    OFF / SHADOW / ASSIST. ASSIST wymaga walidacji APPROVED na danych REAL.
  * LSTM / GRU / PPO działają w osobnym środowisku `.venv_deep` (`34_DEEP_INSTALUJ.bat`).
  * Nowe pliki: `35_RODZINY_MODELI.bat`, `python -m masterquo families`; sekcja „Rodziny modeli 1.33” w Centrum treningu.
  * Karty modeli: `MODEL_CARDS/families/`.
* **Wskaźniki PMW-IND-1:**
  * AVWAP sesja / zdarzenie / ręczny (pasma σ, wersje kotwic);
  * spread względem sesji;
  * semiwariancja;
  * XAUUSD × DXY na zwrotach H1 bez forward-fill;
  * OFI / arkusz MT5;
  * cechy profilu sesji.

  Zakładka **Precision → XAUUSD × DXY i wskaźniki PMW** (`#/dxy`). Narzędzia agenta: `get_pmw_indicators`, `get_dxy_relation`.
* **Plany Pepe Scalp Plan / Pepe Hedge Plan (PMW-PLAN-1):** plan vs fill, SL v2 po BE, noga hedge z poziomem aktywacji; konto NETTING
  oznaczone jako „niedostępne”. Warstwy **Scalp Plan / Hedge Plan / AVWAP / SVP** są na każdym wykresie, a przełączanie nie zmienia zleceń.
* **SVP (PMW-SVP-1):**
  * profile SESSION / RANGE / VISIBLE / LIVE / FROZEN;
  * strefy MANUAL / ALGORITHM / AI z wersjami;
  * propozycja AI walidowana względem snapshotu.

  Narzędzie **Precision → SVP** (`#/svp`); agent `get_svp_profiles`.
* **Pepe Data & Training Studio:** osobna aplikacja (`PepeTrainingStudio.exe`, `36_STUDIO.bat`, przycisk **Studio** ze stanem w górnym pasku
  i w menu CULT).
  * Rejestr 72 zadań (`docs/MODEL_DATA_MATRIX.json`).
  * Eksport BOT_CACHE / MT5_DIRECT (pełna historia) pod wspólną blokadą eksportu z botem.
  * Paczka per zadanie z atomowymi etapami i sumami, test ładowania w czystym procesie.
  * Import do bota jako nieaktywny kandydat (rollback, skrzynka odbiorcza przy starcie). Studio nigdy nie składa zleceń.
* **Architektura decyzji (PMW-ARC-1):**
  * 10 kontraktów typowanych;
  * jeden Decision Coordinator dla ścieżek ACTIVE i SCALPING/HEDGING;
  * role modeli OBSERVE / ASSIST / REQUIRED (`config.decision.required_models`, domyślnie puste);
  * węzeł MODELS w drzewie decyzji ACTIVE;
  * DecisionRecord obu ścieżek (migracja 0025);
  * wspólna **atomowa rezerwacja** limitów portfela, przez co dwie ścieżki naraz nie przekroczą `max_open_positions`;
  * intencje wykonania z deduplikacją i rozliczaniem UNKNOWN z rekonsyliacji, bez ponownej wysyłki;
  * replay stary/nowy (`python -m masterquo.decision.replay`);
  * panel **Koordynator decyzji** (`#/decyzje`).

  Opis: `docs/DECISION_LOGIC.md`, `docs/ARCHITECTURE_BEFORE_AFTER.md`.
* **Konfiguracja v13:** nowe sekcje `indicators`, `families`, `decision`. Pierwszy start zostawia nietknięty plik 1.32 jako
  `data\config.v12.bak.json`, potrzebny do rollbacku (1.32 odrzuca nowe sekcje). Baza: migracja 0025 jest addytywna.
* **Nowe API:**
  * `/api/v1/indicators/*`, `/api/v1/plans/chart`, `/api/v1/svp/*`, `/api/v1/families/*`;
  * `/api/v1/studio/import|imports|status|launch`, `/api/v1/decision/status|records/{id}`.
* **Testy:** `test_integration_u1`, `test_indicators_u2`, `test_plans_svp_u3`, `test_families_u4`, `test_studio_u5`, `test_decision_arc_u6`,
  `test_ui_pmw133`, `test_config_v13`. Zaktualizowane oczekiwania: M3 w rejestrze TF, PMW-PRED-2, lista migracji, config v13.
* Bez zmian: tryby SIGNALS/PAPER/AUTO DEMO/AUTO LIVE, STOP nowych wejść, limity użytkownika, wymagania brokera, strategie S01–S12 i SH
  (gdy żaden model nie ma roli ASSIST/REQUIRED, decyzje są identyczne jak w 1.32, co potwierdza replay). Execution Lock nie wraca.

## 1.32.0 – CULT UI: launcher JOIN THE CULT, intro, Main Menu (6 wież), Lightning / Wind / Control / Strategy Lab
* **Launcher „JOIN THE CULT”** (launcher.jpg): w aplikacji Windows osobne małe okno startowe (`desktop/splash.html`, grafika wbudowana
  w EXE) z dotychczasowymi funkcjami (postęp, wybór danych, błąd + ponów, logi, zamknij) i nowym stanem **SYSTEM READY**; dopiero JOIN
  THE CULT powiększa okno do 85 % obszaru roboczego monitora i ładuje panel (`?pmw_joined=1#/menu?intro=1`). Silnik działa w tle także
  przed kliknięciem; jego awaria w trakcie oczekiwania pokazuje błąd zamiast „gotowe”. W przeglądarce: launcher na początku sesji,
  panel montowany dopiero po kliknięciu (przycisk czeka na stan bota i WebSocket).
* **Main Menu – miasto sześciu wież** (menu.jpg): Lightning, Ice (→ Precision), Wind, Control, Strategy Lab, Fire (→ Trading
  Intelligence); podgląd po najechaniu (opis + bieżąca wartość z bota), kliknięcie / Enter → przybliżenie kamery → panel; animacja
  postaci i efektów żywiołów; pasek: wynik, win rate, aktywne sygnały, equity – ze znacznikiem źródła. **Intro 6 s** (storyboard
  0,0–6,0 s), raz po JOIN, „Pomiń intro” / Esc; ograniczone animacje → bez intro i bez przybliżenia.
* **Lightning Tower – Live Signals Center**, **Wind Portal – AI Engine Core** (rodziny modeli z katalogu, macierz konsensusu bez
  uśredniania różnych jednostek, ślad decyzji, Monte Carlo nieskalibrowane, kontekst MTF, dryf; mapy przepływu modułów z dawnego menu),
  **Control Tower – Bot Management Center**, **Strategy Lab** – na istniejących endpointach bota.
* **Dane:** rodzaj każdej wartości: REAL / DEMO / DEMO · symulator / brak danych / nieaktualne / błąd synchronizacji; dane rynkowe na
  symulatorze nigdy jako REAL; brak łącza z botem → pasek „nieaktualne”. Bez wymyślonych ROI, win ratio, sald ani skuteczności AI.
* **Zapis ustawień (Control Tower):** progi CONFIRMED / EARLY, filtry (makro, konflikt D1, max spread), wybór strategii, limity ryzyka,
  szablon wiadomości Telegram (walidowane zmienne, podgląd na ostatnim sygnale albo oznaczonym przykładzie, zawsze „Analysis only –
  not an order.”), przełączniki wiadomości, **presety strategii** (`data/presets/strategy.json`, tylko pola sterowania strategią).
  Nowe API: `/api/v1/system/resources` (CPU/RAM komputera bota), `/api/v1/telegram/preview`, szablon w `/api/v1/telegram/test`,
  `/api/v1/presets/strategy` (lista, zapis, wczytanie, reset), `/api/v1/telegram/template` (GET / PUT). Szablon i presety są w
  osobnych plikach (`data/telegram/signal_template.json`, `data/presets/strategy.json`) – `config.json` bez nowych kluczy, więc 1.31
  nadal go czyta po powrocie (sprawdzone).
* **Usunięte:** menu trzech wież 3D z 1.26 (three.js wypada z zależności); widoki Precision / Dyscypline / Profits bez zmian.
* **Testy:** `tests/test_ui_cult.py` (launcher, intro, 6 wież, nawigacja, znaczniki danych, panele w 3 szerokościach, zapis konfiguracji,
  potwierdzenia, ograniczone animacje, jeden WebSocket), `tests/test_cult_backend.py`, testy okna w `desktop/desktop_test.go`;
  zaktualizowane `test_ui_pages`, `test_ui_wizard`, `test_ui_interface_129`.
* Bez zmian: strategie, progi domyślne, ryzyko, koszty, tryby SIGNALS/PAPER/AUTO DEMO/AUTO LIVE, STOP, TP/SL, modele, MT5, Telegram.

## 1.31.0 – Kronos AI Forecast (przetrenowany Kronos-small, lokalnie, SHADOW)
* **Model:** NeoQuasar/Kronos-small + Kronos-Tokenizer-base (oficjalne wagi, przypięte rewizje `901c26c…` / `0e01173…`), kod Kronos (MIT)
  w `backend/kronos_runtime/vendor/kronos` – zmieniony tylko import (własna przestrzeń nazw zamiast ogólnego `model`). Bez treningu w bocie.
* **Osobne środowisko i proces:** `.venv_kronos` (PyTorch 2.14.1 CPU z PyPI, pakiety tylko z sumami SHA-256 –
  `requirements/requirements-kronos-win.txt`), proces `kronos_runtime.worker`: model ładowany raz, tryb eval, bez gradientów, GPU tylko
  gdy CUDA działa (test), inaczej CPU z przyczyną. Instalacja: przycisk **Zainstaluj model Kronos** albo `33_KRONOS_INSTALUJ.bat`
  (`cu126`/`cu128` dla GPU). Wagi sprawdzane z metadanymi źródła (LFS sha256 / git blob sha1), tylko safetensors, manifest z sumami;
  **Sprawdź instalację** – sumy, ładowanie, prognoza testowa i porównanie z wynikiem autorów. Po instalacji działa offline.
* **Dane:** zamknięte świece z istniejącego mostu MT5 (bez drugiego połączenia), XAUUSD i BTC przez mapowanie symboli (BTC dopiero po
  potwierdzeniu), M1–H1 (domyślnie M5 i M15, M30 natywnie). Kontrola jakości (kolejność, duplikaty, geometria OHLC, braki, luki w sesji,
  świeżość), kalendarz sesji mierzony na świecach brokera (przerwy dzienne i weekendy) do czasów przyszłych świec – niepewny kalendarz
  wstrzymuje prognozę. Wolumen: real_volume / tick_volume (oznaczony: to nie obrót) / bez wolumenu; amount = syntetyczne przybliżenie.
* **Serwis:** prognoza po nowej zamkniętej świecy albo na żądanie, kolejka z deduplikacją i limitem, limit czasu z restartem procesu,
  stan i przyczyna zamiast pozornej prognozy; prognozy zapisywane przed wynikiem i rozliczane prawdziwymi świecami (MAE vs „ostatnia
  cena”, kierunek); osobno dane rzeczywiste i syntetyczne.
* **Integracja:** kontrakt PMW-PRED-1 (REGRESSION, jednostka cena, kalibracja „nie dotyczy”), rejestr modeli, osobny kontekst w ocenie
  SCALPING/HEDGING (zgodność/konflikt z innymi modelami i strukturą, bez uśredniania). Domyślnie **OBSERVE** – bez wpływu na decyzje;
  **REQUIRED** tylko po pozytywnej walidacji walk-forward na danych rzeczywistych i potwierdzeniu – może wyłącznie wstrzymać setup.
* **Walidacja walk-forward** na świecach użytkownika (DEV/TEST chronologicznie, horyzonty bez nakładania, odniesienia: ostatnia cena
  i momentum, test dwumianowy, zastrzeżenie o możliwym nakładaniu z pretreningiem).
* **Panel „Kronos AI Forecast”** (Wykresy bota), instrukcja `INSTRUKCJA_KRONOS.md`, raport `docs/KRONOS_RAPORT_WDROZENIA.md`, migracja
  bazy 0024 (tabela `kronos_forecasts`, addytywnie), ustawienia w osobnym pliku `data/kronos/settings.json` (config.json bez zmian).
* Bez zmian: strategie, progi, ryzyko, koszty, tryby, STOP, TP/SL, pozostałe modele.

## 1.30.1 – poprawki po pełnej regresji: panel Neural Cyberpunk bez zawieszania (bez GPU), FFT bez fałszywego TIMEOUT po starcie
* **Naprawa:** animowany „mózg” na pulpicie Neural Cyberpunk przerysowywał statyczną warstwę (ok. 700 linii, każda z osobnym
  rozmyciem `shadowBlur` w trybie `lighter`) przy każdym odświeżeniu rejestru modeli, czyli co kilka sekund. Bez akceleracji GPU
  (rysowanie programowe, np. Windows VPS / maszyna wirtualna, przeglądarka testowa) każde takie przerysowanie blokowało całe okno
  na ok. 10 s, a przy 1440 px panel otwierał się po 20–40 s. Teraz warstwa statyczna rysuje się tylko przy zmianie rozmiaru,
  a poświata powstaje w jednym przejściu rozmycia; dane z rejestru i tryb są czytane bez restartu animacji. Pomiar w Chromium bez
  GPU (1440×900): otwarcie panelu ok. 1 s zamiast 20–40 s, płynna animacja (ok. 58 klatek/s zamiast ok. 2). Wygląd bez zmian.
  Usterka była już w 1.17–1.30.0; wykrył ją test `test_nc_panel` w pełnej regresji 1.30.
* **Naprawa:** pierwsze obliczenie FFT po starcie programu wliczało do limitu 10 s jednorazowe ładowanie biblioteki `scipy.signal`
  (ok. 1–1,5 s, a gdy cały program dopiero startuje – ponad 10 s). Karta „Analiza sygnału → FFT” pokazywała wtedy „TIMEOUT > 10s”
  aż do następnej świecy. Wątek analityki ładuje teraz biblioteki raz, przed pierwszym obliczeniem; limit dotyczy samego obliczenia
  (nowy test `test_library_load_is_not_counted_in_the_timeout`; wykryte przez `test_ui_analytics` w pełnej regresji 1.30).
* Bez zmian w logice bota, strategiach, ryzyku, trybach, danych i API.

## 1.30.0 – system licencji usunięty (na Twoją prośbę)
* **Program działa bez klucza** – usunięte: strażnik licencji przed nowymi wejściami (S01–S12, ręczne, SCALPING/HEDGING), blokada
  powiadomień Telegram o nowych sygnałach, okno KEY FOR MAGIC, License Manager (OWNER), obszar „Licencje”, oznaczenia OWNER/CLIENT
  (pasek stanu, tytuł okna i aplikacji Windows), API `/api/v1/license*` i `/api/v1/owner/*`, moduł `backend/masterquo/license`,
  serwer licencji `license_server/`, `edition.json`, narzędzie wydania wersji CLIENT (`tools/stamp_client_edition.py`,
  `PRZYGOTUJ_PACZKE_KLIENTA.bat`) i zależności Windows dodane tylko dla licencji (`cryptography`, `cffi`, `pycparser`).
* Jedna wersja programu: paczki `PepeMarketWizard_DESKTOP_1_30_x.zip` (aplikacja Windows) i `PepeMarketWizard_1_30_x.zip` (folder).
* Dawny link `#/licencje` otwiera Ustawienia. Pliki licencji pozostałe w folderze danych z 1.27–1.29 (`license_owner.json`,
  `license_owner_key.*`, token licencji) nie są używane ani usuwane automatycznie – można je skasować.
* Bez zmian: strategie, progi, ryzyko, koszty, tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP, wykresy i strefy 1.29, interfejs
  w stylu wież. System licencji 1.27–1.29 pozostaje w historii repozytorium.

## 1.29.0 – licencje bez logowania, wykresy z własnymi ustawieniami i „Wyznacz strefy”, jeden interfejs w stylu wież
Realizacja pakietu aktualizacji (CLAUDE_WDROZENIE.md). Opis, procedury i blokady: `docs/AKTUALIZACJA_1_29_PL.md`; wyniki testów:
`release/RAPORT_KONCOWY.md`.
* **Licencje 1.1 (serwer) / OWNER bez logowania:** klucz urządzenia Ed25519 (Windows DPAPI), podpisane żądania administracyjne
  (PMW-ADMIN-v1, ±120 s, trwała ochrona przed powtórzeniem), parowanie poleceniem `admin-keys add` w powłoce serwera, rotacja
  i odwołanie kluczy, `backup-db`; License Manager z kreatorem parowania; okresy 72h / 7d / 31d (24h – zaawansowane); hasło
  administratora opcjonalne (tylko dla OWNER < 1.29). Adres serwera: tylko HTTPS (localhost do testów), przekierowania odrzucane.
* **Wykresy:** „Wyznacz strefy” w głównym obszarze wykresów (M1 + M5 + M15 domyślnie, pojedynczo, M30, wszystkie cztery), LIVE,
  postęp, błąd, ostatnie udane przeliczenie, stan źródła; strefy tylko na wykresie tego samego instrumentu, symbolu i interwału.
  Własne ustawienia każdego wykresu (kolory, siatka, tekst, wolumen, strefa czasu, kolor i krycie typów stref, etykiety, szablony,
  reset) zapamiętane lokalnie; menu warstw FVG / OB / popyt-podaż / S/R / płynność (hipoteza) / etykiety – także na stronie Strefy.
* **Interfejs:** motyw „trzy wieże” (domyślny; własne kolory nienaruszone), menu według obszarów Precision / Dyscypline / Profits /
  Modele i trening / Ustawienia i diagnostyka / Licencje (tylko OWNER), stan na każdym ekranie (instrument, symbol, MT5, czas ostatnich
  danych, DEMO / LIVE / SYNTETYCZNE, tryb, STOP, edycja i licencja), edycja w tytule okna i aplikacji Windows, mapa ekranów
  (stare linki działają), `prefers-reduced-motion`, fokus klawiatury.
* **Wydania:** build bez `.git` (jawna lista z manifestu), `tools/verify_release.py` (ZIP-slip, sumy, pliki zabronione, sekrety),
  `tools/migration_check.py` (1.28 → 1.29 i powrót na kopiach danych). Paczka CLIENT: **BLOKADA** do czasu prawdziwego serwera HTTPS.
* Bez zmian: strategie, progi, ryzyko, koszty, tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP; Execution Lock nie wraca.
* Niepodpisane cyfrowo (brak certyfikatu). Nie sprawdzono: Windows, prawdziwy MT5, publiczny serwer licencji.

## 1.28.0 – Strefy rynkowe M1/M5/M15/M30, rejestr modeli, pipeline MT5 → trening → bot (Centrum treningu)
Pełny opis, audyt, rejestr modeli, instrukcje, wyniki testów i luki: `docs/STREFY_MODELE_TRENING_1_28_PL.md`.
* **Strefy rynkowe** (Wykresy → Strefy rynkowe): instrument XAUUSD / BTC, niezależny wybór M1/M5/M15/M30 (domyślnie wszystkie cztery),
  „Wyznacz strefy teraz”, „Aktualizacja na żywo” (przeliczenie interwału dopiero po zamknięciu jego świecy; dotknięcia z ceny na żywo
  wstępne), „Zatrzymaj”, status źródła na interwał (połączone / dane nieaktualne / brak danych / błąd), czas danych i przeliczenia, postęp.
  Silnik PMW-MZ-1: S/R ze swingów, popyt/podaż, FVG, order blocks (jawna reguła BOS), równe szczyty/dołki jako płynność WNIOSKOWANA z OHLC,
  konfluencja interwałów; pełny rekord strefy (id, granice, czas źródła i wykrywalności, kierunek, stan wstępna/aktywna/testowana/
  unieważniona/wygasła, niezależne testy, powód, reguła unieważnienia, jakość 0–100 ze składnikami – nie prawdopodobieństwo, wersja);
  brak danych z przyszłości, historia „na chwilę”, łączenie z zachowaniem pochodzenia, limit widocznych stref, parametry skalowane ATR
  i profilem złoto/BTC; odporność na wielokrotny klik, rozłączenie, zmianę instrumentu; starszy wynik nie nadpisuje nowszego.
* **Eksport MT5** (`marketdata/`): historyczny i przyrostowy, partiami z ponawianiem i wznawianiem, deduplikacja (instrument, TF, czas),
  UTC z konwencją DST serwera, tylko zamknięte świece, Parquet + CSV + manifest (parametry, źródło, liczności, zakresy, wersja schematu,
  SHA-256), kontrola kolejności / duplikatów / OHLC, luki sesji odróżnione od braków danych, raport realnej historii; koszty: spread ze
  świec (zmierzony), prowizja tylko z historii transakcji, poślizg = założenie; historycznego bid/ask nie rekonstruujemy. Import danych
  z innej maszyny z weryfikacją sum (MT5 na innym komputerze).
* **Pipeline i Centrum treningu** (Modele i trening → Centrum treningu, `32_CENTRUM_TRENINGU.bat`, `python -m masterquo trainhub`):
  wspólne cechy dla treningu i inferencji, wyższe TF dołączane od zamknięcia, etykiety po kosztach, walk-forward z purgingiem i embargo,
  nietknięty zbiór końcowy, model bazowy, kalibracja, stabilność, ocena po kosztach; modele bazowy / regresja logistyczna / gradient
  boosting / XGBoost osobno dla XAUUSD i BTC; paczki z manifestem; trening w osobnym procesie (kolejka, postęp, logi, anulowanie);
  porównanie wersji, eksport datasetu i paczki; aktywacja wyłącznie ręczna po teście zgodności i predykcji, rollback.
* **Modele**: wspólny kontrakt predykcji PMW-PRED-1 (stan + powód zamiast wartości przy błędzie), rejestr 54 modułów z kategorią i
  stanem na żywo (gotowy / niewytrenowany / trening / błąd / niezgodny / wyłączony), jawne mapowanie na role strategii, jedna grupa
  korelacji = jeden głos, wagi z walidacji rozwojowej; nowe modele = OBSERVATION (nie głosują w strategiach).
* Naprawione w trakcie: dane z symulatora pobierane przez bridge mogły zostać oznaczone jako rzeczywiste (flaga odczytywana jako metoda);
  wspólne połączenie SQLite kolejki zadań używane z dwóch wątków (błąd pod obciążeniem) – jedna blokada; istniejący wyścig w teście
  biblioteki formacji (Structure Intelligence).
* Testy: regresja 83 moduły / 988 testów + 14 modułów UI / 92 testy (Chromium) – szczegóły i poprawki w dokumencie 1.28 §6.
* Zależność Windows: `pyarrow` 26.0.0 (z hashami) – zapis Parquet.
* Bez zmian: strategie, progi, system ryzyka, tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP, licencje; Execution Lock nie wraca.
* Wszystkie treningi w tym środowisku: dane SYNTETYCZNE (symulator). Brak testu z prawdziwym MT5 i Windows; brak dowodu przewagi modeli.

## 1.27.0 – system licencji v1 (OWNER / CLIENT) i sygnały BUY/SELL wszystkich strategii
Realizacja paczki „PepeMarketWizard License System v1.0” (na Twoje polecenie – licencje usunięte w 1.9 wracają w nowej formie) oraz
„niech wszystkie strategie mogą nadawać sygnały buy/sell”. Pełny opis, audyt, uruchomienie i ograniczenia: `docs/LICENCJE_SYSTEM_1_27_PL.md`.
* **Sygnały BUY/SELL wszystkich strategii:** S01–S12 jak dotąd (oba kierunki, także skaner innych rynków); nowe źródła tych samych
  sygnałów bota: SCALPING i HEDGING (READY), Range→Sweep→Retest (READY_SHADOW) i Double Retest v2 (RESEARCH_SETUP_COMPLETE) – BUY i
  SELL, walidacja wobec bieżącej ceny, jeden sygnał na setup, śledzenie WIN/LOSS/TIMEOUT, WebSocket, Telegram; strategie SHADOW /
  badawcze oznaczone jako niezweryfikowane; przełączniki `signals.strategy_sources`. Sygnał nigdy nie składa zlecenia.
* **Serwer licencji** (`license_server/`, osobna paczka): FastAPI + SQLite, klucze 24h / 72h / 7d / 31d pokazywane raz (w bazie tylko
  HMAC), okres od pierwszej aktywacji (UTC), wiązanie z urządzeniem, `DEVICE_MISMATCH`, cofnięcie, reset HWID tylko przez
  administratora, podpisane Ed25519 odpowiedzi z nonce, logowanie administratora (scrypt, sesje bearer), limity zapytań, dziennik
  audytu bez kluczy i tokenów, CLI (init-keys / hash-password / new-pepper / serve / create-license), przykłady Caddy i systemd.
* **OWNER EDITION** (Twoje paczki `PepeMarketWizard_OWNER_1_27_0.zip`, `PepeMarketWizard_DESKTOP_OWNER_1_27_0.zip`): bot bez bramki
  licencji + **License Manager** (Ustawienia → Licencje): logowanie do serwera, generowanie kluczy, lista, cofnięcie, reset HWID,
  audyt. Hasło nie jest zapisywane.
* **CLIENT EDITION** (paczki dla klientów z `PRZYGOTUJ_PACZKE_KLIENTA.bat` / `tools/stamp_client_edition.py` – adres i klucz
  publiczny Twojego serwera): okno **KEY FOR MAGIC** (bez logowania klienta), jeden `LicenseGuard`: walidacja online przy starcie, co
  5 min i tuż przed każdym nowym wejściem (S01–S12, ręczne, SCALPING/HEDGING; także PAPER), bez okresu offline; bez ważnej licencji
  brak nowych wejść i powiadomień o nowych sygnałach – **otwarte pozycje nie są zamykane**, zarządzanie nimi i noga hedge działają.
  Token urządzenia w DPAPI, klucz licencji nie jest zapisywany; odcisk urządzenia: MachineGuid + SMBIOS UUID + wolumin (bez MAC).
* Zależności Windows: `cryptography`, `cffi`, `pycparser` (z hashami) – weryfikacja podpisów po stronie klienta.
* Bez zmian: strategie i ich progi, modele, tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP, limity; Execution Lock nie wraca
  (licencja to jawna bramka edycji CLIENT, widoczna w panelu – w OWNER nie blokuje niczego).
* Testy: `test_license_server` 10/10, `test_license_client` 12/12, `test_license_build` 5/5, `test_ui_license` 2/2,
  `test_strategy_signals` 6/6 (pozostałe uruchomione testy: `docs/LICENCJE_SYSTEM_1_27_PL.md` §8). Nie wykonano: uruchomienia na
  Windows i z prawdziwym MT5, wdrożenia serwera na VPS, testów bezpieczeństwa serwera.

## 1.26.0 – menu główne „trzy wieże” (Precision / Dyscypline / Profits) i mapy przepływu modeli
Realizacja specyfikacji „PEPEMARKETWIZARD — NEURO MAGIC CYBERPUNK”. Opis, kontrole, zrzuty i luki: `docs/MENU_WIEZE_1_26_PL.md`.
* **Menu główne (`#/menu`, pierwszy start):** logo Pepe-czarodzieja (powrót do menu), górny pasek z instrumentem, stanem MT5, świeżością
  danych i trybem bota (z prawdziwych danych; na symulatorze „SYMULATOR”, nigdy „LIVE”), tło – wieża z fioletowymi błyskawicami z
  warstwą na żywo (parallax, mgła, pył, błyskawice, światło kursora w kolorze wieży; statyczne przy ograniczonych animacjach).
* **Trzy wieże 3D (three.js, geometria proceduralna):** Precision (obserwatorium, cyjan/fiolet, kryształ, pierścienie pomiarowe),
  Dyscypline (cytadela, ametyst/szmaragd, runy, brama energii), Profits (skarbiec, złoto/szmaragd, kula energii, orbitujące cząstki).
  Przyciski HTML przy wieżach (klawiatura, dotyk, czytnik ekranu), ruch kamery + portal ~0,56 s, opis wieży. **Kliknięcie wieży
  wyłącznie nawiguje.** Bez WebGL (albo `#/menu?webgl=0`) – te same przyciski z rysunkami wież; tak samo
  automatycznie, gdy scena rysuje się poniżej 5 kl./s przy najniższej rozdzielczości (renderowanie bez GPU – bot potrzebuje procesora;
  wymuszenie 3D: `#/menu?webgl=1`). FPS zmierzony w teście na rendererze programowym SwiftShader: 0,7–1,2 kl./s (bez GPU; na GPU nie mierzono). Ograniczone animacje w systemie = statyczna scena rysowana tylko przy zmianie.
  Adaptacyjna rozdzielczość, pauza
  w tle, zwalnianie zasobów.
* **Mapy przepływu modeli po bokach menu:** dane i analizy (MT5 → świece 7 interwałów → jakość danych → moduły) oraz modele z rejestru
  → SCALPING / HEDGING / drzewo decyzji → decyzje. Impulsy wyłącznie z rzeczywistych zdarzeń jedynego WebSocket, kolor = stan,
  offline = brak impulsów; tooltip, szczegóły, lista modułów, filtry, obrót i zoom. Nowy endpoint `GET /api/v1/telemetry` (stan
  tematów magistrali zdarzeń, rejestr modeli, SH, drzewo decyzji – tylko odczyt).
* **Widoki z własnym tłem:** Precision (wykresy świecowe z MT5, interwały, siatka, warstwy analiz, notowanie, reżim per interwał,
  strefy), Dyscypline (setupy i sygnały: stany obserwacja / formujący się / gotowy / sygnał aktywny / unieważniony / wygasły /
  zakończony, warunki, trigger, unieważnienie, wejście/SL/TP, sprzeczności modeli, ryzyko, wykres; wybór w adresie; „ocena setupu”
  nigdy jako prawdopodobieństwo), Profits (saldo, equity, wynik otwartych, zrealizowany netto, ROI z metodą, win rate W/L/BE,
  prowizje/swapy, wpłaty i wypłaty jako „nie zysk”, obsunięcie tylko z krzywej, deale MT5 vs transakcje, krzywa kapitału, historia,
  porównania ścieżek / strategii / instrumentów / miesięcy). Statystyki: nowe pola `deposits`, `withdrawals`, `per_symbol`.
* **Zasoby:** jedna konfiguracja `frontend/src/features/wizard/assets.ts` (plik → przeznaczenie → pochodzenie), pliki w
  `frontend/public/assets/wizard/`, generator `tools/wizard_assets.py`.
* Dotychczasowe widoki (terminal, pulpit, AI Neural Lab, Centrum sterowania) bez zmian – dostępne z paska terminala (sekcja „Wieże”
  prowadzi do menu) i ze stopki nowych widoków. Bez zmian: tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP nowych wejść, limity
  użytkownika; Execution Lock nie wraca (decyzja z 1.24).
* Testy: nowy `tests/test_ui_wizard.py` (Chromium + WebGL SwiftShader); `test_ui_pages` / `test_ui_analytics` – pierwszy start to
  teraz menu. Wyniki: `docs/MENU_WIEZE_1_26_PL.md` §6.

## 1.25.0 – eksport MT5 → trening, Monte Carlo ścieżek, strefy po restarcie, scenariusz XAUUSD- 2,5–10 USD
Realizacja `PepeMarketWizard_PROMPT_MONTE_CARLO_STREFY_STRATEGIA.md`; audyt: `docs/AUDYT_MC_STREFY_EKSPORT_PL.md`; raport:
`docs/RAPORT_MC_STREFY_STRATEGIA_1_25_PL.md`; punkt powrotu: commit `a10d97a` (1.24.1).
* **Eksport MT5 do treningu (priorytet 4A):** plik stanu `EXPORT_STATUS.json` (W TOKU / UKOŃCZONY / BŁĄD / PRZERWANY), zapis atomowy
  wszystkich plików, `source_metadata.json` usuwany na starcie i zapisywany na końcu – **przerwany lub nieudany eksport nigdy nie wygląda
  na kompletny**; wznowienie po uszkodzonej partii (partia pobierana ponownie zamiast błędu `JSONDecodeError`); kolumna `real_volume`
  (gdy broker ją podaje; `tick_volume` to liczba ticków, nie wolumen giełdowy); opcjonalne ticki Bid/Ask (`--ticks-days`, partie
  godzinowe, ticki o tym samym czasie zachowane); zakres dat `--from/--to`; sprawdzenie konwencji czasu serwera (DST) na historii,
  nie tylko na dzisiejszym offsecie; czytelne błędy (brak terminala, symbolu, uprawnień, miejsca).
* **Gotowość danych per model:** `MODEL_DATA_READINESS.json` w każdym eksporcie – model → wymagane interwały / ticki → plik → wiersze →
  `GOTOWE / BRAK_DANYCH / NIEZGODNY_FORMAT / NIEKOMPLETNY_EKSPORT`. Runner treningu może użyć gotowego eksportu
  (`--dataset-xauusd`, `--dataset-btc`, w panelu wybór eksportu).
* **Panel AI Neural Lab → Trening:** karta „Eksportuj dane z MT5” (symbol, okres lub daty, interwały, ticki, postęp, przerwanie, tabela
  gotowości modeli, „Użyj do treningu”). Eksport działa jako osobny proces tylko do odczytu (bez zleceń).
* **Monte Carlo ścieżek (nowe, `masterquo/montecarlo`):** losowanie całych świec (IID / blokowe / warunkowane reżimem ATR i godziną
  sesji), tylko dane sprzed chwili oceny, zdarzenia „TP przed SL w horyzoncie” po stronie Bid/Ask, świeca dotykająca TP i SL =
  przedział ostrożny–optymistyczny (kolejność nie jest zgadywana; ticki rozstrzygają, gdy są), błąd z liczby ścieżek. Walidacja
  walk-forward z embargo względem klimatologii (Brier, log loss, krzywa kalibracji, CI bootstrap), kalibrator izotoniczny, rejestr z
  rollbackiem; aktywny tylko po walidacji na Twoich danych z przewagą. Bez kalibracji wynik jest opisany jako „prawdopodobieństwo w
  modelu”. API `/api/v1/montecarlo/*`, CLI `python -m masterquo montecarlo validate|status|rollback`, zadanie runnera `monte_carlo`.
* **Strefy High/Low M5/M15:** po restarcie ostatnia mapa jest odtwarzana z bazy i oznaczona `RESTORED` + `STALE` do pierwszego
  przeliczenia (nie potwierdza decyzji).
* **Scenariusz SCALPING XAUUSD- 2,5–10 USD:** dla poziomów 2,5 / 3 / 5 (TP1–TP3, zlecenia częściowe) oraz 7,5 / 10 (tylko analiza)
  osobno: ruch ceny, wolumen części na siatce brokera, wynik w walucie rachunku z wartości ticka terminala, spread, prowizja (nieznana =
  „nieznana”, wynik netto N/A – nigdy 0), poślizg, P(TP przed SL) z Monte Carlo (ostrożnie–optymistycznie, niejednoznaczne, błąd,
  skalibrowane tylko po walidacji), BE po POTWIERDZONYM TP2 = wejście + koszty, modele – każdy ze swoim zdarzeniem, **bez łączenia
  i uśredniania procentów**, powód braku zlecenia. Karta w Trading Intelligence, API `GET /api/v1/sh/scenario`. TP3 SCALPING XAUUSD
  można wybrać z 5 / 7,5 / 10 USD (domyślnie 5 – bez zmian); progi XAUUSD nie są kopiowane na BTC. Zlecenia składa wyłącznie istniejący
  cykl SCALPING (tryb, STOP, limity, broker) – nie powstał drugi system handlu.
* Bez zmian: tryby SIGNALS / PAPER / AUTO DEMO / AUTO LIVE, STOP nowych wejść, limity użytkownika; Execution Lock nie wraca.
* **Nie wykonano w tym środowisku:** eksportu z Twojego MT5, treningu na Twojej historii, testu rachunku DEMO, uruchomienia na Windows –
  wszystkie wyniki liczbowe w raporcie pochodzą z symulatora (dane `SYNTHETIC_TEST`).

## 1.24.1 – poprawka folderu aplikacji Windows

* **Błąd (zgłoszony):** w folderze `PepeMarketWizard_Desktop` stary launcher `PepeMarketWizard.exe` i instalatory `01_INSTALUJ.bat`,
  `INSTALUJ_TRENING.bat`, `00_TRENING_START.bat` kończyły się komunikatem „Niekompletny folder programu – brak: MANIFEST_SHA256.txt”.
  Paczka aplikacji ma teraz `MANIFEST_SHA256.txt` (jak paczka klienta) – test sprawdza listy plików launchera i instalatorów.
* Instalatory `.bat` w folderze aplikacji używają **Pythona z paczki** (`runtime\python`) – bez instalowania Pythona w systemie
  (Python w systemie pozostaje zapasowym wyborem; klasyczna paczka bez zmian).
* `.bat`, launcher i aplikacja pracują na **tych samych danych**: w folderze aplikacji `%LOCALAPPDATA%\PepeMarketWizard\data`
  (przy `portable.txt` – folder programu), wcześniej skrypty zapisywałyby trening do `data\` w folderze programu, niewidocznego dla aplikacji.
* Launcher w folderze aplikacji wyjaśnia, że bota uruchamia się przez `PepeMarketWizardDesktop.exe`.
* Poprawka 1.24.0 (przed wydaniem): eksport na symulatorze był oznaczany `REAL_USER_DATA` (regresja wycofania Execution Lock) – naprawione.

## 1.24.0 – PepeMarketWizard Desktop: aplikacja Windows, trzy panele na danych, Telegram EN+ZH, Execution Lock wycofany
* **Aplikacja Windows `PepeMarketWizardDesktop.exe`** (Go + WebView2, `desktop/`): własne okno, wbudowany Python (NuGet, hash),
  zależności instalowane przy pierwszym starcie (`--require-hashes`, wariant OFFLINE z kołami), dane w `%LOCALAPPDATA%\PepeMarketWizard`
  (tryb przenośny `portable.txt`), import poprzedniej instalacji (kopia; AUTO → PAPER), kopia danych przed nową wersją, nadzór silnika
  (podłączenie zamiast duplikatu, restart po awarii z limitem, restart na żądanie, Job Object), pytanie przy zamykaniu / praca w tle /
  zakończenie, ikona przy zegarze, autostart HKCU tylko po włączeniu. Budowa: `tools/build_desktop.py`; opis: `docs/DESKTOP_ARCHITEKTURA.md`.
  **Nie uruchomiono jeszcze na rzeczywistym Windows** (kompilacja krzyżowa i testy na Linuksie).
* **Trading Intelligence / AI Neural Lab / Centrum sterowania** na danych silnika i MT5 (wg zatwierdzonych makiet): rachunek i ROI
  (modified Dietz), 1/4/6 wykresów z zapisem układu, Signal Intelligence z osobnymi odpowiedziami „brak sygnału” / „brak zlecenia”,
  rejestr modeli, trening, walidacja i wdrożenia, grafika sieci oznaczona jako przykład, tryby z konsekwencjami i potwierdzeniem
  rachunku, STOP, ścieżka główna, ryzyko i koszty, praca aplikacji, diagnostyka, przełącznik XAUUSD-/BTC, ustawienia „Wygląd”.
* **Telegram:** wiadomości dwujęzyczne EN + 中文 (lub jeden język), sygnały, otwarcie / zamknięcie pozycji (ścieżka główna i SH),
  dzienne podsumowanie, rzeczywisty stan połączenia i wiadomość testowa; błąd wysyłki nigdy nie wpływa na handel.
* **Bramki strategii (`docs/STRATEGIE_BRAMKI_DESKTOP.md`):** wybór AUTO do wykonania tylko spośród strategii z prawem handlu
  (S11/S12 „tylko sygnały” nie blokują już setupu strategii dopuszczonej); bramka AI (VETO) bez klucza = „nie wymagane” na każdym
  etapie; SH AUTO DEMO bez skalibrowanego modelu (AUTO LIVE nadal wymaga modelu i walidacji). Porównanie przed/po w dokumencie.
* **Poprawka:** okno Ustawień wysyłało tryb wykonania przy zapisie (od DK1 → błąd 400); teraz go nie wysyła, a backend pomija
  niezmienione wartości.
Realizacja `docs/desktop_handoff/00_PROMPT_WYKONAWCZY.md`; audyt: `docs/DESKTOP_AUDIT.md`; punkt powrotu: commit `ba7a5d5`.
* **Execution Lock wycofany (decyzja użytkownika).** Worker MT5 przekazuje terminal bez proxy blokującego; z gateway, menedżera pozycji,
  ręcznego padu, bramki trybu i SH usunięto warunek `EXECUTION_LOCKED`; trasa z frazą odblokowania zwraca 410. Nie ma nowej blokady pod
  inną nazwą. Pozostają: tryb (SIGNALS / PAPER / AUTO_DEMO / AUTO_LIVE), potwierdzony rachunek, STOP nowych wejść, limity ryzyka, świeżość
  danych, uzgodnienie z terminalem, idempotencja, serializacja przez worker.
* **Migracja konfiguracji v12:** pola `lock` usunięte; zapisany tryb AUTO, który stara blokada wstrzymywała, → PAPER + komunikat
  (`execution.mode_note`) – brak cichego uruchomienia zleceń; tryb AUTO odblokowany wcześniej przez użytkownika działa dalej. Kopia:
  `config.v11.bak.json`. Tryb zmienia się wyłącznie przez `POST /api/v1/mode` (zapis konfiguracji z `execution.mode` → 400).
* **SCALPING / HEDGING:** bezwarunkowa odmowa AUTO_LIVE zastąpiona warunkiem: rachunek REAL + zaliczona walidacja strategii na historii
  klienta (REAL_USER_DATA, znana prowizja, n ≥ 30, dodatni wynik po kosztach) – inaczej jawny powód `SH_LIVE_WYMAGA_WALIDACJI`.
  Zarządzanie otwartymi planami nie jest blokowane regułami trybu (wymaga terminala i tego samego rachunku). Uzgadnianie z terminalem,
  odzyskiwanie po restarcie i liczenie obcych pozycji obejmują teraz AUTO_DEMO i AUTO_LIVE.
* Panel: zamiast stanu blokady – rzeczywisty tryb wykonania i STOP z backendu (stary monitor, Neural Cyberpunk, nowy shell).

## 1.23.0 – Nowy monitor PMW (etap 1): Trading Intelligence / AI Neural Lab / System Control Center
Paczka klienta wydana na prośbę użytkownika po etapie 1. Nowy monitor zawiera szkielet (shell, nagłówek ze stanem z backendu, puste
sekcje oznaczone „nie zintegrowane”); integracja paneli – etapy 2–4. Backend, strategia, modele, ryzyko i wykonanie bez zmian
względem 1.22.0 (zmienione tylko numery wersji i launcher przebudowany z nowym numerem).
* **Poprawka (stary monitor, strona „Formacje”):** po walidacji biblioteki link do raportu mógł się nie pojawić – panel kończył
  odpytywanie tuż przed zapisem raportu; teraz czeka na raport (najwyżej ok. 10 s).
* **Etap 0 – audyt:** `docs/PEPE_UI_AUDIT.md`, `docs/PEPE_UI_API_MAP.md`, `docs/PEPE_UI_IMPLEMENTATION_PLAN.md`,
  `docs/PEPE_UI_TEST_PLAN.md` (specyfikacja: `docs/PEPE_UI_IMPLEMENTATION_SPEC.md`).
* **Etap 1 – szkielet:** nowe trasy `#/trading-intelligence`, `#/ai-neural-lab`, `#/system-control` w osobnym shellu
  (`frontend/src/features/`): sidebar stały i zwijany, nagłówek ze środowiskiem (LIVE / DEMO / SYNTHETIC / HISTORY / UNKNOWN), statusem
  MT5 i panelem szczegółów, świeżością danych, instrumentem (tylko wyświetlenie), trybem, Execution Lock, powiadomieniami. Sekcje paneli
  są puste i oznaczone „etap N – nie zintegrowane”. Bez połączenia z backendem stan MT5 = UNKNOWN (ostatni znany tylko jako opis).
  Jeden store i jedno połączenie WS ze starym UI; stare trasy bez zmian; jedyna zmiana starego UI – pozycja „Nowe panele” w menu.
  **Backend, strategia, modele, ryzyko i wykonanie bez zmian.**
* **Etap 0 – uzupełnienie wg master promptu „COMPLETE”** (`docs/PEPE_UI_MASTER_PROMPT.md`): audyt §17 (zgodność, globalny wybór
  instrumentu bez nowych endpointów, status zlecenia po timeoucie, Performance & Journal, propozycja Random Forest N7, decyzja D9),
  mapa API §6, plan „Etap 1 – uzupełnienie”, testy F12–F16 i R11. Kod funkcjonalny bez zmian.

## 1.22.0 – Mapa stref PMW: High/Low Zone Engine + Daily Session Volume Intelligence + jedna mapa stref (ANALYTICAL_ONLY)
* **HLZE** (`zones/hlze.py`): strefy swingów M5/M15 (pivoty z `strategies/indicators`, istotność w ATR), pivoty prowizoryczne
  vs potwierdzone (`confirmed_at` = zamknięcie świecy pivot + right; nic nie jest datowane wstecz), granice knot–korpus z limitem
  szerokości (WIDE / odrzucenie), cykl życia ACTIVE → TESTED → WEAKENED / SWEPT / BROKEN / EXPIRED (przełamanie wyłącznie zamknięciem,
  sweep = knot + zamknięcie z powrotem, więcej testów = słabsza strefa), zmiana roli w BREAKOUT/BREAKDOWN_LEVEL, równe szczyty/dołki
  (płynność wyłącznie wnioskowana), poziomy poprzedniego dnia, poprzedniej sesji (`analytics/session_engine`), dnia bieżącego, konsolidacji.
* **DSVIE** (`zones/dsvie.py`): źródło wolumenu zawsze podane (TICK_VOLUME = aktywność brokera, nie wolumen globalny ani agresorów;
  order flow / footprint / arkusz = UNAVAILABLE), profile sesji z DST (POC, VAH/VAL 70%, HVN/LVN, ścieżka i migracja POC), stany
  DEVELOPING / COMPLETED / INVALID / STALE, wolumen względny tej samej sesji w tym samym czasie, kontekst sesji, strefy popytu/podaży
  tylko z dowodami (odrzucenie + przemieszczenie + kontekst; typ dowodu przy każdym).
* **UZICE** (`zones/uzice.py`, `zones/engine.py`): jedna mapa stref `PMW-ZONE-1.0` – łączenie tylko tej samej polaryzacji, zachowane
  pochodzenie, konflikty, punktacja 25/25/20/15/10/5 bez podwójnego liczenia, kary; wynik nie jest prawdopodobieństwem
  (`confidence_status` = UNVALIDATED).
* **ZoneService + API:** przeliczenie raz na zamkniętą M5, stabilne id, dziennik zdarzeń bez duplikatów, widok historyczny `as_of`;
  `GET /api/v1/zones/{map,status,events,profiles,context}`.
* **Ocena setupów (SHADOW):** `zone_context` każdego setupu; silna strefa przeciwna bliżej niż 1 R po kosztach → REDUCE w ocenie
  SHADOW (tylko przy danych OK); mapa późniejsza niż decyzja jest odrzucana. **Wykonanie bez zmian.**
* **ML:** schemat cech MQ-FEAT-1.1.0 = 1.0.0 + 26 cech stref z tego samego silnika; trener przyjmuje próbki 1.0.0 i 1.1.0; model 1.0.0
  ładuje się dalej (poprawka: wcześniej zmiana wersji schematu zablokowałaby czempiona). Bez automatycznego retreningu i promocji.
* **Wykres:** opcja „Strefy H/L + profil sesji” (Wykresy bota, Analiza AI) – strefy od chwili potwierdzenia, prowizoryczne przerywane
  z dopiskiem „PROW.”, POC/VAH/VAL, podpowiedź pod kursorem (typ, TF, status, wynik, testy, czas potwierdzenia, źródło wolumenu).
* Dokumenty: `docs/ZONE_ENGINE_ARCHITECTURE.md`, `docs/HIGH_LOW_ZONE_ENGINE.md`, `docs/DAILY_SESSION_VOLUME_ENGINE.md`,
  `docs/ZONE_AI_INTEGRATION.md`, `docs/ZONE_ENGINE_TEST_REPORT.md`. Walidacja predykcyjna na danych klienta – jeszcze niewykonana.

## 1.21.0 – Domknięcie planu po audycie: wspólny strażnik portfela, metryki, rozkład wyników, master models w pętli, O5, O8
* **Wspólny strażnik portfela (§23, Definition of Done 8):** nowe wejścia każdej ścieżki są sprawdzane względem dzisiejszego zrealizowanego
  wyniku i otwartych pozycji **obu** ścieżek (S01–S12 + SCALPING/HEDGING), wobec ostrzejszego z dwóch skonfigurowanych limitów
  (`PORTFOLIO_DAILY_LOSS_LIMIT`, `PORTFOLIO_MAX_OPEN_POSITIONS`). Błąd odczytu stanu portfela = brak nowych wejść. Zarządzanie pozycjami
  i transakcje ręczne bez zmian.
* **Metryki §22** w `/api/v1/stats` → `engines`: średni zysk i strata, maksymalny drawdown (pieniądze i R), błąd standardowy średniego R,
  rozbicie per strategia i per miesiąc.
* **Raport oceny setupów:** empiryczne częstości „TP przed SL / SL przed TP / żaden poziom w horyzoncie” z przedziałem Wilsona,
  mediana czasu utrzymania, log loss obok Briera.
* **Master models (AR-08):** inferencja na każdej zamkniętej świecy M5 we własnym wątku SHADOW (bez luk w ledgerze, także przy
  zamkniętym panelu); dryf kalibracji prognozy GPR liczony przez `mm/drift.py` (od 200 ocenionych prognoz).
* **O8:** promocja legacy ML wymaga zysku Briera ponad wskaźnik bazowy większego niż 2 błędy standardowe (jak `sh_tp_model`);
  modele ocenione przed 1.21 wymagają retreningu przed promocją. Działający czempion bez zmian.
* **O5:** sześć starszych raportów (ARCHITEKTURA, AUDIT, AUDIT_REPORT, AUDYT_MASTERQUO, AUDYT_WEJSCIOWY, RAPORT_1_3) przeniesione do
  `docs/archiwum/` z indeksem; treść bez zmian, odnośniki poprawione.

## 1.20.0 – Decyzje po audycie: ścieżka główna (O1), REDUCE na netting (O3), ocena SHADOW rozszerzona (O2, O4, O6)
* **Zmiana zachowania (O1):** na każdym instrumencie nowe wejścia otwiera tylko wybrana ścieżka główna – S01–S12 albo SCALPING/HEDGING
  (okno Tryb → „4. Ścieżka główna”, `POST /api/v1/mode/primary-path`, zapis w konfiguracji i w `settings_audit`). Druga ścieżka nadal
  analizuje setupy, ale ich nie wykonuje (`NOT_PRIMARY_PATH_*`). **Dopóki ścieżka nie jest wybrana, żadna nie otwiera nowych wejść**
  (`PRIMARY_PATH_NOT_SELECTED`, baner w panelu). Otwarte pozycje obu ścieżek są zarządzane; transakcje ręczne bez zmian.
* **O3:** HEDGING na rachunku NETTING działa bez pozycji przeciwnej – zdarzenie hedge kończy się częściowym zamknięciem (REDUCE).
  Dopuszczone dopiero po zaliczonej walidacji replay wariantu REDUCE na historii klienta (REAL_USER_DATA, n ≥ 30, wynik oczekiwany > 0);
  bez niej HEDGING na netting pozostaje zablokowany z podanym powodem. Profil: `hedge.netting_alternative` (REDUCE | BLOCK).
* **O2:** raport oceny pokazuje gotowość do ASSIST per silnik (cel 200 dojrzałych ocen z prawdopodobieństwem, Brier vs wskaźnik bazowy);
  ocena pozostaje SHADOW.
* **O4:** każda ocena zapisuje reżim obu definicji (MarketRegimeEngine i RegimeMachine v2); raport zestawia pary reżimów z wynikiem planu.
* **O6:** maszyna scalp Range→Sweep→Retest (SHADOW) jest trzecim źródłem ledgera ocen (zdarzenie TP1 przed SL; także kandydaci BLOCKED/MISSED).
* Test `test_ui_lab` (Swing Inspector): czekał na pojawienie się ramki, a nie na treść dociąganą osobnym zapytaniem – pod obciążeniem
  odczytywał „…”; czeka teraz na identyfikator swingu.

## 1.19.0 – Audyt architektury (Faza A) + wspólna ocena setupów (SHADOW)
* **Poprawka bezpieczeństwa (AR-01):** SCALPING/HEDGING respektuje STOP (kill switch), Execution Lock i powody wiązania rachunku z
  `ModeManager` – wcześniej czytał tylko nazwę trybu i po STOP otwierał nowe plany. Otwarte plany są nadal zarządzane. Test: `tests/test_arch_fixes.py`.
* Audyt architektury oparty na grafie importów i pomiarze wykonania (pętla bota 12 min + panel w Chromium): `ARCHITECTURE.md`,
  `COMPONENT_INVENTORY.md`, `INTEGRATION_MAP.md`, `REFACTOR_PLAN.md` (ustalenia AR-01…AR-16, decyzje O1–O8, stan Definition of Done).
* Nowy pakiet `backend/masterquo/evaluation` (SHADOW, bez dostępu do ścieżki zleceń – test statyczny):
  wspólny kontrakt `SetupCandidate`/`SetupAssessment` (lookahead = błąd kontraktu), ocena P nazwanego zdarzenia, EV netto, próg p* = L/(G+L)
  z kosztów i R:R, przedział Wilsona, jakość wykonania, konflikt portfela; ledger każdego setupu obu ścieżek (także zablokowanych) z
  dojrzewaniem wyniku z zamkniętych M1 (TP przed SL, MFE/MAE, wynik planu netto; świeca niejednoznaczna = SL).
* Widok łącznej ekspozycji obu ścieżek (tylko odczyt) i statystyki per silnik + łącznie (`/api/v1/stats` → nowe pole `engines`;
  pole `bot` bez zmian). API: `/api/v1/eval/status|assessments|report|exposure`.
* Test `test_nss` (kolejka NSS): warunek oczekiwania na odrzucenie starego zadania był spełniony przez wcześniejsze odrzucenia, co pod
  obciążeniem dawało wyścig z wątkiem roboczym; test czeka teraz na nowe odrzucenie.
* Zachowanie decyzji S01–S12 i SCALPING/HEDGING bez zmian poza AR-01. Zmiany zmieniające zachowanie bota czekają na decyzję użytkownika
  (`REFACTOR_PLAN.md` §4). LIVE zablokowany.

## 1.18.0 – Master models (XXX.rar): audyt, integracja, trening – SHADOW/OBSERVE
* Nowy pakiet `backend/masterquo/mm`: wspólne kontrakty wyjść (execution_allowed zawsze false), snapshot danych z sha256, splity chronologiczne
  z purge/embargo i jednorazowym holdoutem, niezmienne artefakty (promocja wyłącznie VALIDATED_SHADOW, rollback), ledger predykcji z dojrzewaniem etykiet, drift.
* Moduły: Align Mean, Kalman crossover, Breakout Zones + Robust Volatility, Tick Session Volume Profile, Multi-Indicator Strategy Pro, SMC BoS/IDM/FVG,
  HDC, GPR (Matérn 3/2), event engine (GRU + state stack, OpenCL), S3CE/STFS, STE-FlowNet, BUZOA (+ PSO/DE/Random), Math Fidelity Benchmark, tablica dowodów.
* Orchestrator 16 zadań (`python -m masterquo mm train`), zadanie `master_models` w runnerze treningu, API `/api/v1/mm/*`, ekran „12 Master Models”
  w panelu Neural Cyberpunk, narzędzie agenta `get_master_models` (prompt `MQAI-AGENT-PROMPT-2.1.0`, wiedza MM-K01..K06).
* Native MQL5 (`mql5/MasterModels`, `mql5/MathFidelity`): wskaźniki i EA bez handlu, self-test parytetu, 3 silniki benchmarku – nieskompilowane (brak MetaEditora).
* 6 pozycji bez specyfikacji w paczce (SDOm, Quant Momentum, Renko, H&S v2, Data Grabber, Chart Sync) – BLOCKED.
* Trening wykonany wyłącznie na danych syntetycznych: brak VALIDATED_SHADOW, `NO_VALIDATED_EDGE`. Raport: `docs/MASTER_MODELE_AUDYT_INTEGRACJA_PL.md`.

## 1.17.2 – Neural System: animowany, interaktywny mózg
* Okno Neural System (panel Neural Cyberpunk → Dashboard) powiększone do 640 px, z trybem pełnoekranowym (Esc zamyka).
* Animacja Canvas: sieć neuronów w kształcie mózgu (kontur, bruzdy kory, móżdżek, duże neurony z dendrytami), impulsy na połączeniach,
  paralaksa i „synapsy” do kursora; respektuje `prefers-reduced-motion`.
* Jasne neurony = moduły z rejestru `/api/v1/training/models` (kolor wg gotowości); najechanie pokazuje opis, kliknięcie przypina.
  Tło i impulsy są dekoracją – nie przedstawiają inferencji (opisane w legendzie).

## 1.16.0 – aktualizacje PMW-UPD 02–09, 11, 14 (kod; trening rynkowy i native nieuruchomione)
* Wdrożone sekwencyjnie według rejestru `docs/updates/update_registry.json`. Każda pozycja ma osobne statusy: kod / źródło / dane / trening / artefakty / native / edge.
  * 02 IQ/PAL/SAR (PARTIAL), 03 ML scalp, 04 Neural Scalp, 05 MTF dashboard, 06 heatmapa likwidacji + boxy sesji;
  * 07/08 Structure Intelligence + neutralizacja/SEW/kwotowania;
  * 09 SpikingBrain Finance / MiniRocket v2 (+ native MQL5) / reżim / SMMA / Z-Score;
  * 11 Markov + Heikin Flow + kanały S/R + StopDistance;
  * 14 VAMD + bounded Katz FD + Pullback/SMC (BoS/CHoCH/IDM/x) + Buffer Inspector.
* Nowe launchery 25–29; runner treningu ma 16 zadań; prompt agenta `MQAI-AGENT-PROMPT-2.0.0`.
* Wszystkie nowe modele działają w trybie SHADOW/OBSERVE, bez automatycznej promocji. Execution Lock bez zmian, brak zleceń.
* Bez REAL_USER_DATA i bez MetaEditora: trening rynkowy `NOT_RUN`, native `NOT_EXECUTED`, `NO_VALIDATED_EDGE`.
* **Naprawy treningu po zgłoszeniach (audyt `docs/AUDYT_PACZKI_1_16_PL.md`):**
  * czytelna przyczyna błędu eksportu;
  * akceptacja złota CFD zgłaszanego jako base=USD;
  * kontrola kompletności rozpakowania;
  * budżet RAM 8 GB ze skalowaniem próbki zamiast pomijania zadań;
  * automatyczna instalacja i walidacja `.venv_candles`.
* **`PepeMarketWizard.exe`** – launcher: instalacja, kalibracja + trening, kalibracja kontekstu, diagnostyka, start/stop bota, budżet RAM.
* Specyfikacje 01 (BB), 10, 12, 13 i 15 (EA) nie zostały dostarczone. Status BLOCKED, algorytmów nie rekonstruowano.

## 1.15.0 – instalatory treningu XAUUSD / BTC (`PepeMarketWizard_TRENING_XAUUSD_BTCUSDT.zip`)
* **Jeden wspólny mechanizm** `masterquo/training`, wywoływany przez cienkie launchery:
  * `00_TRENING_START.bat` (menu), `INSTALUJ_TRENING.bat`, `TRENUJ_XAUUSD.bat`, `TRENUJ_BTCUSDT.bat`, `TRENUJ_OBA.bat`, `DIAGNOSTYKA_TRENINGU.bat`;
  * `22_TRENUJ_WSZYSTKIE_MODELE.bat` (zgodność argumentów: prowizja dotyczy teraz tylko XAUUSD);
  * panel: Modele i trening → „Trening XAUUSD / BTC”.
* **Profile instrumentów** (`config/instruments_v1.json`): canonical_asset jest oddzielony od dokładnego symbolu brokera.
  * USD ≠ USDT; XAUT/PAXG/WBTC są odrzucane.
  * Domyślny symbol BTC to `BTCUSDT-`, z weryfikacją w terminalu, bez cichej zamiany.
* **Eksport per instrument** (M1–D1, porcjami, wznawialny, metadane, SHA256, jakość danych, prowizja z historii transakcji).
* **Cały łańcuch dla BTC:**
  * gold_candles (grid 500 jako hipoteza);
  * scalp A/B/C (profil BTC = reguły XAUUSD, wszystkie progi względne);
  * legacy ML (osobna baza `data/instruments/BTC/ml/ml.sqlite`, strumień setupów z symbolem BTC);
  * lab.
  * Osobne rejestry; XAUUSD zostaje w dotychczasowych katalogach.
* **Bot:**
  * ForecastService, ScalpService i ML przełączają model, profil i rejestr razem z aktywnym instrumentem;
  * SHADOW zapisuje kolumnę `instrument` (migracja 0015).
* **Lab:**
  * zapisywany jest **ten sam model, który oceniono** (fit na danych rozwojowych), bez refitu na train+holdout dziedziczącego status;
  * kontrola zgodności loadera i odrzucenia innego aktywa;
  * wskaźnik aktywnego modelu per rodzina i rollback.
* **Prognozy:**
  * zgodność loadera porównuje prawdopodobieństwa z pipeline'em treningowym na tych samych rekordach, nie tylko ich sumę;
  * model odrzucony nie zastępuje aktywnego (dotyczy też scalp).
* **APPROX tylko per zadanie:** `use_backfill_approx` nie jest już włączane w konfiguracji bota. Model z próbek APPROX ma status `RESEARCH_APPROX` i nie zostaje championem.
* **Statusy w trzech osiach** (wykonanie / jakość / integracja), udokumentowane kody wyjścia, wznawianie, anulowanie i blokada drugiego runu.
* **Raport HTML/JSON** z liczbami z bieżącego runu.
* **Dokumenty:** `MAPA_MODELI_I_TRENINGU.md/.json`, `START_TUTAJ_TRENING_PL.md`, `docs/schemas/*.schema.json`.
* **Bez zmian:** trening nie wysyła zleceń (eksport ma zablokowane funkcje zleceń), Execution Lock nienaruszony.

## 1.14.2 – jeden plik do treningu wszystkich modeli: `22_TRENUJ_WSZYSTKIE_MODELE.bat`
* Jedno uruchomienie (`python -m masterquo train-all`) wykonuje po kolei:
  1. start bota w tle, jeśli nie działa, i oczekiwanie na MT5;
  2. prognozy gold_candles: eksport M5/M30, trening z planem, przeładowanie w bocie;
  3. scalp ML/NN A/B/C: eksport M1–H1, trening (prowizja 0,50/lot/stronę lub z parametru), replay wariantów;
  4. ML Decision Tree / XGBoost: próbki z historii (APPROX – jawnie włączone; `--ml-no-approx` wyłącza) i trening;
  5. modele lab dla XAUUSD i BTC: wszystkie rodziny (LOGREG, drzewo, MiniRocket, XGBoost, ResNet1D, SEW-SNN, eksperymenty PCA/GMM/neutralizacja).
* Kroki zablokowane (np. za mało danych) są raportowane i nie zatrzymują kolejnych.
* Raport: `data/logs/trening_wszystkiego_<czas>.json`.
* Bot uruchamia teraz **wszystkie** zapisane modele lab danego aktywa na każdej zamkniętej świecy M5:
  * Pulpit → „Wszystkie modele” (wynik, czas, rola);
  * wybór modelu do wizualizacji; sieć neuronowa jest domyślnie pokazywana jako główna.
* Bez zmian: żadnego zlecenia, Execution Lock nienaruszony, modele bez zaliczonej walidacji działają w trybie badawczym (bez wpływu na decyzje).

## 1.14.1 – bez blokad symboli: bot pracuje na symbolach włączonych na rachunku
* Twoja zgłoszona usterka: na Twoim MT5 pojawiało się „SYMBOL_NOT_ALLOWED:DATA:XAUUSD-”, a dane z terminala przestały płynąć.
  Przyczyna: w 1.14.0 metadane kontraktu `XAUUSD-` u brokera nie przeszły reguły XAU/USD, a to blokowało cały symbol.
* Zmiana na Twoją prośbę:
  * **żadnych blokad po symbolu** – dane, analiza, skaner rynków (Market Watch jak przed 1.14), API i powiadomienia działają na włączonych symbolach;
  * metadane są tylko informacją;
  * gdy zapisanego symbolu nie ma u brokera, bot sam bierze pasujący symbol z rachunku (najpierw z Market Watch, z pominięciem XAUT, PAXG i WBTC);
  * BTC jest wykrywany automatycznie (status `AUTO_DETECTED`), bez potwierdzania;
  * symbol wpisany w Ustawieniach (MT5) znów działa i staje się symbolem aktywnego aktywa.
* **Bez zmian:** Execution Lock (blokada wysyłania zleceń) zostaje domyślnie włączony. Odblokowanie: Ustawienia → Execution Lock.

## 1.14.0 – dwa aktywa XAUUSD / BTC, Execution Lock, moduły badawcze M01–M42, protokół walidacji, panel 7 sekcji, aktywność sieci
* **Dwa aktywa:**
  * `assets/registry.py` – XAUUSD i BTC (allowlista) na wejściu danych (bridge), w API, treningu, skanerze, powiadomieniach i wykonaniu;
  * mapowanie symbolu brokera wyłącznie po metadanych (currency_base/profit, kontrakt), np. XAUT/PAXG ≠ XAU, WBTC ≠ BTC, BTCUSDT nie jest zakładany;
  * potwierdzenie przez użytkownika, fingerprint kontraktu (zmiana blokuje aktywo);
  * przełącznik w górnym pasku przełącza feed, cechy, modele, checklistę, wykresy i statystyki.
* **Execution Lock:**
  * proxy modułu MT5 w workerze odrzuca każde `order_send` (dowolna ścieżka, także bezpośrednie API i Trade Pad);
  * menedżer pozycji tylko odczytuje i rozlicza;
  * bramka i tryby pokazują `EXECUTION_LOCKED`;
  * odblokowanie tylko frazą w Ustawieniach; migracja ustawia LOCKED.
* **Moduły lab** (`lab/`, wszystkie na zamkniętych świecach, z `origin_time`/`confirmed_at`):
  * Markov, mapa reżimów, reżim zmienności, struktura swingów, trendlinie, płynność, sesje (zoneinfo/DST), ICT sweep→MSS→FVG→retest;
  * strefy S/D z trwałym zapisem (transakcja + snapshot + .bak), Memory Sequence;
  * SMMA(3) H/L, hipotezy Z-score, PSAR (wspólna implementacja), Stochastic Daily Breakout, quiet drift;
  * ACD i kinematyka z ticków (`copy_ticks_from`), ekstrapolator Fouriera z archiwum prognoz;
  * Repaint Inspector, drift CUSUM, bootstrap blokowy, Trade Pad (tylko symulacja).
* **Modele** (numpy, bez torch):
  * MiniRocket (clean-room), ResNet1D/ResNeXt (sprawdzenie gradientu), SEW-SNN z LIF, gradientem zastępczym, karą energetyczną i routingiem wg reżimu;
  * LOGREG/TREE/XGB, eksperymenty PCA/GMM/neutralizacja.
* **Protokół walidacji MQ-LAB-VAL-1.0.0:**
  * holdout z hashem i jednorazowym dostępem, walk-forward z purgingiem i embargo;
  * rejestr wszystkich prób, kontrole negatywne, kryteria promocji ustalone wcześniej;
  * werdykty INSUFFICIENT_EVIDENCE / NO_VALIDATED_EDGE;
  * artefakty z manifestem, blokadą aktywa i schematu oraz sumą kontrolną.
* **Scenariusze lab** (dla obu aktywów, tryb cienia): setup_id, checklista, trigger, unieważnienie; kompletność checklisty, wynik modelu i prawdopodobieństwo są rozdzielone.
* **Panel – 7 sekcji:**
  * Pulpit, Wykresy, Setupy, Modele i trening, Badania i walidacja, Dane i diagnostyka, Ustawienia; dotychczasowe strony jako podstrony;
  * Neural Network Activity z telemetrii tej samej inferencji: architektura, aktywacje, raster spike'ów; brak modelu → „Sieć nieaktywna”;
  * odpowiedzi dla nieaktywnego aktywa są odrzucane.
* **Naprawy wykryte przy przełączaniu aktywów:**
  * cache analityki 1.13 bez symbolu;
  * bufory bridge poprzedniego symbolu;
  * S01–S12, scalp i gold_candles dla BTC – jawnie niedostępne.
* **Migracje:** konfiguracja v11 (kopia `config.v10.bak.json`), baza 0014 (`lab_zones`, `lab_forecasts`, `lab_repaint`, `lab_trials`, `lab_holdout_access`, `lab_snapshots`).
* **Dokumenty:** AUDIT, RESEARCH_SOURCES, REQUIREMENTS_TRACEABILITY, ARCHITECTURE, VALIDATION_PROTOCOL, VALIDATION_RESULTS, MODEL_CARDS/, DATA_REQUIREMENTS, RUNBOOK_PL.
* **Ograniczenia:**
  * żaden model ani scenariusz nie jest zwalidowany rynkowo (brak historii MT5 w środowisku budowania);
  * źródła MQL5 i prace naukowe były niedostępne z sieci – implementacje własne.

## 1.13.0 – PepeMarketWizard: panel w grupach, wspólny silnik BB/MA, FFT/EMD/VMD, Double Bottom z biblioteką, audyt
* **Nowa nazwa: PepeMarketWizard** (monitor, tytuły, komunikaty, paczka `PepeMarketWizard_KLIENT_1_13_0.zip`). Pakiet `masterquo`, folder `data\`,
  klucze przeglądarki i nazwy plików `.bat` bez zmian (zgodność z istniejącą konfiguracją i skrótami).
* **Panel:** menu w grupach Rynek / Analiza / Praca bota; nowe strony Pulpit, Kontekst rynku, Indykatory, Analiza sygnału, Formacje i biblioteka,
  Pozycje i ryzyko, Dziennik i wyniki, Testy i raporty, Diagnostyka (istniejące moduły zachowane i wpięte); domyślny motyw złoty (#0F1214 / #D8B45F,
  świece biało-szare) dla nowych instalacji; „DANE PRZYKŁADOWE” w trybie demo; Pulpit startowy.
* **Wspólny silnik BB/MA** `analytics/ta.py` (MQ-TA-1.0.0): BB z odchyleniem populacyjnym, %b bez przycinania, bandwidth ratio/%, squeeze względem
  przeszłości, zdarzenia pasma; SMA/EMA/WMA, przecięcia potwierdzone zamknięciem ze stałym ID, kontekst wg jawnych reguł. Linie EMA/BB na wykresach
  liczone tym samym silnikiem (zgodność z M02I i modułem scalp potwierdzona testem).
* **FFT / EMD / VMD** `analytics/signal.py`: numpy/scipy bez nowych zależności, okno ciągłe (luki → unavailable), metadane wejścia, flagi jakości,
  pomiar rewizji końca okna, limit czasu, wątek roboczy z kolejką i cache, odrzucanie spóźnionych wyników.
* **Double Bottom** `analytics/double_bottom.py` + `library.py`: walidator INVALID/CANDIDATE/CONFIRMED/FAILED (pierwsze rozstrzygnięcie ostateczne),
  biblioteka próbek (zapis z zakresu świec, import/eksport), VALIDATE SELECTED/ALL (job_id, postęp, anulowanie, raport JSON/CSV), SHOW ON CHART ze
  współrzędnymi walidatora, skaner przyczynowy z czasem dostępności i zdarzeniami.
* `AnalyticsService` (tryb OBSERVE), archiwum wyników z chwili decyzji (`analytics_snapshots`), karta „Co wspiera analizę” z wyjaśnieniem
  budowanym wyłącznie z danych strukturalnych. Migracja 0013 (tylko nowe tabele). API `/api/v1/analytics*`, `/api/v1/patterns/*`.
* **Audyt:** `AUDIT_REPORT.md`, `INTEGRATION_MAP.md`, `TEST_REPORT.md`; naprawione ciche wyjątki (start silnika, ładowanie challengerów ML),
  nieużywane importy; ujednolicona implementacja BB.

## 1.12.0 – scalp M5 Range → M1 Sweep/Reclaim → Retest + kontrolowany hedge + ML/NN (wszystko SHADOW)
* Jeden automat **MQ-SCALP-RANGE-SWEEP-1.0.0-RESEARCH** (`backend/masterquo/scalp/`, profil z jednostkami `config/scalp_profile_v1.json`):
  zamrożony zakres M5, sekcja M1 z `known_at`, sweep/reclaim z potwierdzeniem świecy i tick volume, retest ≤3 M1, limit pogoni (MISSED),
  SL/TP1(MID)/TP2, filtr koszt/TP1 i ważonego RR netto, wielkość pozycji w dół do kroku lota, BUY/SELL lustrzane, dziennik stanów.
* Wskaźniki BB SMA20 ±2σ (populacyjne) / %B / BandWidth / percentyl / nachylenie, Parabolic SAR 0.02/0.2, sesje z IANA DST,
  własny silnik świec **SCI-1.0.0** (jeden dowód na rodzinę, ZERO_RANGE, przyczynowe statystyki z shrinkage).
* Adaptery zewnętrzne ze statusami (IQ Gold Gann / FX Gann / Star Lines / Volatility Master / heatmapa: UNAVAILABLE; **PAL02M:
  UNDOCUMENTED_EXTERNAL**) – bez fikcyjnych wartości; opcjonalny mostek plikowy dla licencjonowanego eksportu (UNVALIDATED).
* Kontroler hedge (SHADOW): NETTING → REDUCE, 1 hedge ≤50% base, TTL 3 M1, osierocona noga, timeout → rekonsyliacja, P&L koszyka.
* Replay z Bid/Ask, prowizją, poślizgiem, częściowym TP, konserwatywną kolejnością OHLC; porównanie HOLD/REDUCE/CLOSE/HEDGE_PARTIAL na tej samej ścieżce.
* Serwis SHADOW w bocie: bramki AND (brak informacji = BLOCKED), zapis decyzji przed wynikiem (`scalp_shadow`, migracja 0012), rozliczenie
  hipotetyczne, statusy CODE/DATA/MODEL/STRATEGY/HEDGE_VALID i EXECUTION_AUTHORIZED=false. API `/api/v1/scalp`, `/api/v1/scalp/shadow`.
  Konfiguracja `scalp`: `mode=SHADOW`, `live_trading/ml_execution/hedge_execution` tylko `false`.
* ML/NN w `.venv_candles`: kontrakt cech SCALP-FEAT-1.0.0, zadania A (1/3/5 min, martwa strefa kosztów), B (P(TP1 przed SL) z replayu),
  C (polityki hedge); LR, HistGradientBoosting, **MLP 64/32** z early stopping na późniejszym fragmencie, kwantyle; plan przed treningiem,
  walk-forward, kalibracja, holdout raz, rejestr z checksumami, inference w workerze (`scalp_forecast`).
* Eksport M1/M5/M15/M30/H1 (`export-scalp`), replay CLI (`scalp-replay`), launchery 16–21. Monitor: Wykresy bota → sekcja Scalp (6 widoków).
* **Warianty poprawy win ratio (profil 1.1.0)**: filtry jakości (tick volume, głębokość sweepu, rodziny świec), filtr sesji (godziny UTC,
  po otwarciu Londynu/NY), tryb trendu BOTH/ANY/ANY_PLUS_H1 (H1 dodane do kontekstu), jakość zakresu, close retestu przy krawędzi, wejście
  LIMIT_EDGE, BE + koszty po TP1, wyjście bez postępu, filtr modelu B (P(TP1 przed SL), cechy setupu, LR/HGB/MLP, kalibracja, próg z development).
  Domyślnie zachowanie 1.0.0; `scalp-replay --variants` (i `19_REPLAY_SCALP.bat`) porównuje 15 wariantów: win ratio i expectancy obok siebie,
  wybór po expectancy w development, test raz, stres kosztów +50%. Monitor: tabela wariantów, filtr B, win ratio. Wynik hipotetyczny SHADOW
  w monitorze liczony teraz po prowizji i poślizgu.
* Domyślna prowizja w paczce: **0.50 za 1 lot na stronę** (`scalp.commission_per_lot_side`; launchery 17/19 działają dwuklikiem, argument nadpisuje).
* **Trening i replay na danych rynkowych NIE wykonane – BLOCKED_NO_REAL_DATA.** Hedge vs REDUCE nieoceniony. Nic nie jest dopuszczone do wykonania.
  Raport: `research/scalp/RAPORT_SCALP_HEDGE_ML_NN.md`, opis: `docs/SCALP_HEDGE_ML_NN_PL.md`.

## 1.11.0 – świece i prognozy 5/15/30 min (gold_candles, SHADOW) + Double Retest v2 (badawczo)
* Moduł referencyjny `gold_candles` (MasterQUO_XAUUSD_CANDLES_FORECAST_v2) dołączony **bez zmian** (`backend/gold_candles/`, hashe zgodne z MANIFEST).
  Działa w izolowanym `.venv_candles` (numpy 2.3.5 / pandas 2.2.3 / scikit-learn 1.8.0) – środowisko bota bez zmian.
* Analityka SHADOW w bocie: zamknięte M5/M30 z sesji bota → proces roboczy (bez drugiej sesji MT5) → formacje, prognozy P(spadek/płasko/wzrost)
  i q10/q50/q90 dla 5/15/30 min; statusy NO_CANDLE_ENV / NO_MODEL / WARMUP / STALE_DATA / CONTRACT_MISMATCH / FORECAST_UNAVAILABLE.
  Prognozy zapisywane przed wynikiem (`forecast_shadow`, migracja 0011) i oceniane po upływie horyzontu. Zawsze `execution_permission=false`.
* Eksport historii `python -m masterquo export-candles` (11_EKSPORT_HISTORII_XAUUSD.bat): cutoff zamrożony, porcje z checkpointami, metadane
  ze specyfikacją brokera (tick_size), raport jakości danych. Trening `12_TRENING_MODELI_XAUUSD.bat`: zamrożony plan ze wspólnymi granicami
  UTC dla 5/15/30, purge/embargo, baseline i model bez formacji zadeklarowane przed treningiem, bootstrap bloków dni, statusy, rejestr z
  atomową aktywacją, walidacja (13) i rollback (14).
* Maszyna stanów **MasterQUO Gold Double Retest 5/10/15 v2** (BUY/SELL lustrzane, dwa epizody, reclaim, retest, rodziny REJECTION /
  CONTINUATION z tych samych flag formacji) – tylko badawczo, najwyżej RESEARCH_SETUP_COMPLETE, EXECUTION_STATE=BLOCKED.
* Monitor: Wykresy bota → „Świece i prognozy”. API: `/api/v1/forecast`, `/api/v1/forecast/shadow`, `/api/v1/forecast/reload`.
* **Trening na danych rynkowych nie został wykonany w środowisku budowy (BLOCKED_NO_REAL_DATA)** – wymaga eksportu z Twojego MT5.

## 1.10.1 – połączenie z MT5 po „-6 Terminal: Authorization failed”
* Program nadal łączy się domyślnie z **zalogowanym** terminalem. Nowe: opcjonalny **login i serwer** (Ustawienia → MT5) oraz **hasło** zapisywane
  wyłącznie lokalnie (`MT5_PASSWORD`, Windows DPAPI) – nie trafia do `config.json`, logów, odpowiedzi API ani przeglądarki (maska „•••”).
* Odrzucone logowanie **nie jest ponawiane w pętli** (ochrona przed blokadą rachunku u brokera) – kolejna próba dopiero po zmianie loginu, serwera
  lub hasła; w międzyczasie program próbuje sesji zalogowanej w terminalu.
* Gdy `terminal_path` jest pusty, a domyślny terminal zwraca -6 / błąd IPC, program próbuje **uruchomionych** terminali `terminal64.exe`
  (kilka instalacji MT5) i zapamiętuje ten, który zadziałał. Nie uruchamia innych instalacji. Ustawiona ścieżka nigdy nie jest zastępowana.
* Komunikat błędu z polską podpowiedzią (pasek awarii, Ustawienia → MT5, `02_DIAGNOSTYKA.bat`); przycisk „Połącz ponownie” w Ustawienia → MT5.
* Testy: `test_mt5_login.py` (7). Bez zmian strategii, ryzyka i wykonania.

## 1.10.0 – audyt winrate/ROI z naprawami P0, walls HV/IV + formacje + S12, panel na trzy strony
**Audyt 1.9.0** (`audit/`): reprodukcje A–J w izolacji (`audit/repro/repro_audit.py`) – na 1.9.0 8/8 ODTWORZONE, po naprawach 0/8.
Plan ulepszeń winrate/ROI, protokół walidacji i wyniki testów w `audit/`. Brak danych do oceny skuteczności: **OOS_NOT_RUN / NIE_OCENIONO_SKUTECZNOŚCI**.

**Naprawy P0 (wykonanie, etykiety ML, statystyki):**
* Jedna polityka wyjścia **MQ-EXIT-POLICY-1.0.0** (`execution/policy.py`) zapisywana przy otwarciu i używana przez LIVE, PAPER, etykiety ML i replay:
  wszystkie cele (także środkowy), wagi częściowych wyjść, BE dopiero po POTWIERDZONYM TP1, `time_exit_bars` z planu (jawny brak dla S11), TP od fillu (RR_FROM_FILL).
* Częściowe wyjścia jako maszyna stanów (REQUESTED / UNKNOWN / CONFIRMED / REJECTED / SKIPPED_VOLUME / NOT_FOUND_CHECK_TERMINAL); `trades.status`
  OPEN_PARTIAL / CLOSED / UNSETTLED – statystyki, winrate i R tylko z CLOSED; ROI rachunku pomija wpłaty/wypłaty (typy 2–6).
* Etykiety ML **MQ-LABEL-1.1.0**: kursor po TP1, kolejność wewnątrz świecy z kwotowań, bez nich AMBIGUOUS; koszty **MQ-COST-1.1.0** z tego samego źródła
  prowizji co wykonanie; COST_UNKNOWN wyłączone z treningu; champion oceniany na tych samych próbkach testowych; purge względem każdego późniejszego bloku.
* Migracja bazy **0009** (polityka wyjścia, stan TP1, status transakcji). Pozycje otwarte w 1.9 dostają politykę odtworzoną raz z zapisanych poziomów.

**Walls, formacje, S12:**
* Dostawca walls **MQ-WALLS-1.0.0**: HV_PROXY (zmienność historyczna brokera – przybliżenie, nie IV), IV_MANUAL, import IV (`import-iv`, `POST /api/v1/walls/iv-import`);
  snapshot sesji zamrażany i wersjonowany (migracja **0010**). Etykiety zawsze ze źródłem („HV-proxy”, nigdy „IV” dla HV).
* Silniki formacji: wykresowe **MQ-CHART-1.0.0** (pivoty z `known_at`, stany FORMING / CONFIRMED / INVALIDATED / EXPIRED), świecowe **MQ-CANDLE-1.0.0**
  (zdarzenia dowodowe), strefy S/R **MQ-SR-1.0.0** (W1/MN1 z D1), zakres M5 + strefy M1 **MQ-RANGE-1.0.0**. Definicje: `docs/PATTERN_DEFINITIONS_PL.md`.
* Nowa rodzina **S12 WALLS_RANGE_FAMILY** (RANGE_RECLAIM / WALL_REJECTION / BREAKOUT_RETEST + arbiter) – CANDIDATE, **tylko skanowanie** (jak S11).
  Opis: `docs/STRATEGIA_WALLS_RANGE_PATTERNS_PL.md`; ujednolicenie S01–S12: `docs/MAPA_UJEDNOLICENIA_STRATEGII_PL.md`.
* `data\config.json` v9 → v10: sekcja `walls`, przełącznik S12 `{scan: true, trade: false}`; listy strategii z rejestru.
* API: `GET /api/v1/timeframes`, `GET /api/v1/walls`, `POST /api/v1/walls/iv-import`, `GET /api/v1/structure?tf=`; agent: narzędzie `get_walls_and_patterns`.

**Panel na trzy strony** (`docs/POSTEP_PRZEBUDOWY_PANELU_CLAUDE_CODE.md` – mapa przeniesionych paneli):
* **Analiza AI** (`#/ai`): karta „Sygnał AI” (KUPNO / SPRZEDAŻ / CZEKAJ / BEZ TRANSAKCJI, kierunek, etap, strategia, czas i ważność, strefa, unieważnienie, cele)
  oddzielona od **pozwolenia silnika**; stany: aktualna / wygasła / inny setup / brak klucza / błąd ostatniego przebiegu (historia wyraźnie oznaczona);
  pełne wyjaśnienie (za, przeciw i sprzeczności, aktywacja, unieważnienie, 3 scenariusze, braki danych, dowody); „Analizuj teraz” / „Zapytaj AI” bez
  podwójnych wysyłek; wykresy H1 → M30 → M15 → M5 → M1 z wykresem głównym (domyślnie M5) i przełącznikiem „Siatka 5 wykresów”.
* **Wykresy bota** (`#/wykresy`): wszystkie TF z rejestru backendu (D1…M1) z rolą, stanem danych i wyróżnieniem wymaganych; widoki Wszystkie / Kontekst /
  Setup i wejście / Skupienie; 1–3 kolumny; sekcje: zmienność i walls, reżim, monitor strategii, inne rynki, jakość danych.
* **Warunki setupu** (`#/warunki/<setup_id>`): lista z filtrami i „Wybrany przez bota”, podsumowanie „Spełniono X z Y warunków wymaganych”, checklista w 10 sekcjach
  (Spełnione / Niespełnione / Oczekiwanie / Brak danych / Nie dotyczy, TF i czas), karta triggera i unieważnienia, plan wejścia, „Pokaż na wykresie”.
  **Oglądanie setupu nie zmienia strategii silnika**; zmiana to osobne ustawienie „Działanie bota – wybór strategii silnika”.
* Wspólna rama: kompaktowy pasek (symbol, MT5, dane, tryb, STOP), rozwijane „Konto”, panel „Pozycje i statystyki”, „Logi”, pasek awarii na każdej stronie;
  routing hash (Wstecz/Dalej, link, odświeżenie), pamięć ostatniej strony i układów; jedno połączenie WebSocket; widoki i kolory wykresów z 1.9 migrowane.

## 1.9.0 – wersja bez licencji
* **Licencjonowanie usunięte w całości** (na prośbę użytkownika): serwer licencji i panel administratora (`server/`), moduł klienta
  `backend/masterquo/license`, pytanie o klucz `MQL72-…` w `masterquo_start`, blokady silnika / skanera / sygnałów / ML / agenta / zleceń /
  API / WebSocket, plansza „Licencja nieaktywna” i wskaźnik licencji w monitorze, `09_KONFIGURACJA_LICENCJI.bat`, zmienne
  `MASTERQUO_LICENSE_*`, pakiety `cryptography`/`pyjwt`. Paczka serwera licencji nie jest już budowana.
* Start: `masterquo_start.bat` / `03_START_MASTERQUO.bat` – monitor od razu, bez klucza.
* `data\config.json` v8 → v9: sekcja `license` usuwana, pozostałe ustawienia bez zmian. Baza bez nowych migracji.
* Bez zmian: sygnały, M30/H8, S11, karta BUY/SELL, wybór setupu, szczegóły, dźwignia / limit ekspozycji, ROI rachunku, tryby wykonania.

## 1.8.0 – wybór setupu, szczegóły scenariusza, dźwignia / limit ekspozycji
* **Setup: AUTO / WYBRANY SETUP / WSZYSTKIE** (pasek nad kartą sygnału). AUTO = dotychczasowy wybór silnika; WYBRANY SETUP = silnik
  analizuje i wybiera tylko wskazaną strategię z rejestru (nic nie jest wymuszane – setup musi zostać wykryty i przejść wszystkie bramki);
  WSZYSTKIE = lista scenariuszy (stabilny identyfikator, symbol, kierunek, TF, czas powstania) z przyciskiem „Szczegóły”. Wybór zapisuje się
  w bazie **per rachunek MT5 (serwer:login)** i wraca po odświeżeniu i restarcie; odświeżanie go nie zmienia.
* **Szczegóły setupu**: strategia, symbol, kierunek scenariusza (oddzielony od zgody na wejście), interwały, status scenariusza
  (OCZEKIWANIE / WARUNKI SPEŁNIONE / UNIEWAŻNIONY / BRAK DANYCH), możliwość wejścia (DOSTĘPNE / ZABLOKOWANE + przyczyny), kontekst i uzasadnienie,
  checklista (warunek, próg, wartość, status, powód; warunki świecowe dopiero po zamknięciu), strefa wejścia, trigger, SL, TP, unieważnienie,
  R brutto/netto, wolumen, szacowana strata przy SL, wynik przy TP, margin i wolny margin po wejściu, wiek i aktualizacja, źródło danych,
  zgodność/konflikt interwałów strategii (w tym M30/H8), wynik ACTIVE z opisem (nie prawdopodobieństwo), historia tylko z rozliczonych transakcji.
* **Dźwignia / limit ekspozycji** (Ustawienia → Ryzyko): AUTO (dźwignia rachunku z MT5) albo RĘCZNIE (1:1…1:500, nie więcej niż dźwignia
  rachunku). Pokazywane osobno: dźwignia rachunku, limit użytkownika, efektywna ekspozycja (nominał / equity). To limit planowania bota –
  nie zmienia dźwigni u brokera; margin zawsze z `order_calc_margin`.
* **Wielkość pozycji** = największy wolumen spełniający jednocześnie: budżet ryzyka do SL, wolny margin z buforem i rezerwą zleceń
  oczekujących, limit ekspozycji (pozycje + zlecenia oczekujące), maks./min./krok wolumenu; zaokrąglenie w dół i ponowna weryfikacja
  kalkulatorami brokera. Nominał z `order_calc_profit` (bez założonej wielkości kontraktu). Minimalny lot ponad limit → blokada z powodem.
  Wyższa dźwignia nie zwiększa budżetu ryzyka i nie przesuwa SL/TP. Zlecenia oczekujące liczą się do ryzyka, marginu, ekspozycji i liczby pozycji.
* **Spójność**: wersja ustawień w każdej kalkulacji; przed wysłaniem zlecenia bramka sprawdza wersję ustawień i przelicza ryzyko na bieżącej
  cenie i danych rachunku (`order_check` jak dotąd) – zmiana ustawień lub mniejszy dopuszczalny wolumen blokuje wysyłkę. Istniejące pozycje
  i zlecenia nie są modyfikowane. Tryby wykonania bez zmian.
* **ROI rachunku MT5** (statystyki): metodą Dietza z zapisanych snapshotów equity, wpłaty/wypłaty jako przepływy – brak danych = „brak danych”.
* Migracja bazy 0008 (`account_prefs`).

## 1.7.1 – czytelny monitor: BUY / SELL, karta sygnału, prosta checklista
* **Karta sygnału na górze monitora**: duże BUY (zielone) / SELL (czerwone) tylko dla aktualnego, potwierdzonego sygnału otwarcia,
  który przeszedł reguły strategii i decyzji; OCZEKIWANIE (bursztynowe) z „Plan: BUY/SELL”; BRAK SYGNAŁU, BLOKADA (z powodem),
  NIEAKTUALNY, BRAK DANYCH. Każdy stan ma napis (nie tylko kolor). Wejście / SL / TP / RR dużą czcionką z podpowiedziami skrótów,
  ryzyko i wolumen, czas wygenerowania i ważności z odliczaniem, aktualność danych, jedno zdanie „dlaczego”, trigger, unieważnienie,
  źródło (STRATEGIA / STRATEGIA + AI), widoczne „AI NIEDOSTĘPNE”, rozdzielone: cena odniesienia / planowane wejście / wykonanie.
  „Kopiuj plan” kopiuje dokładnie wartości z karty. Długie uzasadnienia, identyfikatory i diagnostyka – w „Szczegóły”.
* **Prosta checklista** obok karty: spełnione ✓ / niespełnione ✗ / brak danych ?, z opisem i podsumowaniem „Do potwierdzenia brakuje: …”;
  tylko warunki wybranej strategii i bramek decyzji (tryb wykonania nie jest warunkiem potwierdzenia – osobna informacja na karcie).
* **Kontekst interwałów** (M1…D1, w tym M30 i H8): kierunek, rola, ostatnia zamknięta świeca, tworząca się świeca, dostępność danych,
  konflikt z planowanym kierunkiem i jego realny wpływ na kwalifikację.
* **Spójność**: backend buduje jeden model prezentacji (`engine/signal_view.py`, `MQ-SIGNAL-VIEW-1.0.0`) z tej samej decyzji
  (snapshot / decyzja / sygnał); zmiana stanu karty (TTL, blokada, ocena AI) jest wysyłana od razu. Monitor tylko obniża stan:
  po upływie ważności → NIEAKTUALNY, bez połączenia lub przy decyzji starszej niż 2 min → BRAK DANYCH; po ponownym połączeniu karta
  pochodzi z bieżącej decyzji silnika (stara karta nie wraca jako BUY/SELL). Spóźniona odpowiedź AI nie zmienia stanu ani źródła.
* Historia sygnałów: BUY/SELL zamiast LONG/SHORT, przycisk „Kopiuj” w każdym wierszu.
* Bez zmian: logika strategii, progi wejścia, risk engine, tryby wykonania, M30/H8, licencje.

## 1.7.0 – sygnały z planem wejścia, M30/H8, strategia EMA20 Pullback, licencje 72 h, panel administratora
* **Sygnał (kontrakt `MQ-SIGNAL-1.0.0`)**: status (OCZEKIWANIE/POTWIERDZONY/ZABLOKOWANY/UNIEWAŻNIONY/WYGASŁY/BRAK_DANYCH) i osobny stan
  wykonania, ceny (odniesienie, Bid/Ask, planowane wejście, fill dopiero po wykonaniu), SL/TP, ryzyko w pieniądzu i %, wolumen, RR brutto
  i netto z definicjami, spread vs SL, koszty, flagi danych, warunki spełnione/brakujące, wyzwalacz, unieważnienie, powody blokad,
  ocena AI (aktualna / nieaktualna / niedostępna), jakość, prawdopodobieństwo tylko z walidowanego modelu. Blok „Sygnał AI / plan wejścia”
  obok checklisty, zakładka „Historia sygnałów” z filtrami (migracja 0007).
* **M30 i H8** w całym systemie: rejestr interwałów, natywne TIMEFRAME_M30/H8 z MT5, kontrolowany resampling H8 z H1, jakość danych
  (kontekst), karta „Kontekst M30/H8”, układ 8 wykresów, eksport (8 TF, model DST `NY_CLOSE`), narzędzia agenta.
* **Strategia S11 EMA20 Pullback 2.5R**: audyt Pine (14 punktów), poprawiony Pine v6 (nieskompilowany – brak TradingView), port oryginału
  i wersji naprawionej, backtester (model Pine i MT5, walk-forward, test końcowy, bootstrap), RAPORT_WYNIKOW.md (dane syntetyczne).
  Domyślnie tylko skanowanie (bez automatycznego handlu).
* **Statystyki**: winrate netto bez breakeven (BE osobno), PF „brak strat”, oczekiwana wartość w R, ROI Dietza (wpłaty nie są zyskiem),
  statystyki sygnałów oznaczone jako brutto w R.
* **Licencje 72 h**: osobny serwer `server/mqlicense` (SQLite, migracje, Ed25519, Argon2id, TOTP, CSRF, audyt, limity) i panel administratora
  `/admin/`. `masterquo_start.bat` prosi o licencję **przy każdym uruchomieniu**; bez ważnej dzierżawy silnik, skaner, sygnały, ML,
  agent, nowe zlecenia i API/WS monitora są zablokowane (otwarte pozycje i SL/TP bez zmian). Config v8 (sekcja `license`).
* Audyt: `AUDYT_MASTERQUO.md`. Instrukcja: `INSTRUKCJA_WINDOWS_PL.md`. Serwer: `server/README_SERWER_PL.md`.

## 1.6.0 – sygnały bota zamiast sygnałów agenta AI
* Sygnały tworzy **bot**: potwierdzone (CONFIRMED) setupy strategii S01–S10. Na symbolu głównym pochodzą z silnika bota, na pozostałych
  rynkach skaner uruchamia te same strategie (te same progi, parametry i przełączniki). Generowanie sygnałów przez Claude usunięte.
* Walidacja regułami bota: R:R ważony wagami celów ≥ `risk.rr_block_below`, cena nie dalej od wyzwalacza niż `max_distance_atr` strategii,
  SL/TP po właściwej stronie, spread ≤ 50% ryzyka; jeden sygnał na setup i na zdarzenie rynkowe; rozliczanie na M15; statystyki; Telegram.
* Monitor: panel „Sygnały bota · S01–S10”, kolumna „Setup bota” w skanerze, setupy i poziomy sygnałów w oknie rynku.
* Migracja bazy 0006 (kolumny strategii w tabeli sygnałów), konfiguracja v6 (sekcja `signals`; `ai_signals` usunięta), skan co 120 s.
* Poprawki strategii dla rynków o małych cenach (FX): grupowanie poziomów i usuwanie duplikatów celów bez zaokrąglania do 0,01.

## 1.5.0 – skaner wszystkich rynków i sygnały AI
* **Skaner rynków** (`markets/`): symbole z terminala MT5 – Market Watch (domyślnie), własna lista albo wszystkie symbole.
  Dla każdego: trend H1/H4/D1, RSI, ADX, ATR, Donchian, reżim, poziomy dzienne i IV walls, spread vs ATR, obserwacje i ranking do przeglądu.
  Tylko odczyt; strategie i zlecenia bota pozostają na symbolu głównym.
* **Sygnały AI** (`agent/signals.py`): Claude proponuje BUY/SELL/NO_TRADE z wejściem, SL i TP dla dowolnego rynku; walidacja deterministyczna
  (strony SL/TP, ATR, R:R, odległość wejścia, spread), zapis w bazie (migracja 0005), rozliczanie na świecach M15 (WIN/LOSS/EXPIRED/TIMEOUT),
  statystyki. Bez wysyłania zleceń. Automatyczne sygnały dla N najlepszych rynków – opcjonalne, domyślnie wyłączone.
* Monitor: panele „Rynki · skaner” i „Sygnały AI · Claude”, okno rynku z wykresem (M15/H1/H4/D1, IV walls, poziomy sygnału AI),
  linie aktywnego sygnału AI na wykresach symbolu głównego, zakładka ustawień „Rynki / Sygnały AI”.
* Most MT5: odczyt listy symboli, kwotowań i świec dowolnego symbolu. Symulator: kilka syntetycznych rynków.
* Opis: `docs/RYNKI_I_SYGNALY_AI.md`.

## 1.3.1 – zmienność dzienna i IV walls
* **Cofnięte**: konta, serwer licencji, panel administratora i licencje 48 h z wersji 1.4 (na prośbę użytkownika). Plik konfiguracji
  zapisany przez 1.4 (config v4 z sekcjami `central`/`connector`) wczytuje się bez błędu – te sekcje są usuwane.
* **Nowe**: `engine/volzones.py` – Daily Open, High/Low dnia, PDH/PDL, zmienność historyczna (close-to-close / Parkinson, percentyl 1R),
  wycena 1-dniowych opcji Black-76 (straddle ATM, progi rentowności), IV walls ±kσ z premią, deltą, P(zamknięcia za) i P(dotknięcia).
  IV = HV (MT5 nie ma opcji na złoto) albo IV wpisana ręcznie. Opis: `docs/IV_WALLS_ZMIENNOSC_DZIENNA.md`.
* Monitor: strefy i linie na wszystkich wykresach (przełącznik „IV walls / Daily”), panel „Zmienność dzienna · IV walls”, zakładka
  ustawień „Zmienność / IV”, nowe kolory w motywie. API `GET /api/v1/volatility`, narzędzie agenta `get_volatility_levels`. Config v5.
* Poprawki: STOP działa przy otwartej karcie monitora; testy offline nie zależą od dnia tygodnia (symulator rynku otwarty w testach).

## 1.3.0 – kolory, niezależny zoom, Decision Tree + XGBoost, tryby bez READONLY
* **Tryby**: SIGNALS („Analiza warunków”) / PAPER / AUTO_DEMO / AUTO_LIVE – trwały wybór (config v3, migracja DB 0003), konto z terminala,
  niezgodność blokuje z powodem, brak potwierdzania pojedynczych transakcji w AUTO, STOP tylko dla nowych wejść. Trzy niezależne
  ustawienia: wybór strategii, tryb ML (OFF/SHADOW/ASSIST), tryb wykonania.
* **ML** (`backend/masterquo/ml/`): kolektor setupów, FeatureEngine as-of, etykietowanie netto (SL/TP/BE/czas, kwotowania, AMBIGUOUS),
  niezmienne snapshoty, trener DT + XGBoost w osobnym procesie, walidacja chronologiczna z purgingiem/embargo, kalibracja, rejestr
  champion/challenger z regułami promocji i rollbackiem, kontrakt predykcji, dryf, backfill z MT5 (APPROX), węzeł ML w drzewie decyzji,
  ranking AUTO w ASSIST, API `/api/v1/ml/*`. Opis: `docs/ML_DECISION_TREE_XGBOOST.md`.
* **Wykresy**: naprawiony wspólny zoom (przyczyna w `RAPORT_1_3.md`), stan widoku per wykres, przyciski +/−/Dopasuj/Najnowsza/auto-skala,
  grupy synchronizacji, osobny wspólny celownik.
* **Kolory**: pełna paleta tokenów, picker HSV/HEX/RGB/HSL/alfa, presety, własne motywy, import/eksport z walidacją, ostrzeżenia kontrastu,
  nadpisania per wykres, przyciemnienie/przezroczystość GIF.
* **Monitor**: checklista wejścia zamiast sygnałów BUY/SELL, panel ML, osobne chipy MT5/instrument/dane/backend/wykonanie/AUTO/ML.
* Zależności: scikit-learn 1.9.1, xgboost 3.4.1, scipy 1.18.1, joblib 1.6.0, threadpoolctl 3.7.0, narwhals 2.26.0, cloudpickle 3.1.2 (hashe).

## 1.2.0 – ACTIVE, 10 strategii, AUTO wybór strategii, animowany monitor
* **10 strategii S01–S10** (`backend/masterquo/strategies/`): TREND_PULLBACK, ADAPTIVE_TREND (KAMA/ER), CHANNEL_BREAKOUT (Donchian),
  VOLATILITY_COMPRESSION_BREAKOUT, SESSION_RANGE_BREAKOUT (strefy IANA/DST), BREAKOUT_RETEST, FAILED_BREAKOUT_RECLAIM, RANGE_EDGE_REVERSION,
  STATISTICAL_MEAN_REVERSION (z-score), EXHAUSTION_STRUCTURE_REVERSAL. Wspólny kontrakt, LONG/SHORT jedną regułą (odbicie cen),
  status FUNCTIONAL_ONLY_OOS_NOT_RUN. Karty: `docs/PLAYBOOK_10_STRATEGII.md`, źródła: `docs/ZRODLA_I_ADAPTACJE.md`.
* **Profil ACTIVE** (domyślny): etapy WATCH/EARLY/CONFIRMED, punktacja 0–100 (25/25/20/15/10/5), progi 40/55/70 + prawdziwy trigger,
  tworząca się świeca tylko dla WATCH/EARLY, skan co ≥ 2 s przy nowych danych. Profil ORIGINAL = M07/M10A jak w 1.1.
* **MarketRegimeEngine** (TREND/RANGE/COMPRESSION/EXPANSION/EXHAUSTION/TRANSITION/DATA_UNAVAILABLE/STALE) z konfliktami TF i horyzontami.
* **SetupTracker** (tabela `strategy_setups`, migracja 0002): wersje setupów, histereza etapów, natychmiastowe unieważnienie/wygaśnięcie,
  STALE bez tworzenia nowych setupów, rewalidacja po restarcie, karty playbooka (także odwołane setupy).
* **StrategyAutoSelector** (AUTO/MANUAL): ranking, grupowanie event_id, konflikt LONG/SHORT, histereza wyboru, dziennik zmian
  (`strategy_selection_log`). AUTO wybiera strategię, **nie** włącza zleceń; „Skanuj” i „Dopuść do handlu” per strategia.
* Drzewo decyzji: węzeł STRATEGY dla ACTIVE, blokada STRATEGY_TRADE_DISABLED; gateway oznacza ENTERED dla setupów ACTIVE.
* Claude: prompt MQAI-AGENT-PROMPT-1.2.0, narzędzie z rankingiem AUTO, pola `preferred_strategy_id` (walidowane w rejestrze, tylko sugestia)
  i `scenario_still_valid`; wywołania przy zmianie wyboru i EARLY/CONFIRMED wybranego setupu.
* API: `/api/v1/strategy/auto|mode|toggle|profile|selection-log`, `/api/v1/playbook`, `/api/v1/appearance/assets|upload`, `/media/masterquo/{slot}`.
* Monitor: panele „AUTO — wybór strategii”, „Setupy na bieżąco” z „Dlaczego nie ma setupu?”, „Strategie (10) i dziennik AUTO”;
  nagłówek z przełącznikiem AUTO/MANUAL i osobnym statusem „Wykonywanie zleceń”; **animowane tło** (pierwszy GIF – wgrywany, bo dotarł
  jako statyczny WebP) i **tańcząca żaba przy BALANCE** (drugi GIF, oryginał z przezroczystością); tryby FULL/LIGHT/OFF z prawdziwą
  podmianą na kadr, prefers-reduced-motion, Page Visibility; responsywność 1920/1366/wąskie okno.
* Narzędzia: `tools/replay_strategies.py` (replay/OOS, porównanie z ORIGINAL), `tools/make_strategy_cards.py`, `08_PROFIL_ORIGINAL.bat`,
  `python -m masterquo profile ACTIVE|ORIGINAL|show`.
* Poprawka: odbicie cen dla SHORT wokół bieżącej ceny (nie zera) – wskaźniki względne (szerokość BB/średnia) poprawne dla SHORT.

## 1.1.0 – łagodniejsze bramki
Struktura H1_LEAD, RR od 1,0 (1,0–1,5 z połową ryzyka), AI jako weto, brak kalendarza nie blokuje, poślizg 20 pkt, okno wejścia 3 świece;
migracja konfiguracji v1→v2. Szczegóły: MIGRACJA_I_ZMIANY.md.

## 1.0.0 – pierwsze wydanie
Lokalna aplikacja MT5 → MasterQUO → Claude → ryzyko → monitor; READ_ONLY/PAPER/DEMO/LIVE.
