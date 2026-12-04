.PHONY: all isa mem exams clean

all:
	python3 build_and_lint.py --all --strict --meta-out build/el3011_meta.json

isa:
	python3 build_and_lint.py --target modul-00 --target modul-01 --target modul-02 --strict

mem:
	python3 build_and_lint.py --target modul-03 --target modul-04 --target modul-05 --target modul-06 --strict

exams:
	python3 build_and_lint.py --target bank-soal-01 --target bank-soal-02 --target cheat-sheet --target simulasi-uas --strict

clean:
	rm -rf build
