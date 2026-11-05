# Raccourcis pour Linux et macOS. Sous Windows (pas de make), utiliser directement : python taches.py <tâche>
PY ?= python3
TACHES = installer tout hors-ligne verifier tests h1 relecture site mesurer dagster propre

.PHONY: $(TACHES)

$(TACHES):
	$(PY) taches.py $@
