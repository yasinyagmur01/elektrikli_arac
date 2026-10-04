# ============================================================================
#  Ana derleme dosyası — PC (host) hedefi.
#
#  Çapraz derleme (arm-none-eabi-gcc) hedefi, MCU kararı [K-17] verildiğinde
#  firmware/<node>/main/ ile birlikte eklenecek. O güne kadar TÜM uygulama ve
#  servis kodu burada derlenir ve test edilir — donanım beklenmez.  [R-D3]
# ============================================================================

CC      ?= gcc
BUILD   := build
PY      ?= python3

# §6.3: uyarı = hata. -Wconversion sabit noktalı kodda sessiz daralmaları yakalar.
CFLAGS  := -std=c11 -O1 -g -Wall -Wextra -Werror -Wconversion -Wshadow \
           -Wstrict-prototypes -Wmissing-prototypes -Wpointer-arith \
           -fno-common -D_FORTIFY_SOURCE=2
# Testlerde bellek hatalarını sahada değil burada yakala.
CFLAGS  += -fsanitize=address,undefined -fno-omit-frame-pointer
LDFLAGS := -fsanitize=address,undefined

INC := -Icommon/lib -Icommon/protocol \
       -Ifirmware/common_hal/include -Ifirmware/common_hal/mock \
       -Ifirmware/vcu/app -Ifirmware/vcu/service -Ifirmware/vcu/generated \
       -Itests

LIB_SRC := common/lib/crc16.c common/lib/ringbuf.c common/protocol/telemetry_frame.c
APP_SRC := firmware/vcu/app/vcu_state.c firmware/vcu/app/torque_limiter.c
SVC_SRC := firmware/vcu/service/signal_pool.c firmware/vcu/generated/signals_gen.c
HAL_SRC := firmware/common_hal/mock/hal_mock.c

TESTS := test_vcu_state test_torque_limiter test_signal_pool test_protocol

.PHONY: all test check generate sim track report handoff format static clean help

help:
	@echo "make generate  - signals.yaml -> C basligi + ICD tablosu"
	@echo "make check     - katman siniri + uretilmis dosya tazeligi"
	@echo "make test      - PC'de birim testler"
	@echo "make sim       - simulasyon regresyon testleri"
	@echo "make report    - boyutlandirma + duyarlilik raporlarini uret"
	@echo "make handoff   - mekanik/EE devir dokumanini PDF olarak uret"
	@echo "make track     - pist egim profilini sartname PDF'inden yeniden uret"
	@echo "make format    - clang-format (yerinde duzeltir)"
	@echo "make static    - cppcheck"
	@echo "make all       - check + test + sim"

all: check test sim

generate:
	$(PY) tools/gen_signals.py

sim:
	$(PY) tests/test_sim.py

report:
	$(PY) sim/sizing.py
	$(PY) sim/sensitivity.py
	$(PY) sim/veri_degeri.py   # ~1 dk: 2500 x 11 simulasyon

# Pist profili sartname Sekil 4'ten yeniden uretilir (pdftoppm + Pillow + numpy gerekir).
track:
	$(PY) tools/extract_track_profile.py

# Mekanik/EE devir dokumani. lang bos birakiliyor: babel-turkish her makinede kurulu
# degil, bos lang ile xelatex tireleme yapmaz ve Turkce metin bozulmaz.
HANDOFF := docs/mekanik_ee_devir_dokumani
handoff: report
	@command -v pandoc >/dev/null || { echo "pandoc kurulu degil"; exit 1; }
	pandoc $(HANDOFF).md -o $(HANDOFF).pdf \
	  --pdf-engine=xelatex -M lang="" \
	  -V mainfont="DejaVu Serif" -V sansfont="DejaVu Sans" -V monofont="DejaVu Sans Mono" \
	  -V geometry:a4paper -V geometry:margin=2.0cm \
	  -V fontsize=10pt -V colorlinks=true -V linkcolor=black -V urlcolor=black \
	  --toc --toc-depth=2
	@echo "uretildi: $(HANDOFF).pdf" 

check:
	$(PY) tools/check_layers.py
	$(PY) tools/selftest_check_layers.py
	$(PY) tools/gen_signals.py --check
	$(PY) tools/dbc_lint.py

test: $(addprefix $(BUILD)/,$(TESTS))
	@echo "--- birim testler ---"
	@fail=0; for t in $(addprefix $(BUILD)/,$(TESTS)); do ./$$t || fail=1; done; \
	 if [ $$fail -ne 0 ]; then echo "TESTLER BASARISIZ"; exit 1; fi; \
	 echo "tum testler gecti"

$(BUILD)/test_vcu_state: tests/test_vcu_state.c $(APP_SRC) | $(BUILD)
	$(CC) $(CFLAGS) $(INC) $^ -o $@ $(LDFLAGS)

$(BUILD)/test_torque_limiter: tests/test_torque_limiter.c $(APP_SRC) | $(BUILD)
	$(CC) $(CFLAGS) $(INC) $^ -o $@ $(LDFLAGS)

$(BUILD)/test_signal_pool: tests/test_signal_pool.c $(SVC_SRC) | $(BUILD)
	$(CC) $(CFLAGS) $(INC) $^ -o $@ $(LDFLAGS)

$(BUILD)/test_protocol: tests/test_protocol.c $(LIB_SRC) | $(BUILD)
	$(CC) $(CFLAGS) $(INC) $^ -o $@ $(LDFLAGS)

# HAL mock'u derlenir kalsın: port yazıldığında aynı arayüzü tutması gerekiyor.
$(BUILD)/hal_mock.o: $(HAL_SRC) | $(BUILD)
	$(CC) $(CFLAGS) $(INC) -c $< -o $@

$(BUILD):
	@mkdir -p $(BUILD)

format:
	@command -v clang-format >/dev/null || { echo "clang-format kurulu degil"; exit 1; }
	clang-format -i $$(find common firmware tests -name '*.c' -o -name '*.h' | grep -v generated)

static:
	@command -v cppcheck >/dev/null || { echo "cppcheck kurulu degil"; exit 1; }
	cppcheck --enable=warning,style,performance,portability --inline-suppr \
	         --error-exitcode=1 --std=c11 --quiet \
	         --suppress=missingIncludeSystem $(INC) \
	         common firmware/vcu firmware/common_hal

clean:
	rm -rf $(BUILD)
