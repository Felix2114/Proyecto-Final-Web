#!/usr/bin/env bash
# Arranque local persistente; nunca inicializa ni modifica el contenido de PostgreSQL.
set -euo pipefail

config="${OSCAR_CONFIG:-${HOME}/.config/proyecto-oscar/servidor.env}"
if [[ ! -f "$config" ]]; then
    printf 'Falta la configuración local: %s\nConsulta README.md para crearla.\n' "$config" >&2
    exit 1
fi
# Este archivo privado pertenece al usuario local y no se incluye en Git.
# shellcheck disable=SC1090
source "$config"
: "${GLASSFISH_HOME:?Falta GLASSFISH_HOME en la configuración local}"
: "${OSCAR_JAVA_HOME:?Falta OSCAR_JAVA_HOME en la configuración local}"
: "${OSCAR_DOMAINS:?Falta OSCAR_DOMAINS en la configuración local}"
export JAVA_HOME="$OSCAR_JAVA_HOME"
export PATH="$JAVA_HOME/bin:$PATH"
asadmin="$GLASSFISH_HOME/bin/asadmin"
dominio=oscar
puerto_admin=18048
[[ -x "$asadmin" && -x "$JAVA_HOME/bin/java" ]] || { echo 'No se encontró GlassFish o Java 21.' >&2; exit 1; }

case "${1:-}" in
    iniciar)
        : "${TIENDASW_DB_URL:?Falta TIENDASW_DB_URL}"
        : "${TIENDASW_DB_USER:?Falta TIENDASW_DB_USER}"
        : "${TIENDASW_DB_PASSWORD:?Falta TIENDASW_DB_PASSWORD}"
        : "${OSCAR_PG_HOST:?Falta OSCAR_PG_HOST}"
        : "${OSCAR_PG_PORT:?Falta OSCAR_PG_PORT}"
        export TIENDASW_DB_URL TIENDASW_DB_USER TIENDASW_DB_PASSWORD
        if ! pg_isready -q -h "$OSCAR_PG_HOST" -p "$OSCAR_PG_PORT"; then
            if [[ -n "${OSCAR_PG_DATA:-}" && -x "${OSCAR_PG_CTL:-}" && -f "$OSCAR_PG_DATA/PG_VERSION" ]]; then
                echo 'Iniciando la instancia PostgreSQL existente...'
                setsid --wait "$OSCAR_PG_CTL" -D "$OSCAR_PG_DATA" -l "${OSCAR_PG_LOG:?Falta OSCAR_PG_LOG}" start
            else
                echo 'PostgreSQL no está disponible. Inicia la instancia existente y vuelve a ejecutar Maven.' >&2
                exit 1
            fi
        fi
        war="${2:?Falta la ruta del WAR}"
        [[ -f "$war" ]] || { echo 'El WAR no existe; compila con Maven antes de iniciar.' >&2; exit 1; }
        mkdir -p "$OSCAR_DOMAINS"
        if [[ ! -d "$OSCAR_DOMAINS/$dominio" ]]; then
            "$asadmin" create-domain --domaindir "$OSCAR_DOMAINS" --portbase 18000 --nopassword=true "$dominio"
            # Dominio de desarrollo local: los listeners no se publican en la red.
            sed -i 's/address="0\.0\.0\.0"/address="127.0.0.1"/g' "$OSCAR_DOMAINS/$dominio/config/domain.xml"
            perl -i -pe 'if (/<network-listener\b/ && !/\baddress=/) { s/<network-listener /<network-listener address="127.0.0.1" / }' "$OSCAR_DOMAINS/$dominio/config/domain.xml"
        fi
        if ! "$asadmin" list-domains --domaindir "$OSCAR_DOMAINS" | grep -Fqx "$dominio running"; then
            setsid --wait "$asadmin" start-domain --domaindir "$OSCAR_DOMAINS" "$dominio"
        fi
        "$asadmin" --host 127.0.0.1 --port "$puerto_admin" deploy --force=true --name proyecto --contextroot /proyecto "$war"
        printf '\nAplicación disponible en http://127.0.0.1:18080/proyecto/\n'
        ;;
    detener)
        if [[ -d "$OSCAR_DOMAINS/$dominio" ]] && "$asadmin" list-domains --domaindir "$OSCAR_DOMAINS" | grep -Fqx "$dominio running"; then
            "$asadmin" stop-domain --domaindir "$OSCAR_DOMAINS" "$dominio"
        else
            echo 'El dominio local ya está detenido.'
        fi
        echo 'PostgreSQL y sus datos permanecen intactos.'
        ;;
    *) echo 'Uso: servidor-local.sh iniciar <war> | detener' >&2; exit 2 ;;
esac
