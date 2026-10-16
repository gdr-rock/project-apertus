DOCKER ?= docker
IMAGE ?= hackapertus-track1a:submission
PYTHON ?= python
OUTPUT_DIR ?= $(CURDIR)/judge-output

.PHONY: run build offline dry-run verify

build:
	$(DOCKER) build -t $(IMAGE) .

run: build
	$(DOCKER) run --rm -e APERTUS_API_KEY -e APERTUS_BASE_URL -e APERTUS_MODEL -e LLM_API_KEY -e LLM_BASE_URL -e LLM_NAME -v "$(OUTPUT_DIR):/output" $(IMAGE)

offline: build
	$(DOCKER) run --rm --network none $(IMAGE) --offline

dry-run:
	$(PYTHON) -B src/submission_reproduce.py --dry-run

verify:
	$(PYTHON) -B tools/validate_submission.py
	$(PYTHON) -B -m unittest discover -s tests_submission -v
