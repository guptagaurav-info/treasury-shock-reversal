ingest:
	PYTHONPATH=src python3 src/tsr/ingest.py
run:
	PYTHONPATH=src python3 src/tsr/pipeline.py
test:
	PYTHONPATH=src python3 -m pytest -q tests
