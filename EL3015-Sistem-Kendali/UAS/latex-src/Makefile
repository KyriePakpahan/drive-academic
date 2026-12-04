.PHONY: all clean verify-figs

all:
	python3 build_and_lint.py --all --strict --meta-out build/el3015_uas_meta.json

verify-figs:
	python3 tools/extract_ref_figures.py --verify

clean:
	rm -rf build
