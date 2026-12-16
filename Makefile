.PHONY: help check install test lint run up down server-up server-down cluster-up cluster-down

CLUSTER := praktikum

ANSIBLE_DIR := infra/ansible
SERVER      := praktikum-server
SERVER_NET  := praktikum-ansible
# ime:ssh_port:http_port — web serveri su na localhost:8081 i :8082
SERVERS     := web1:2221:8081 web2:2222:8082 db1:2223:0

help:            ## Popis naredbi
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

check:           ## Provjeri jesu li svi alati instalirani
	@bash scripts/check-env.sh

install:         ## Napravi .venv i instaliraj ovisnosti (zatim: source .venv/bin/activate)
	python3 -m venv .venv
	.venv/bin/pip install -r app/requirements-dev.txt

lint:            ## Lint Python koda
	ruff check app

test:            ## Pokreni testove
	python -m pytest -q

run:             ## Pokreni API lokalno bez Dockera (http://localhost:8000)
	cd app && uvicorn main:app --reload --host 0.0.0.0 --port 8000

up:              ## Digni cijeli stack (API + baza + Redis) u Dockeru
	docker compose up -d --build --wait

down:            ## Ugasi stack (podaci ostaju u volumenu)
	docker compose down

server-up:       ## Digni tri Ubuntu "servera" za Ansible: web1, web2, db1 (SSH 2221-2223)
	@test -f $(ANSIBLE_DIR)/.ssh/id_ed25519 || (mkdir -p $(ANSIBLE_DIR)/.ssh && ssh-keygen -q -t ed25519 -N '' -C ansible-praktikum -f $(ANSIBLE_DIR)/.ssh/id_ed25519)
	docker build -q -t $(SERVER) $(ANSIBLE_DIR)/server
	@docker network inspect $(SERVER_NET) >/dev/null 2>&1 || docker network create $(SERVER_NET) >/dev/null
	@for s in $(SERVERS); do \
	  name=$${s%%:*}; r=$${s#*:}; ssh=$${r%%:*}; http=$${r#*:}; \
	  ports="-p 127.0.0.1:$$ssh:22"; [ "$$http" = 0 ] || ports="$$ports -p 127.0.0.1:$$http:80"; \
	  docker run -d --name $(SERVER)-$$name --hostname $$name --network $(SERVER_NET) $$ports \
	    -e SSH_PUBLIC_KEY="$$(cat $(ANSIBLE_DIR)/.ssh/id_ed25519.pub)" $(SERVER) >/dev/null \
	  && echo "$$name: ssh localhost:$$ssh"; \
	done

server-down:     ## Obriši "servere" (sve što je Ansible napravio nestaje)
	-@for s in $(SERVERS); do docker rm -f $(SERVER)-$${s%%:*} >/dev/null 2>&1; done
	-@docker network rm $(SERVER_NET) >/dev/null 2>&1
	@echo "serveri obrisani"

cluster-up:      ## Podigni lokalni kind cluster
	kind create cluster --config kind/kind-config.yaml
	kubectl cluster-info --context kind-$(CLUSTER)

cluster-down:    ## Obriši lokalni kind cluster
	kind delete cluster --name $(CLUSTER)
