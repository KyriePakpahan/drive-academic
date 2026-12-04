.PHONY: all clean materi exams verify-materi extract-figs

all:
	python3 tools/extract_ref_figures.py --verify
	python3 build_and_lint.py --all --strict --meta-out build/el3017_uts_meta.json

materi:
	python3 tools/extract_ref_figures.py --verify
	python3 tools/verify_el3017_uts_materi.py
	python3 build_and_lint.py --target modul-01 --target modul-02 --target modul-03 --target modul-04 --target modul-05 --strict

exams:
	python3 build_and_lint.py --target bank-soal-01 --target bank-soal-02 --target cheat-sheet --target simulasi-uts --strict

extract-figs:
	python3 tools/extract_ref_uts_materi.py
	python3 tools/extract_ref_figures.py --verify

verify-materi:
	python3 tools/verify_el3017_uts_materi.py

clean:
	rm -rf build
