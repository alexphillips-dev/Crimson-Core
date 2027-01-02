archive="$config/@PACKAGE@"
[[ -f "$archive" && ! -L "$archive" ]] || fail "Missing cached plugin package."
# Copy first so a concurrent download cannot change verified bytes before tar.
cp -- "$archive" "$stage/payload.tar.xz"
printf '%s  %s\n' '@SHA256@' "$stage/payload.tar.xz" | sha256sum --check --status - ||
    fail "Damaged payload. Check the installer checksum and copy it again."
mkdir "$stage/new"
tar --touch -xJf "$stage/payload.tar.xz" -C "$stage/new" --no-same-owner
# Generated from the same manifest used for building and checking the payload.
runtime_files=(
@RUNTIME_FILES@
)
for file in "${runtime_files[@]}"; do
    [[ -f "$stage/new/$file" && ! -L "$stage/new/$file" && -s "$stage/new/$file" ]] ||
        fail "Missing WebGUI assets: $file"
done
# Check the extracted browser code before changing the live install or queue.
php -r '
    require $argv[1];
    exit(\CrimsonCore\loadHealth() && !\CrimsonCore\inventoryIssues() ? 0 : 1);
' "$stage/new/lib/Theme.php" || fail "Damaged runtime files. Copy the installer again."
# Plugin Manager reads the installed README for the Plugins row.
printf '#### @TITLE@\n\n' > "$stage/description"
cat "$stage/new/README.md" >> "$stage/description"
mv -T -- "$stage/description" "$stage/new/README.md"
printf '%s\n' "$identity" > "$stage/new/.@ID@"
inspect_queue
prepare_configuration
if [[ "$queue" == cancel || "$queue" == quarantine ]]; then
    claim_queue
fi
prepare_hook
ln -T -- "$stage/new/.@ID@" "$stage/promoted"
stage_runtime
mv -T -- "$stage/new" "$live"
finish_queue
finish_upgrade
commit_transaction
prune_archives "$archive"
installed
