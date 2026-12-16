# "Server" za Ansible: čisti Ubuntu 24.04 sa SSH-om, Pythonom i korisnikom deploy.
# Sve ostalo (paketi, nginx, baza) postavlja Ansible. Pokretanje: make server-up
FROM ubuntu:24.04

# SSH za spajanje, python3 za module, sudo za become. python3-apt i apt liste ima
# svaki pravi Ubuntu server; bez njih modul apt ne radi u --check načinu.
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server python3 python3-apt sudo \
 && mkdir -p /run/sshd

# Ansible se spaja kao deploy, samo ključem; sudo bez lozinke.
RUN useradd --create-home --shell /bin/bash deploy \
 && echo 'deploy ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/deploy \
 && chmod 440 /etc/sudoers.d/deploy \
 && install -d -m 700 -o deploy -g deploy /home/deploy/.ssh \
 && sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/' /etc/ssh/sshd_config

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22 80
ENTRYPOINT ["/entrypoint.sh"]
