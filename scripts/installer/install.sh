# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.crimson-core.XXXXXXXX")
cleanup() {
    if [[ -d "$stage/old" && ! -e "$live" ]]; then
        mv -T -- "$stage/old" "$live" || fail "Restore the previous plugin from $stage/old."
    fi
    rm -rf -- "$stage"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

base64 --decode > "$stage/payload.tar.xz" <<'CRIMSON_CORE_PAYLOAD'
@PAYLOAD@
CRIMSON_CORE_PAYLOAD
printf '%s  %s\n' '@SHA256@' "$stage/payload.tar.xz" | sha256sum --check --status - ||
    fail "Damaged payload. Check the installer checksum and copy it again."
mkdir "$stage/new"
tar --touch -xJf "$stage/payload.tar.xz" -C "$stage/new" --no-same-owner
[[ -s "$stage/new/CrimsonCore.page" && -s "$stage/new/CrimsonCoreHook.page" &&
   -s "$stage/new/crimson-core.png" ]] ||
    fail "Missing WebGUI assets."
printf '%s\n' 'Crimson Core' > "$stage/new/.crimson-core"
mkdir -p -- "$config"
if [[ -d "$live" ]]; then
    mv -T -- "$live" "$stage/old"
fi
mv -T -- "$stage/new" "$live"
echo "Crimson Core installed. Open Settings > Crimson Core."
