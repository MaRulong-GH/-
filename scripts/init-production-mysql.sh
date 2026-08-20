#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root on a fresh production-test database.
# Example:
#   MYSQL_HOST=127.0.0.1 MYSQL_USER=root MYSQL_PASSWORD='root-password' bash scripts/init-production-mysql.sh

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

MYSQL_HOST="${MYSQL_HOST:-127.0.0.1}"
MYSQL_PORT="${MYSQL_PORT:-3306}"
MYSQL_USER="${MYSQL_USER:-root}"
MYSQL_PASSWORD="${MYSQL_PASSWORD:-}"
MYSQL_DATABASE="${MYSQL_DATABASE:-dog_identification}"

mysql_client() {
  MYSQL_PWD="${MYSQL_PASSWORD}" mysql \
    --default-character-set=utf8mb4 \
    -h "${MYSQL_HOST}" \
    -P "${MYSQL_PORT}" \
    -u "${MYSQL_USER}" \
    "$@"
}

run_sql_without_db() {
  local file="$1"
  echo "==> ${file}"
  mysql_client < "${ROOT_DIR}/${file}"
}

run_sql() {
  local file="$1"
  echo "==> ${file}"
  mysql_client "${MYSQL_DATABASE}" < "${ROOT_DIR}/${file}"
}

echo "Initializing MySQL schema on ${MYSQL_HOST}:${MYSQL_PORT}/${MYSQL_DATABASE}"

# Baseline schema. It already contains users.latitude/longitude/address, so V4 is intentionally skipped.
run_sql_without_db "docker/mysql/init.sql"

run_sql "backend/src/main/resources/db/migration/V2__add_image_path_to_dogs.sql"
run_sql "backend/src/main/resources/db/migration/V3__expand_registrations_file_type.sql"
# V4__add_locations_table_and_user_location.sql is skipped because docker/mysql/init.sql already defines these columns.
run_sql "backend/src/main/resources/db/migration/V5__update_vector_type_enum.sql"
run_sql "backend/src/main/resources/db/migration/V6__add_dog_location.sql"
run_sql "backend/src/main/resources/db/migration/V7__create_search_records_table.sql"
run_sql "backend/src/main/resources/db/migration/V8__add_nickname_to_users.sql"
# V9__add_unique_username_index.sql is skipped because docker/mysql/init.sql already makes users.username UNIQUE.
run_sql "backend/src/main/resources/db/migration/V10__create_dog_breeds_table.sql"
run_sql "backend/src/main/resources/db/migration/V11__add_unique_phone_to_users.sql"
run_sql "backend/src/main/resources/db/migration/V12__add_location_to_search_records.sql"
run_sql "backend/src/main/resources/db/migration/V13__add_address_to_search_records.sql"
run_sql "backend/src/main/resources/db/migration/V14__add_registration_type_to_dogs.sql"
run_sql "backend/src/main/resources/db/migration/V15__create_cats_and_cat_registrations.sql"
run_sql "backend/src/main/resources/db/migration/V16__create_cat_breeds_table.sql"
run_sql "backend/src/main/resources/db/migration/V17__cats_user_id_nullable_for_stray.sql"
run_sql "backend/src/main/resources/db/migration/V18__cats_user_id_nullable_idempotent.sql"
run_sql "backend/src/main/resources/db/migration/V19__add_logical_delete_columns.sql"

echo "MySQL production-test schema initialization completed."
