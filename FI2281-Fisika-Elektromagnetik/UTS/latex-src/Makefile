.PHONY: all m13 m45 exams clean

all:
	python3 build_and_lint.py --all --strict --meta-out build/fi2281_uts_meta.json

m13:
	python3 build_and_lint.py --target modul-01 modul-02 modul-03 --strict

m45:
	python3 build_and_lint.py --target modul-04 modul-05 --strict

exams:
	python3 build_and_lint.py --target bank-soal-01 bank-soal-02 cheat-sheet simulasi-uts --strict

clean:
	rm -rf build
