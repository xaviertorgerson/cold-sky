.PHONY: all sim cad test docs site serve clean
all: sim cad test docs site
sim:
	python3 sim/run_all.py > /dev/null
cad: sim
	cd cad && npm install --silent
	python3 cad/build.py
test:
	python3 sim/test_model.py
	node tools/crosscheck.mjs
docs:
	python3 tools/content.py
site:
	python3 site/build.py
serve:
	python3 -m http.server --directory site 8000
clean:
	rm -rf out cad/node_modules
