.PHONY: all clean pilot

all:
	python3 build_and_lint.py --all --strict --meta-out build/el3010_meta.json

pilot:
	python3 build_and_lint.py --target modul-01 --target bank-soal-01 --strict

clean:
	rm -rf build
