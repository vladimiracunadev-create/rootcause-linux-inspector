# RootCause Linux Inspector · tareas de desarrollo y empaquetado.
# Sin dependencias de terceros: todo se resuelve con la biblioteca estándar.
PYTHON ?= python3
PREFIX ?= $(HOME)/.local
VERSION := $(shell cat VERSION)
NAME := rootcause-linux-inspector

.DEFAULT_GOAL := help
.PHONY: help test lint check run gui status install uninstall man dist clean

help: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

lint: ## Compila los módulos para detectar errores de sintaxis
	$(PYTHON) -m compileall -q rootcause tests

test: ## Ejecuta las pruebas unitarias
	$(PYTHON) -m unittest discover -s tests -v

check: lint test ## Puerta local: lint + pruebas + captura sin almacenamiento
	$(PYTHON) -m rootcause status --no-store --json > /dev/null
	$(PYTHON) -m rootcause rules --json > /dev/null

run: status ## Alias de `make status`

status: ## Captura el estado actual sin guardarlo
	$(PYTHON) -m rootcause status --no-store

gui: ## Abre la interfaz gráfica (requiere Tk)
	$(PYTHON) -m rootcause gui

install: ## Instala el comando en $(PREFIX) para el usuario actual
	$(PYTHON) -m pip install --user --upgrade .
	@echo "Comando disponible en $(PREFIX)/bin/$(NAME)"

uninstall: ## Desinstala el comando del usuario actual
	$(PYTHON) -m pip uninstall -y $(NAME)

man: ## Instala la página de manual en $(PREFIX)/share/man/man1
	install -Dm644 docs/$(NAME).1 $(PREFIX)/share/man/man1/$(NAME).1
	@echo "man $(NAME)"

dist: check ## Crea el ZIP reproducible y sus sumas SHA-256
	mkdir -p dist
	git archive --format=zip --prefix=$(NAME)/ -o dist/$(NAME)-v$(VERSION).zip HEAD
	cd dist && sha256sum *.zip > SHA256SUMS.txt
	@cat dist/SHA256SUMS.txt

clean: ## Borra artefactos de construcción y cachés
	rm -rf dist build *.egg-info
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
