#!/bin/sh
# Javni ključ dolazi iz SSH_PUBLIC_KEY pri pokretanju (make server-up), nije u imageu.
set -e
[ -n "${SSH_PUBLIC_KEY:-}" ] || { echo "SSH_PUBLIC_KEY nije postavljen" >&2; exit 1; }
echo "$SSH_PUBLIC_KEY" > /home/deploy/.ssh/authorized_keys
chown deploy:deploy /home/deploy/.ssh/authorized_keys
chmod 600 /home/deploy/.ssh/authorized_keys
exec /usr/sbin/sshd -D -e
