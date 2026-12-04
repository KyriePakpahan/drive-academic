.PHONY: all clean pilot verify-m01 extract-figs

all:
	python3 build_and_lint.py --all --strict --meta-out build/el3017_meta.json

pilot:
	python3 tools/extract_ref_figures.py --verify
	python3 tools/verify_el3017_m01.py
	python3 build_and_lint.py --target modul-01 --strict

extract-figs:
	python3 tools/extract_ref_figures.py

verify-m01:
	python3 tools/verify_el3017_m01.py

clean:
	rm -rf build
