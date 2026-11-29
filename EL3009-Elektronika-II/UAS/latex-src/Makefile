.PHONY: all clean pilot

all:
	python3 build_and_lint.py --all --strict --meta-out build/v6_meta.json

pilot:
	python3 build_and_lint.py --target modul-03 --target bank-soal-01 --strict

clean:
	rm -rf build
