#!/bin/sh

set -x

run_migrations() {
  echo "Running database migrations..."
  poetry run python /opt/scripts/aerich_wrapper.py upgrade
  if [ $? -ne 0 ]; then
    echo "Migration failed!"
    exit 1
  fi
  echo "Migrations finished successfully"
}

run_api() {
  echo "Starting API with arguments: $*"
  uvicorn "$@" 'src.app.instances.api:api'
}

if [ -z "$1" ]; then
  echo "You must provide the <mode> argument"
  exit 1
fi

mode=$1
shift

case "$mode" in
  migrate)
    run_migrations
    ;;
  api)
    run_migrations
    run_api "$@"
    ;;
  *)
    echo "Invalid option."
    exit 1
    ;;
esac
