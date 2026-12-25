#!/usr/bin/env bash
# Shared runner-side configuration; does not connect to the server.
set -euo pipefail

[[ "$HOST" =~ ^[a-zA-Z0-9.-]+$ && "$PORT" =~ ^[0-9]+$ ]]
[[ "$USERNAME" =~ ^[a-zA-Z0-9_-]+$ ]]
[[ "$WEB_ROOT" =~ ^/([a-zA-Z0-9_.-]+/)+public_html$ && "$WEB_ROOT" != *..* ]]
test -n "$SSH_KEY" && test -n "$KNOWN_HOSTS"
install -d -m 700 "$RUNNER_TEMP/deploy-ssh"
printf '%s\n' "$SSH_KEY" > "$RUNNER_TEMP/deploy-ssh/key"
printf '%s\n' "$KNOWN_HOSTS" > "$RUNNER_TEMP/deploy-ssh/known_hosts"
chmod 600 "$RUNNER_TEMP/deploy-ssh/key" "$RUNNER_TEMP/deploy-ssh/known_hosts"
cat > "$RUNNER_TEMP/deploy-ssh/config" <<EOF
Host website
  HostName $HOST
  Port $PORT
  User $USERNAME
  IdentityFile $RUNNER_TEMP/deploy-ssh/key
  UserKnownHostsFile $RUNNER_TEMP/deploy-ssh/known_hosts
  StrictHostKeyChecking yes
  IdentitiesOnly yes
  BatchMode yes
EOF
chmod 600 "$RUNNER_TEMP/deploy-ssh/config"
