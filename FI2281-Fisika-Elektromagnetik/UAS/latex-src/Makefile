.PHONY: all clean m13 m45 exams

all:
	python3 build_and_lint.py --all --strict --meta-out build/fi2281_uas_meta.json

m13:
	python3 build_and_lint.py --target modul-01 --target modul-02 --target modul-03 --strict

m45:
	python3 build_and_lint.py --target modul-04 --target modul-05 --strict

exams:
	python3 build_and_lint.py --target bank-soal-01 --target bank-soal-02 --target cheat-sheet --target simulasi-uas --strict

clean:
	rm -rf build
