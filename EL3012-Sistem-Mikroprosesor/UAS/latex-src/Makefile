.PHONY: all clean pilot m00_m02 m03_m05 exams

all:
	python3 build_and_lint.py --all --strict --meta-out build/el3012_meta.json

pilot:
	python3 build_and_lint.py --target modul-01 --strict

m00_m02:
	python3 build_and_lint.py --target modul-00 --target modul-01 --target modul-02 --strict

m03_m05:
	python3 build_and_lint.py --target modul-03 --target modul-04 --target modul-05 --strict

exams:
	python3 build_and_lint.py --target bank-soal-01 --target bank-soal-02 --target bank-soal-03 --target cheat-sheet --target simulasi-uas --strict

clean:
	rm -rf build
